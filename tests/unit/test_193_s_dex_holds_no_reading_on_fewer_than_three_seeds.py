from __future__ import annotations

from graph_scale_dynamics.operations import dex_export, register
from graph_scale_dynamics.operations import study_design as SD


def _row(law, n, seeds, source, *, here=False, seed_list=None, campaign="1"):
    listed = list(range(12, 12 + seeds)) if seed_list is None else seed_list
    return {"law": law, "n": n, "seeds": seeds, "seed_list": listed, "source": source, "campaign_id": campaign,
            "here": here, "science": "s"}


ROWS = [_row("a", 4096, 3, "study 193's folder", here=True),
        _row("a", 16384, 1, "study 193's folder", here=True, campaign="7"),
        _row("b", 16384, 2, "study 193's folder", here=True, campaign="8"),
        _row("c", 1024, 1, "study 191's folder", seed_list=[]),
        _row("c", 1024, 3, "study 192's folder"),
        _row("d", 4096, 6, "study 193's folder", here=True)]


def test_a_reading_is_judged_on_the_seeds_it_summarizes_and_one_left_out_is_counted():
    kept, under = register.at_least_seeds(ROWS, 3)
    assert [(r["law"], r["n"], r["seeds"]) for r in kept] == [("a", 4096, 3), ("c", 1024, 3), ("d", 4096, 6)]
    assert under["readings"] == 3 and under["here"] == 2 and under["imported"] == 1
    assert under["by_source"] == {"study 193's folder": 2, "study 191's folder": 1}
    assert under["by_seeds"] == {"1": 2, "2": 1}
    assert "nothing measured rewritten" in under["words"]
    assert register.at_least_seeds(ROWS, 0) == (ROWS, None), "a design that asks nothing keeps every reading"


def test_193_s_design_asks_three_and_192_s_asks_nothing():
    assert SD.dex_seeds_at_least("193") == 3
    assert SD.dex_seeds_at_least("192") == 0
    assert register.seeds_at_least({"made_by": {"study": "193"}}, None) == 3
    assert register.seeds_at_least({}, {"study": "192"}) == 0


def test_the_register_of_193_s_dex_leaves_them_out_and_192_s_keeps_them():
    def dex(study):
        rungs = [{k: v for k, v in row.items() if k not in ("here", "seed_list")} for row in ROWS]
        return {"made_by": {"folder": f"study {study}'s folder", "folder_id": f"f{study}", "study": study},
                "laws": [], "chains": [], "rungs": rungs}

    ours = register.of(dex("193"))
    assert sorted((r["law"], r["n"]) for r in ours["readings"]) == [("a", 4096), ("c", 1024), ("d", 4096)]
    assert ours["counts"]["readings"] == 3 and ours["under_seeds"]["readings"] == 3
    theirs = register.of(dex("192"))
    assert len(theirs["readings"]) == len(ROWS) and "under_seeds" not in theirs


def test_the_written_dex_says_how_many_it_left_out():
    _kept, under = register.at_least_seeds(ROWS, 3)
    said = dex_export.words({"under_seeds": under})
    assert said == ["3 readings on fewer than 3 seeds left out (1 read in, 2 run here): their chains kept, each reading "
                    "in the dex or bundle it came from"]
    assert dex_export.words({"under_seeds": {"readings": 0, "seeds_at_least": 3}}) == []
