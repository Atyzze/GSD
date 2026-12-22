from __future__ import annotations

import json

from graph_scale_dynamics.operations import start_costs as S
from graph_scale_dynamics.scheduling.job_creation import OF_STARTS


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return list(self._rows)


class _Conn:
    def __init__(self, seeds, chosen_jobs):
        self.seeds, self.chosen_jobs = seeds, chosen_jobs

    def execute(self, sql, given=()):
        if "FROM campaigns" in sql:
            return _Rows([])
        if "FROM jobs" in sql:
            return _Rows([{"job_id": job, "campaign_id": "4", "spec_json": json.dumps({"execution": {OF_STARTS: starts}})}
                          for job, starts in self.chosen_jobs.items()])
        return _Rows(self.seeds)


class _Repo:
    def __init__(self, conn):
        self.conn = conn


def seed(n: int, number: int, starts: tuple[str, ...], job: str) -> dict:
    chains = [{"start": start, "seconds": 1.0 + number, "skipped": False, "final": {"peak_edge_count": n}} for start in starts]
    return {"n": n, "seed": number, "campaign_id": "4", "job_id": job, "chains_json": json.dumps(chains), "peak": 100 * n}


EVERY = ("empty", "given", "square", "bcc")


def test_a_size_counts_each_seed_once_those_of_every_start_and_those_of_chosen_starts_apart():
    seeds = [seed(64, 0, EVERY, "w0"), seed(64, 1, EVERY, "w1"), seed(64, 2, EVERY, "w2"),
             seed(64, 3, ("empty", "given"), "p3"), seed(64, 4, ("empty", "given"), "p4"),
             seed(64, 5, ("empty", "given", "square"), "p5"), seed(256, 0, EVERY, "w256")]
    chosen = {"p3": ["empty", "random"], "p4": ["empty", "random"], "p5": ["empty", "random", "square"]}
    found = S.reading(_Repo(_Conn(seeds, chosen)), "a" * 64, room_bytes=None, ladder=(64, 256, 1024))
    assert found["contract"] == "gsd-start-costs-4"
    assert found["rungs"] == [{"n": 64, "seeds": 6, "of_every_start": 3, "of_chosen_starts": 3},
                              {"n": 256, "seeds": 1, "of_every_start": 1, "of_chosen_starts": 0}], found["rungs"]
    cells = {row["start"]: {size["n"]: size["seeds"] for size in row["sizes"]} for row in found["starts"]}
    assert (cells["empty"][64], cells["given"][64], cells["square"][64], cells["bcc"][64]) == (6, 6, 4, 3), (
        "each start's cell counts the seeds that ran it, and the size's count is every seed once, whatever it ran", cells)
    assert all(cells[start][64] <= found["rungs"][0]["seeds"] for start in cells)


def test_a_seed_kept_by_two_campaigns_at_a_size_is_one_seed_there():
    seeds = [seed(64, 0, EVERY, "w0"), dict(seed(64, 0, EVERY, "w0b"), campaign_id="1")]
    found = S.reading(_Repo(_Conn(seeds, {})), "b" * 64, room_bytes=None, ladder=(64,))
    assert found["rungs"] == [{"n": 64, "seeds": 1, "of_every_start": 1, "of_chosen_starts": 0}]


def test_a_law_with_no_seed_kept_has_no_rungs():
    found = S.reading(_Repo(_Conn([], {})), "c" * 64, room_bytes=None, ladder=(64,))
    assert found["rungs"] == [] and found["starts"] == []
