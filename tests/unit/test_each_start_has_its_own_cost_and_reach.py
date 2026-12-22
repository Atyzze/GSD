from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.operations import start_costs as S

GIB = 1024 ** 3
BASE, AN_EDGE = 150 * 1024 ** 2, 400
STARTS = {"empty": (0.10, 1.0), "given": (0.20, 4.0), "square": (0.05, 2.0), "fcc": (1.60, 6.0)}


def _chains(n: int, seed: int, starts=STARTS) -> list[dict]:
    return [{"start": start, "seconds": round(per * n / 1024 * (1.0 + 0.1 * seed), 3), "skipped": False,
             "final": {"peak_edge_count": int(edges * n), "edge_count": int(edges * n)}}
            for start, (per, edges) in starts.items()]


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return list(self._rows)


class _Conn:
    def __init__(self, seeds, chosen=(), listed=()):
        self.seeds, self.chosen, self.listed = seeds, set(chosen), list(listed)

    def execute(self, sql, given=()):
        if "FROM campaigns" in sql:
            return _Rows([{"campaign_id": c} for c in self.chosen])
        if "FROM jobs" in sql:
            return _Rows(self.listed)
        assert "FROM seed_chains" in sql and given
        return _Rows(self.seeds)


class _Repo:
    def __init__(self, seeds, chosen=(), listed=()):
        self.conn = _Conn(seeds, chosen, listed)


def _seed(n, seed, *, starts=STARTS, campaign="1", peak=None):
    chains = _chains(n, seed, starts)
    edges = sum(c["final"]["peak_edge_count"] for c in chains)
    return {"n": n, "seed": seed, "campaign_id": campaign, "job_id": f"j-{campaign}-{n}-{seed}",
            "chains_json": json.dumps(chains),
            "peak": peak if peak is not None else int(BASE + AN_EDGE * edges * (1.0 + 0.02 * seed))}


def _folder(extra=()):
    return [_seed(n, seed) for n in (64, 256, 1024, 4096, 16384) for seed in range(3)] + list(extra)


def test_each_start_reads_its_own_chain_s_time_and_growth():
    read = S.reading(_Repo(_folder()), "law", room_bytes=68 * GIB, ladder=(65536, 262144, 1048576, 4194304))
    by = {row["start"]: row for row in read["starts"]}
    assert list(by) == ["empty", "given", "square", "fcc"], "in the page's order of starts"
    at = next(size for size in by["fcc"]["sizes"] if size["n"] == 16384)
    assert at["ran"] and at["seeds"] == 3 and at["seconds"] == [25.6, 28.16, 30.72], "fastest, median, slowest"
    assert by["fcc"]["growth"] == pytest.approx(1.0, abs=0.01), "its own growth between the last two sizes"
    ahead = next(size for size in by["fcc"]["sizes"] if size["n"] == 65536)
    assert not ahead["ran"] and ahead["priced_seconds"] == pytest.approx(28.16 * 4, rel=1e-3)
    assert by["square"]["sizes"][-1]["priced_seconds"] < by["fcc"]["sizes"][-1]["priced_seconds"] / 20, (
        "a start's cost is its own: the fcc chain is 32 times the square one's here")


def test_a_seed_s_memory_is_fitted_on_whole_seeds_and_a_start_alone_priced_from_its_edges_and_empty_s():
    read = S.reading(_Repo(_folder()), "law", room_bytes=68 * GIB, ladder=(65536, 262144, 1048576, 4194304))
    fit = read["fit"]
    assert fit["seeds"] == 9 and fit["from_n"] == 1024, "whole seeds from N=1,024"
    assert fit["bytes_an_edge"] == pytest.approx(AN_EDGE * 1.02, rel=0.05)
    assert 1.0 <= fit["worst_ratio"] < 1.05
    by = {row["start"]: row for row in read["starts"]}
    at = next(size for size in by["square"]["sizes"] if size["n"] == 1048576)
    whole = S.asks(fit, sum(edges for _, edges in STARTS.values()) * 1048576)
    assert at["edges"] == 2 * 1048576 and at["alone_bytes"] < whole / 3, "the square start and empty alone"
    assert at["alone_bytes"] == S.asks(fit, (2.0 + 1.0) * 1048576)
    assert by["square"]["reach_alone"] == 4194304 and by["fcc"]["reach_alone"] == 4194304
    tight = S.reading(_Repo(_folder()), "law", room_bytes=2 * GIB, ladder=(65536, 262144, 1048576, 4194304))
    reach = {row["start"]: row["reach_alone"] for row in tight["starts"]}
    assert reach["square"] == 1048576 and reach["fcc"] == 262144, (
        "with less room each start reaches as far as its own graph allows")


def test_a_seed_of_chosen_starts_is_priced_and_set_beside_what_it_held_never_fitted():
    partial = _seed(65536, 3, starts={k: STARTS[k] for k in ("empty", "given")}, campaign="9", peak=3 * GIB)
    read = S.reading(_Repo(_folder([partial]), chosen={"9"}), "law", room_bytes=68 * GIB,
                     ladder=(65536, 262144, 1048576, 4194304))
    by = {row["start"]: row for row in read["starts"]}
    assert read["fit"]["seeds"] == 9, "the fit reads whole seeds only"
    checked = by["given"]["checked"]
    assert checked == [{"n": 65536, "seed": 3, "peak": 3 * GIB, "priced": S.asks(read["fit"], 5.0 * 65536)}]
    assert by["square"]["checked"] == [], "a start the seed did not run is not checked by it"
    assert next(size for size in by["given"]["sizes"] if size["n"] == 65536)["ran"], "its time is the start's own"


def test_a_seed_whose_job_carries_a_start_list_is_partial_in_its_law_s_own_campaign():
    partial = _seed(65536, 3, starts={k: STARTS[k] for k in ("empty", "given")}, campaign="1", peak=3 * GIB)
    listed = [{"job_id": partial["job_id"], "campaign_id": "1",
               "spec_json": json.dumps({"execution": {"of_starts": ["random"]}})}]
    read = S.reading(_Repo(_folder([partial]), listed=listed), "law", room_bytes=68 * GIB,
                     ladder=(65536, 262144, 1048576, 4194304))
    by = {row["start"]: row for row in read["starts"]}
    assert read["fit"]["seeds"] == 9, "the fit reads whole seeds only"
    assert [row["seed"] for row in by["given"]["checked"]] == [3]


def test_a_law_with_too_little_to_fit_says_so_and_a_law_never_run_reads_nothing():
    few = [_seed(n, 0) for n in (64, 256)]
    read = S.reading(_Repo(few), "law", room_bytes=68 * GIB, ladder=(1024,))
    assert read["fit"] is None and all(size["alone_bytes"] is None for row in read["starts"] for size in row["sizes"])
    assert all(row["reach_alone"] is None for row in read["starts"])
    assert S.reading(_Repo([]), "law", room_bytes=None, ladder=(1024,)) == {
        "contract": S.CONTRACT, "said": S.SAID, "starts": [], "rungs": [], "fit": None}


def test_a_start_whose_chain_holds_no_edge_is_priced_and_a_law_with_no_fit_says_what_its_seeds_held():
    bare = dict(STARTS, empty=(0.10, 0.0))
    read = S.reading(_Repo([_seed(n, seed, starts=bare) for n in (1024, 4096) for seed in range(3)]), "law",
                     room_bytes=68 * GIB, ladder=(65536,))
    by = {row["start"]: row for row in read["starts"]}
    assert all(size["alone_bytes"] for row in read["starts"] for size in row["sizes"]), "a graph with no edge still holds its sites"
    assert by["empty"]["sizes"][-1]["edges"] == 0 and by["empty"]["sizes"][-1]["alone_bytes"] < by["fcc"]["sizes"][-1]["alone_bytes"]
    one = S.reading(_Repo([_seed(1024, seed, peak=(5 + seed) * 1024 ** 2) for seed in range(3)]), "law", room_bytes=68 * GIB, ladder=(4096,))
    assert one["fit"] is None or one["fit"]["bytes_an_edge"] > 0
    flat = S.reading(_Repo([_seed(n, seed, peak=9 * 1024 ** 2) for n in (1024, 4096) for seed in range(3)]), "law",
                     room_bytes=68 * GIB, ladder=(65536,))
    assert flat["fit"] is None, "a peak that does not grow with the edges has no price an edge"
    cells = {size["n"]: size for size in flat["starts"][0]["sizes"]}
    assert cells[1024]["alone_bytes"] is None and cells[1024]["held_bytes"] == 9 * 1024 ** 2 and cells[65536]["held_bytes"] is None
