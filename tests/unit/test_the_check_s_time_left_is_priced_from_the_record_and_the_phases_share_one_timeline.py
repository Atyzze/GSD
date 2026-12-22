from __future__ import annotations

import random

from graph_scale_dynamics.operations import dex_check, dex_groups

SIZES = [64, 256, 1024, 4096]


def _chain(law: str, n: int, seed: int, seconds: float, source: str, start: str = "empty") -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": 0, "init": start, "ran": True, "seconds": seconds,
            "source": source}


def test_a_law_s_recorded_seconds_at_a_size_are_one_run_s_one_start_of_one_seed_averaged_over_runs_and_sources():
    rows = {"a": [_chain("a", 4096, seed, 10.0, "study 182's folder", start) for seed in (0, 1, 2) for start in ("empty", "bcc")]
            + [_chain("a", 4096, 0, 40.0, "study 178's folder")]
            + [dict(_chain("a", 4096, 5, 99.0, "study 178's folder"), ran=False)]
            + [dict(_chain("a", 64, 0, 1.0, "study 182's folder"), seconds=None)],
            "b": []}
    assert dex_check.seconds_of(rows) == {"a": {"4096": 25.0}}, (
        "two starts of ten seconds a seed in one source, one of forty in another: ten and forty, twenty-five; a run is one start of one "
        "seed, so a record's time is one start's and never eight summed; a chain that did not run or holds no time counts for nothing")


def _world(laws: int, rng: random.Random):
    recorded, truth = {}, {}
    for index in range(laws):
        law = f"law{index}"
        heavy = rng.choice([0.2, 1.0, 1.0, 6.0, 40.0])
        recorded[law] = {str(n): round(heavy * (n / 64) ** 1.3 * 0.01, 4) for n in SIZES}
        truth[law] = {n: 1.8 + 1.35 * recorded[law][str(n)] * rng.uniform(0.8, 1.25) for n in SIZES}
    return recorded, truth


def test_what_a_check_has_left_is_within_a_factor_of_two_of_what_it_then_takes_from_its_first_seed_to_its_last():
    rng = random.Random(919)
    recorded, truth = _world(120, rng)
    laws, seeds = sorted(recorded), 3
    order = [(law, n) for n in SIZES for law in laws]
    whole = sum(truth[law][n] * seeds for law, n in order)
    for share in (0.0, 0.1, 0.3, 0.6, 0.9):
        done = order[:int(share * len(order))]
        cells = {(law, n): {"done": seeds} for law, n in done}
        walls = {(law, n): truth[law][n] for law, n in done}
        typical = {}
        rows = dex_groups._by_size(laws, SIZES, cells, typical, seeds, recorded, walls)
        told = sum(row["left_seconds"] for row in rows)
        left = whole - sum(truth[law][n] * seeds for law, n in done)
        assert 0.5 <= told / left <= 2.0, (share, round(told), round(left))
        assert not any(row["rough"] for row in rows), "nothing is guessed where the record holds every law's time"
        assert sum(row["by_record"] for row in rows) == (len(order) - len(done)) * seeds
    by_typical = dex_groups._by_size(laws, SIZES, {}, {64: 2.0}, seeds)
    assert by_typical[0]["left_seconds"] == 2.0 * len(laws) * seeds and not by_typical[0]["rough"]
    assert by_typical[3]["rough"] and by_typical[3]["by_record"] == 0, "with no record and no run at a size, the time is a guess and says so"


def test_the_ratio_of_this_host_s_wall_time_to_the_record_is_learned_size_by_size_from_five_laws_on():
    recorded = {f"l{i}": {"64": 0.05, "4096": 100.0} for i in range(8)}
    walls = {(f"l{i}", 64): 2.0 for i in range(8)}
    walls.update({(f"l{i}", 4096): 150.0 for i in range(4)})
    assert dex_groups.wall_ratio(64, walls, recorded) == 40.0, "a small size is all overhead: forty times its chains' seconds"
    assert dex_groups.wall_ratio(4096, walls, recorded) == 1.0, "four laws are too few to learn from: the record as it is"
    walls[("l4", 4096)] = 150.0
    assert dex_groups.wall_ratio(4096, walls, recorded) == 1.5
    assert dex_groups.wall_ratio(1024, walls, recorded) == 1.0


def _check(run_here: list[str], **more) -> dict:
    return dict({"done": 311, "of": 311, "run_here": len(run_here), "run_here_laws": run_here, "carried": 298, "cannot": 1,
                 "classed": 260, "to_class": 260,
                 "by_n": [{"n": 4096, "running": 0, "left_seconds": 0.0, "rough": False, "by_record": 0}]}, **more)


def test_every_phase_from_the_read_in_to_the_push_is_a_row_from_the_first_minute_each_with_its_own_share():
    started = {"dex_check": {"began_utc": "2026-12-02T06:04:45Z", "laws": {}}, "register": {"mode": "as recorded"}}
    first = dex_groups.timeline(started, _check(["a", "b"], by_n=[{"n": 64, "running": 2, "left_seconds": 120.0}]),
                                now="2026-12-02T06:05:45Z")
    assert [p["key"] for p in first] == ["read", "verify", "class", "zone", "push"], "every phase, before it begins"
    assert [p["state"] for p in first] == ["done", "under way", "not begun", "not begun", "not begun"]
    assert first[0]["carried"] == 298 and first[0]["cannot"] == 1 and first[0]["mode"] == "as recorded"
    assert first[1]["share"] == 0.0 and first[1]["of"] == 2 and first[1]["left_seconds"] == 60.0, (
        "two laws to run here, two runs on them: what the workers have left over the runs on it now")
    assert dex_groups.phase_now(first)["key"] == "verify"
    assert first[2]["share"] == 0.0 and first[2]["steps"][0]["done"] == 260 and not first[2]["steps"][1]["chosen"], (
        "938: the class phase, not begun, has no share, even with every law classed at 4,096 from the readings in")
    laws = {"a": {"verdict": "confirmed", "at": "2026-12-02T06:06:59Z"}, "b": {"verdict": "confirmed", "at": "2026-12-02T06:10:13Z"},
            "c": {"verdict": "carried", "at": "2026-12-02T06:04:45Z"}}
    later = {"dex_check": {"began_utc": "2026-12-02T06:04:45Z", "done_utc": "2026-12-02T06:23:43Z", "laws": laws},
             "dex_groups": {"second": {"n": 16384, "seeds": 1, "wanted": 118, "read": 118, "waiting": 0,
                                       "since_utc": "2026-12-02T06:10:14Z", "done_utc": "2026-12-02T06:23:43Z"}},
             "zoning": {"zones": {"offered": 24, "searched": 4, "passed_over": 3, "mapped": 4, "left": 17},
                        "now": [{"zone": 4, "place": 4, "of": 24}], "done": False, "since_utc": "2026-12-02T06:23:43Z",
                        "hours_left": 8.3, "zones_an_hour": 2.04},
             "pushed": [], "pushed_done": [{"law": "z1", "by": "zone S184-C8-3a8569fc", "since": "2026-12-02T06:48:25Z",
                                            "ended_utc": "2026-12-02T06:57:43Z", "until": 65536},
                                           {"law": "h1", "by": "a lucky hit: random reads 1.948", "since": "2026-12-02T06:50:00Z",
                                            "until": 16384}]}
    found = dex_groups.timeline(later, _check(["a", "b"]), now="2026-12-02T08:21:37Z")
    verify, klass, zone, push = found[1], found[2], found[3], found[4]
    assert verify["state"] == "done" and verify["finished"] == "2026-12-02T06:10:13Z" and verify["confirmed"] == 2
    assert verify["trusted"] == 298, "the laws trusted as recorded are said, never counted as verified"
    assert klass["began"] == "2026-12-02T06:10:13Z" and klass["finished"] == "2026-12-02T06:23:43Z"
    assert [(s["n"], s["done"], s["of"]) for s in klass["steps"]] == [(4096, 260, 260), (16384, 118, 118)], (
        "the second size is the class's second step, not a phase of its own")
    assert zone["state"] == "under way" and (zone["done"], zone["of"]) == (7, 24) and zone["share"] == round(7 / 24, 4)
    assert zone["left_seconds"] == 29880.0 and zone["searching"] == [{"zone": 4, "place": 4, "of": 24}]
    assert (push["done"], push["of"], push["to"]) == (1, 1, [65536]), "a zone's central law, not a lucky hit"
    assert push["state"] == "under way", "a push runs beside the zoning and is not done before it"
    assert dex_groups.phase_now(found)["key"] == "zone", "the phase now is the first not done"
    half = dict(later, dex_check=dict(later["dex_check"], done_utc=None),
                dex_groups={"second": {"n": 16384, "seeds": 1, "wanted": 118, "read": 59, "waiting": 59,
                                       "since_utc": "2026-12-02T06:10:14Z"}}, zoning={})
    klass = dex_groups.timeline(half, _check(["a", "b"]), now="2026-12-02T06:17:14Z")[2]
    assert klass["state"] == "under way" and klass["share"] == 0.5 and (klass["done"], klass["of"]) == (59, 118), (
        "939: the class phase counts its own work, the laws read again at 16,384: half of them, half its share")
    assert klass["unit"] == "laws read at N=16,384" and "eight starts" in klass["what"]
    assert [p["unit"] for p in found] == ["laws", "laws", "laws read at N=16,384", "zones", "central laws"]
    assert klass["left_seconds"] == 420.0, "59 left at 59 in seven minutes: seven more"
    assert dex_groups.timeline({}, {"done": 0, "of": 0, "by_n": []}, now="2026-12-01T14:08:10Z")[0]["state"] == "not begun"


def test_a_dex_read_in_later_keeps_the_phases_the_first_dex_began_and_each_dex_says_its_own_check():
    laws = {"a": {"verdict": "confirmed", "at": "2026-12-09T13:02:00Z"},
            "b": {"verdict": "confirmed", "at": "2026-12-09T13:10:13Z"},
            "p": {"verdict": "read", "at": "2026-12-09T16:20:00Z"}}
    state = {"dex_check": {"began_utc": "2026-12-09T13:00:00Z", "done_utc": "2026-12-09T13:45:14Z", "laws": laws},
             "dex_groups": {"second": {"n": 16384, "seeds": 1, "wanted": 120, "read": 118, "waiting": 2,
                                       "since_utc": "2026-12-09T13:10:14Z"}},
             "zoning": {"zones": {"offered": 24, "searched": 20, "passed_over": 4, "mapped": 18, "left": 0},
                        "done": True, "since_utc": "2026-12-09T13:45:14Z", "done_utc": "2026-12-09T15:00:00Z"},
             "register": {"reads": {"dex_190": {"mode": "as recorded", "since_utc": "2026-12-09T13:00:00Z"},
                                    "dex_187": {"mode": "unverified prior", "since_utc": "2026-12-09T15:20:00Z"}}},
             "seeded": [{"bundle": "dex_190", "laws": {"a": {}, "b": {}}},
                        {"bundle": "dex_187", "laws": {"p": {}, "q": {}, "r": {}}}]}
    found = dex_groups.timeline(state, _check(["a", "b", "p", "q", "r"]), now="2026-12-09T16:31:00Z")
    read, verify, klass, zone = found[0], found[1], found[2], found[3]
    assert verify["state"] == "under way" and (verify["done"], verify["of"]) == (3, 5), "dex 187's laws owed their check"
    assert klass["state"] == "under way" and klass["began"] == "2026-12-09T13:10:14Z", (
        "the class phase the first dex began is under way again for the later dex's laws, never not begun")
    assert klass["left_seconds"] == 204.2, "the later dex's two laws left at the pace of the classing so far"
    assert zone["state"] == "done" and zone["began"] == "2026-12-09T13:45:14Z", "the zoning the first dex ended stays"
    assert [(d["bundle"], d["mode"], d["judged"], d["laws"], d["state"]) for d in verify["dexes"]] == [
        ("dex_190", "as recorded", 2, 2, "done"), ("dex_187", "unverified prior", 1, 3, "under way")]
    assert verify["dexes"][0]["ended_utc"] == "2026-12-09T13:10:13Z" and verify["dexes"][1]["ended_utc"] is None
    assert read["dexes"] == verify["dexes"], "the read in says each dex too"
    laws.update({"q": {"verdict": "read", "at": "2026-12-09T17:00:00Z"}, "r": {"verdict": "denied", "at": "2026-12-09T17:05:00Z"}})
    state["dex_groups"]["second"].update(read=120, waiting=0)
    done = dex_groups.timeline(state, _check(["a", "b", "p", "q", "r"]), now="2026-12-09T17:10:00Z")
    assert done[1]["state"] == "done" and done[1]["finished"] == "2026-12-09T17:05:00Z"
    assert done[2]["state"] == "done" and done[2]["finished"] == "2026-12-09T17:05:00Z", (
        "the class phase ends no earlier than the later dex's check")
