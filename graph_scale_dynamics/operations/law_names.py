from __future__ import annotations

import json

from graph_scale_dynamics.dsl import dsl

SAID = ("a law's name is made of what its card shows and of nothing else. Before that rule the sweeps between two looks at a run were part of it, so a law made with another number of them has an older name. "
        "Written by hand in a folder that holds it under an older name, a law goes on under that one, because the name seeds its runs' random numbers, and it is found by both")
AT_ONCE = 500
_TODAY: dict[str, str] = {}


def today(spec: dict) -> str:
    return dsl.fingerprint(dsl.by_its_card(spec))


def _today_of(law: str, spec_json: str) -> str:
    try:
        spec = json.loads(spec_json)
        return law if dsl.cooling_schedule(spec) else today(spec)
    except (KeyError, TypeError, ValueError):
        return law


def known(repo) -> dict[str, str]:
    laws = [str(row["candidate_id"]) for row in repo.conn.execute("SELECT candidate_id FROM candidate_specs ORDER BY created_utc, candidate_id").fetchall()]
    missing = [law for law in laws if law not in _TODAY]
    for at in range(0, len(missing), AT_ONCE):
        part = missing[at:at + AT_ONCE]
        for row in repo.conn.execute(f"SELECT candidate_id, spec_json FROM candidate_specs WHERE candidate_id IN ({','.join('?' for _ in part)})", part).fetchall():
            _TODAY[str(row["candidate_id"])] = _today_of(str(row["candidate_id"]), str(row["spec_json"]))
    return {law: _TODAY[law] for law in laws if law in _TODAY}


def used_here(repo, spec: dict) -> tuple[str, dict]:
    name = today(spec)
    held = [law for law, now in known(repo).items() if now == name]
    if not held:
        return name, dsl.by_its_card(spec)
    law = name if name in held else held[0]
    row = repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (law,)).fetchone()
    return law, json.loads(row["spec_json"])


def held_as(repo, name: str) -> str:
    if repo.conn.execute("SELECT 1 FROM candidate_specs WHERE candidate_id=?", (str(name),)).fetchone() is not None:
        return str(name)
    return next((law for law, now in known(repo).items() if now == str(name)), str(name))


def others(repo, law: str) -> list[str]:
    names = known(repo)
    now = names.get(str(law))
    return [] if now is None else [*([now] if now != str(law) else []), *(held for held, own in names.items() if own == now and held not in (now, str(law)))]


__all__ = ["SAID", "held_as", "known", "others", "today", "used_here"]
