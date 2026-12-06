from __future__ import annotations

from graph_scale_dynamics.observability import fingerprint as F
from graph_scale_dynamics.operations import dex as D, dex_check, register as R

ROW = dict(law="a", n=64, seed=0, replicate=0, chain=0, init="empty", ran=True, moves=100, accepted_moves=20,
           final_edges=10, peak_edges=20, max_degree=3, work_units=1000, termination="certified", science="s",
           source="there")


def _made(n: int = 4096, level: float = 2.0, without: str | None = None) -> dict:
    probes = {probe: {"at": level, "trend": F.STEADY} for probe in F.PROBES if probe != without}
    return {"n": n, "starts": {"empty": {"state": "unmoved", "probes": probes}}}


def test_a_check_stored_before_coverage_was_counted_reads_as_it_did():
    stored = {"agree": 96, "differ": 0, "by": "there", "sizes": [4096], "against": ["one"]}
    assert R.counter_agreement(stored)
    assert dex_check.verdict_of(stored) == "confirmed" and R.verdict_of(stored, None) == R.TO_THE_BIT


def test_coverage_is_carried_and_does_not_decide():
    further = D.verify([ROW], [ROW, dict(ROW, n=128, moves=200), dict(ROW, moves=300)], by="here", science="s")["a"]
    assert (further["agree"], further["differ"], further["other_length"], further["chains"]) == (1, 0, 1, 3)
    assert further["complete"] is False and dex_check.verdict_of(further) == "confirmed"
    differing = D.verify([ROW], [dict(ROW, accepted_moves=21)], by="here", science="s")["a"]
    assert differing["complete"] is True and dex_check.verdict_of(differing) == "denied"


def test_two_records_that_disagree_never_confirm():
    other = dict(ROW, accepted_moves=99, source="elsewhere")
    for recorded in ([ROW, other], [other, ROW]):
        check = D.verify(recorded, [dict(ROW, source="here")], by="here", science="s")["a"]
        assert check["conflicts"] == 1 and not R.counter_agreement(check)
        assert dex_check.verdict_of(check) == "denied" and R.verdict_of(check, None) == R.OTHERWISE


def test_what_reads_apart_names_a_missing_probe_and_another_size():
    whole, lacking, deeper = _made(), _made(without=F.PROBES[0]), _made(n=16384, level=2.6)
    assert [(row["what"], row["recorded"], row["read"]) for row in F.differs(lacking, whole)] == [(F.PROBES[0], None, 2.0)]
    assert len(R.reads_as(lacking, whole)) == 1
    assert len(F.differs(whole, deeper)) == len(F.PROBES) == len(R.reads_as(whole, deeper))
    assert F.differs(whole, _made()) == [] and R.reads_as(whole, _made()) == []


def test_another_size_or_a_missing_probe_still_verifies_nothing():
    whole, lacking, deeper = _made(), _made(without=F.PROBES[0]), _made(n=16384, level=2.6)
    assert F.alike(whole, deeper)[0] is None and F.alike(lacking, whole)[0] is None
    for ours in (deeper, lacking):
        noted = R.note({}, "a" * 64, check=None, recorded=whole, ours=ours, campaign="1", n=4096, whole=True)
        assert noted["how"] == R.INSUFFICIENT and not noted["here"]
