from __future__ import annotations

from types import SimpleNamespace

from graph_scale_dynamics.operations import law_edges
from graph_scale_dynamics.scheduling import longer_runs, work_groups
from graph_scale_dynamics.services.worker import main as W


def test_edges_at_the_first_size_go_first_then_the_file_s_own_runs_and_then_the_larger_edges(monkeypatch):
    order: list = []
    monkeypatch.setattr(W, "claim_carried_for_owner", lambda *_a, **_k: order.append("carried"))
    monkeypatch.setattr(W, "claim_edges_for_owner", lambda _repo, _owner, laws=None, to_n=None: order.append(("edges", to_n, tuple(laws))))
    monkeypatch.setattr(work_groups, "verifying", lambda _repo: None)
    monkeypatch.setattr(longer_runs, "waiting", lambda _repo, _file: order.append("longer") or [])
    repo = SimpleNamespace(claim_job=lambda *_a, **more: order.append(("own", more["laws"])))
    assert W._claim_of_file(repo, "a", {"campaign": "7", "laws": ["x"]}) is None
    told = [one for at, one in enumerate(order) if at == 0 or order[at - 1] != one]
    assert told == ["carried", ("edges", law_edges.AT_N, ("x",)), ("own", ("x",)), ("edges", None, ("x",)), "longer"]
