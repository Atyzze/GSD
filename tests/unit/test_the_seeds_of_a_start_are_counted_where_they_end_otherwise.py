from __future__ import annotations

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import limit_sweep as LS
from graph_scale_dynamics.research import seeds_agree as SA


def _run(start, seed, degree=3.0, *, law="a", n=4096, moves=100, share=0.9, kept=0, cap=False, **more):
    return dict({"campaign_id": 0, "candidate_id": law, "n": n, "chain": start, "seed": seed, "moves": moves, "final_mean_degree": degree, "largest_piece": {"share": share}, "ended_at_cap": cap,
                 "start_counts": {"edges": 100, "kept": kept}, "ran": True}, **more)


def test_each_seed_has_a_word_of_its_own():
    assert SA.word(_run("empty", 0, 0.0)) == CL.EMPTIES and SA.word(_run("bcc", 0, 8.0, kept=60)) == LS.KEPT and SA.word(_run("given", 0, 8.0, kept=60)) == CL.WEB
    assert SA.word(_run("bcc", 0, 2.0)) == CL.STRINGS and SA.word(_run("bcc", 0, 3.0, share=0.2)) == CL.PIECES and SA.word(_run("bcc", 0, 32.0, cap=True)) == CL.AT_CAP
    assert SA.word({"chain": "bcc"}) is None


def test_a_start_is_split_where_three_seeds_do_not_all_say_the_same_and_the_longest_run_speaks():
    runs = [_run(start, seed) for start in LS.STARTS for seed in (0, 1, 2)]
    runs += [_run("bcc", 2, 32.0, cap=True, moves=200), _run("fcc", 2, 0.0, moves=50), _run("fcc", 1, 0.0, moves=900, ran=False)]
    row, = SA.counted(SA.words(runs))
    assert (row["starts"], row["split"], row["laws"], row["laws_split"]) == (8, 1, 1, 1) and row["between"] == {f"{CL.WEB} or {CL.AT_CAP}": 1}
    assert row["named"] == [["a", "bcc", {0: CL.WEB, 1: CL.WEB, 2: CL.AT_CAP}]]
    assert SA.counted(SA.words(runs[:2])) == [], "two seeds are no count"


def test_the_tool_prints_each_size_and_names_the_split_starts(tmp_path, monkeypatch, capsys):
    from tools import seeds_agree as tool
    monkeypatch.setattr(tool.S194, "table", lambda _log, name: [_run("bcc", 0), _run("bcc", 1), _run("bcc", 2, 0.0)] if name == "chains" else [])
    assert tool.main([str(tmp_path), "--named", "4096", "--json", str(tmp_path / "found.json")]) == 0
    said = capsys.readouterr().out
    assert "campaign 0 N=4,096: 1 of 1 starts split (100.0%)" in said and f"a bcc: seed 0 {CL.WEB}, seed 1 {CL.WEB}, seed 2 {CL.EMPTIES}" in said and (tmp_path / "found.json").is_file()
