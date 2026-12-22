from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import mender_screen as S

ROOT = Path(__file__).resolve().parents[2]
HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"
P1 = next(law for law in json.loads((HELD / "positive_control_criterion.json").read_text(encoding="utf-8"))["laws"]
          if law["label"] == "P1")["spec"]


def test_each_lattice_a_law_is_started_from_has_its_edges_and_a_damage_takes_out_as_many_as_it_puts_in():
    for start, degree in (("square", 4), ("triangular", 6), ("cubic", 6), ("bcc", 8), ("fcc", 12), ("tesseract", 8)):
        edges = S.lattice(start, 4096)
        assert len(edges) == degree * 4096 // 2 == len(set(edges)), start
        assert all(0 <= a < b < 4096 for a, b in edges)
    whole = S.lattice("square", 4096)
    hurt = S.rewired(whole, 4096, 256, 7, "square")
    assert len(hurt["removed"]) == len(hurt["added"]) == 32 and len(hurt["edges"]) == len(whole)
    assert set(hurt["removed"]) <= set(whole) and not set(hurt["added"]) & set(whole)
    assert set(hurt["edges"]) == (set(whole) - set(hurt["removed"])) | set(hurt["added"])
    assert S.rewired(whole, 4096, 256, 7, "square") == hurt and S.rewired(whole, 4096, 256, 8, "square") != hurt
    with pytest.raises(ValueError):
        S.lattice("empty", 4096)
    with pytest.raises(ValueError):
        S.lattice("square", 5000)


def _cell(state: str) -> dict:
    return {"state": state, "did": "untouched", "reads": "its own", "d": 2.0, "flags": []}


def _shares(**over) -> dict:
    base = {"seeds": 3, "kept_whole": 1.0, "other_whole": 0.0, "untouched": 3, "still_there": 1.0, "back": 0.0,
            "back_in_whole": 1.0, "kept_damaged": 1.0 - 1 / 256, "other_damaged": 1 / 256, "damage_as_put": 3}
    return dict(base, **over)


def test_a_pair_is_run_from_the_lattice_whole_and_damaged_and_both_engines_read_alike():
    cold = dict(P1, dynamics=dict(P1["dynamics"], zero_temperature=True))
    by_hand = S.run_pair(cold, "square", 256, 3, 40, 16, simulate=E.run_simulation, engine="python")
    assert by_hand["edges"] == 512 and by_hand["rewired"] == 32 and by_hand["sweeps"] == 40
    assert by_hand["whole"] == {"kept": 512, "other": 0, "of_the_removed_present": 32}, (
        "at zero temperature nothing downhill leaves the lattice law's torus")
    hurt = by_hand["damaged"]
    assert 0 <= hurt["added_still_there"] <= 32 and 0 <= hurt["removed_back"] <= 32
    assert hurt["kept"] >= 512 - 32 - 512 // 4 and by_hand["energy"]["whole"] == -1024.0 < by_hand["energy"]["damaged"]
    found = S.run_pair(cold, "square", 256, 3, 40, 16, probe=True)
    assert {k: v for k, v in found.items() if k not in ("engine", "probes")} == {
        k: v for k, v in by_hand.items() if k != "engine"}, "the engine the host resolves makes the chain the Python engine makes"
    assert found["stopped_in"] is None and found["ended"] == {} and found["sweeps_made"] == {"whole": 40.0, "damaged": 40.0}
    assert set(found["probes"]) == {"plain", "whole", "damaged"} and found["probes"]["plain"] == found["probes"]["whole"]
    assert S.law_at(P1, 250)["dynamics"]["sweeps"] == 250 and P1["dynamics"]["sweeps"] == 250
    one = S.shares([by_hand])
    assert one["untouched"] == 1 and one["kept_whole"] == 1.0 and one["back_in_whole"] == 1.0 and one["seeds"] == 1


def _record(law: str, start: str, seed: int, word: str, *, control: str | None = None, back: float = 0.0,
            probe: bool = False) -> dict:
    edges, k = 8192, 32
    made = {S.MENDS: (0, k, edges, 0), S.CLEARS: (0, 1, edges - k, 0), S.EASES: (0, 1, edges - k, 16),
            S.SPREADS: (6, 1, edges - 40, 65), S.COLLAPSES: (0, 0, 300, 9000), S.FROZEN: (k, 0, edges - k, k)}[word]
    still, came, kept, other = made
    came = max(came, round(back * k)) if word not in (S.MENDS, S.FROZEN) else came
    record = {"law": law, "label": law[:6], "class": "the control" if control else "keeps " + start,
              "control": control, "start": start, "n": 4096,
              "seed": seed, "sweeps": 250, "one_in": 256, "engine": "made up", "edges": edges, "rewired": k,
              "whole": {"kept": edges, "other": 0, "of_the_removed_present": k},
              "damaged": {"kept": kept, "other": other, "added_still_there": still, "removed_back": came},
              "energy": {"whole": -1.0, "damaged": -0.9}}
    if probe:
        near = word in (S.MENDS, S.CLEARS)
        record["probes"] = {"plain": {"local_d_s": 2.0, "half_volume_radius": 32.0, "giant_fraction": 1.0},
                            "whole": {"local_d_s": 2.0, "half_volume_radius": 32.0, "giant_fraction": 1.0},
                            "damaged": {"local_d_s": 2.0 if near else 2.4, "half_volume_radius": 32.0 if near else 16.0,
                                        "giant_fraction": 1.0}}
    return record


def _made_up(words: dict) -> list[dict]:
    out = []
    for (law, start), (word, back) in words.items():
        for i, seed in enumerate((92601, 92602, 92603)):
            out.append(_record(law, start, seed, word, back=back, probe=i == 0,
                               control="P1" if law == "P1" else None))
    return out
