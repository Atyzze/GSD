from __future__ import annotations

from graph_scale_dynamics.operations import heal as H


def _chain(chain: str, moves: int = 6400, *, law: str = "l", n: int = 64, seed: int = 0, seconds: float = 2.0,
           **more) -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": chain, "ran": True, "moves": moves,
            "accepted_moves": 40, "final_edges": 120, "peak_edges": 130, "max_degree": 6, "work_units": 900,
            "seconds": seconds, **more}


def _seed(*chains: dict) -> dict[str, dict]:
    return {row["chain"]: row for row in chains}


def test_each_seed_of_the_record_is_judged_by_its_run_here_and_its_verdict():
    record = _seed(_chain("empty"), _chain("square"))
    assert H.judged(record, None)["verdict"] == H.UNREAD
    assert H.judged(record, _seed(_chain("ladder", certified=True)))["verdict"] == H.UNREAD, "no start in common"
    refused = H.judged(record, _seed(_chain("empty", certified=False, refused="AT_CEILING"), _chain("square")))
    assert refused == {"verdict": H.REFUSED, "why": "AT_CEILING"}
    assert H.judged(record, _seed(_chain("empty"), _chain("square")))["verdict"] == H.REFUSED, "no verdict, not taken"
    same = H.judged(record, _seed(_chain("empty", certified=True), _chain("square", certified=True)))
    assert same == {"verdict": H.VERIFIED, "chains": 2}
    sooner = H.judged(record, _seed(_chain("empty", 3200, certified=True), _chain("square", certified=True)))
    assert sooner["verdict"] == H.HEALED and sooner["longer_here"] == 0
    assert sooner["lengths"] == [{"chain": "empty", "record": 6400, "here": 3200}]
    apart = H.judged(record, _seed(_chain("empty", certified=True, final_edges=121), _chain("square", certified=True)))
    assert apart["verdict"] == H.DIFFERS and apart["apart"][0] == {"chain": "empty", "what": "final_edges",
                                                                   "record": 120, "here": 121}


def test_the_reading_counts_each_size_names_what_differs_and_prices_the_rest():
    zero = {"dsl_version": 1, "dynamics": {"kind": "equilibrium", "zero_temperature": True}, "terms": []}
    record = {"laws": {"z": {"spec": zero}, "w": {"spec": {"dynamics": {"kind": "equilibrium"}}}},
              "chains": [_chain("empty", law="z"), _chain("empty", law="z", n=256, seconds=8.0),
                         _chain("empty", law="w", seed=1), _chain("empty", law="w", n=256, seconds=8.0)]}
    healed = {"chains": [_chain("empty", 12800, law="z", certified=True, seconds=4.0, work_units=1800),
                         _chain("empty", law="w", seed=1, certified=True, accepted_moves=41, seconds=2.0)]}
    found = H.reading(record, healed)
    assert found["contract"] == H.CONTRACT and found["seeds"] == 4
    assert found["by_size"]["64"] == {H.VERIFIED: 0, H.HEALED: 1, H.DIFFERS: 1, H.REFUSED: 0, H.UNREAD: 0}
    assert found["by_size"]["256"][H.UNREAD] == 2
    assert found["differs_count"] == 1 and found["differs"][0]["law"] == "w"
    assert found["zero_temperature_longer_here"] == 1, "a zero-temperature seed read longer here than its record"
    cost = H.price(found, workers=2)
    assert cost["by_size"]["64"]["ratio_here"] == 1.5, "the work here against the record's, not this machine's seconds"
    assert cost["by_size"]["64"]["seconds_here_to_record"] == 1.5
    assert cost["by_size"]["256"]["ratio_here"] is None and cost["by_size"]["256"]["left_core_hours"] == round(16 / 3600, 2)
    assert cost["left_wall_hours"] == round(16 / 3600 / 2, 1)



def test_a_seed_continued_past_its_first_length_is_judged_by_its_last_run_and_compared_at_the_record_s():
    record = _seed(_chain("empty"), _chain("square"))
    continued = {"empty": [_chain("empty", certified=False, refused="NOT_SETTLED"), _chain("empty", 12800, certified=True)],
                 "square": [_chain("square", certified=True), _chain("square", 12800, certified=True)]}
    found = H.judged(record, continued)
    assert found["verdict"] == H.HEALED and found["certified_at_first"] is False and found["first_longer"] is False
    assert found["lengths"] == [{"chain": "empty", "record": 6400, "here": 12800},
                                {"chain": "square", "record": 6400, "here": 12800}]
    apart = {"empty": [_chain("empty", certified=False, refused="NOT_SETTLED", max_degree=7),
                       _chain("empty", 12800, certified=False, refused="NOT_SETTLED")], "square": [_chain("square")]}
    refused = H.judged(record, apart)
    assert refused["verdict"] == H.REFUSED and refused["apart"] == [{"chain": "empty", "what": "max_degree",
                                                                     "record": 6, "here": 7}]
    rows = [dict(row, law="l") for runs in apart.values() for row in runs]
    found = H.reading({"chains": list(record.values()), "laws": {}}, {"chains": rows})
    assert found["apart_refused"] == 1 and found["differs_count"] == 0 and found["differs"][0]["refused"] is True
    assert found["seconds"]["64"]["here_moves"] == 6400 + 12800 + 6400, "every run of a seed is its cost here"


def test_only_the_runs_made_here_are_read_against_the_record_its_own_rows_carried_into_the_dex_are_not():
    carried = _chain("empty", study="187", run="r1")
    record = {"study": "187", "chains": [carried], "laws": {}}
    healed = {"study": "191", "chains": [carried, _chain("empty", study="191", run="r1", certified=True)]}
    assert H.run_here(record, healed) == [healed["chains"][1]]
    assert H.reading(record, healed)["by_size"]["64"][H.VERIFIED] == 1
    alone = {"study": "187", "chains": [carried]}
    assert H.run_here(record, alone) == [], "a record read against itself has run nothing here"
    assert H.reading(record, alone)["by_size"]["64"][H.UNREAD] == 1

def test_a_class_that_changes_is_named_on_the_same_basis_here_and_in_the_record():
    from graph_scale_dynamics.observability import conditions as C
    def at(n, **words):
        return {"n": n, "starts": {name: {"state": words.get(name, "dark")} for name in C.ORDER}}
    record = {"a": dict(at(4096, bcc="kept"), above={"n": 16384}), "b": at(4096, bcc="kept"), "c": at(4096)}
    here = {"a": at(4096, bcc="kept"), "b": at(4096, bcc="kept", tesseract="another"), "d": at(4096), "e": at(1024)}
    found = H.class_changes(record, here)
    assert found["read_here"] == 3 and found["compared"] == 2 and found["changed"] == 1, found
    before = {name: "kept" if name == "bcc" else "dark" for name in C.ORDER}
    assert found["laws"] == [{"law": "b", "starts": ["tesseract"], "record": before,
                              "here": dict(before, tesseract="another")}]
    assert found["settled_compared"] == 0, "a law read here only to 4,096 is not set against words settled at 16,384"


def test_each_law_read_in_holds_the_decision_its_run_here_came_to():
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check
    dex = {"laws": [{"law": law} for law in ("kept", "healed", "apart", "alone", "owed", "own")]}
    state = {"seeded": [{"bundle": "dex_187", "selected": True, "laws": {"kept": {}},
                         "laws_only": {"healed": None, "apart": None, "alone": None, "owed": None}}],
             dex_check.STATE: {"laws": {"kept": {"verdict": "confirmed", "agree": 8, "differ": 0, "prior": True},
                                        "healed": {"verdict": "read", "agree": 0, "prior": True, "sizes": [64]},
                                        "apart": {"verdict": "denied", "differ": 2},
                                        "alone": {"verdict": "unmatched"}}}}
    D.with_decisions(D.with_trails(dex), state)
    decided = {e["law"]: (e["trail"].get("read_again") or {}).get("decision") for e in dex["laws"]}
    assert decided == {"kept": D.KEPT, "healed": D.HEALED, "apart": D.INVALIDATED, "alone": D.RERUN,
                       "owed": D.OWED, "own": None}, "a law the folder drew itself was read in from no record"
    healed = next(e for e in dex["laws"] if e["law"] == "healed")["trail"]["read_again"]
    assert healed["record"] == "dex_187" and healed["prior"] is True and healed["rule"] == D.DECISION_RULE
    fed = {"laws": [{"law": "fed"}]}
    D.with_decisions(D.with_trails(fed), {"seeded": [{"bundle": "laws.json", "selected": True, "hand_fed": True,
                                                       "laws": {}, "laws_only": {"fed": None}}],
                                          dex_check.STATE: {"laws": {"fed": dex_check.beside_hand_fed(
                                              {"verdict": "unmatched", "agree": 0, "differ": 0})}}})
    assert fed["laws"][0]["trail"]["read_again"]["decision"] == D.READ_HERE, (
        "1004: a hand-fed law has no record to keep or heal; its runs here are its reading, and it may be zoned")
