from __future__ import annotations

CONTRACT = "gsd-dex-strip-2"
PHASE_OF = {"import": "read", "re-run": "verify", "classify": "class", "bounds": "zone", "push": "push"}
NOT_BEGUN, UNDER_WAY, DONE = "not begun", "under way", "done"
WHAT = {
    "import": "the dex's laws and zones taken into this folder from its import folder, and how each is taken",
    "re-run": "the laws run here again and compared with the dex chain by chain; a law trusted as recorded is not run",
    "classify": ("each law's eight starts read at N=4,096, then again at N=16,384 on the seeds the design asks: a class "
                 "is what holds at both"),
    "bounds": "each candidate zone searched, its couplings stepped and halved until its edges hold, or passed over",
    "push": "the central law of each mapped zone pushed to its N limit",
}


def _phase_step(name: str, phase: dict | None) -> dict:
    phase = phase or {}
    keep = ("done", "of", "share", "state", "began", "finished", "elapsed_seconds", "left_seconds", "unit", "rough")
    found = {key: phase.get(key) for key in keep}
    found.update(step=name, key=PHASE_OF[name], what=WHAT[name], kind="phase")
    found["state"] = found["state"] or NOT_BEGUN
    found["share"] = float(found["share"] or 0.0)
    found["done"], found["of"] = int(found["done"] or 0), int(found["of"] or 0)
    return found


def _central_step(step: dict, said: dict | None, entry: dict | None) -> dict:
    said, entry = said or {}, entry or {}
    need = entry.get("of_central_laws") or {}
    name = str(step["entry"])
    laws = int(said.get("laws") or 0)
    held = (said.get("held_laws") or {}).get(name)
    held = None if held is None else min(laws, int(held))
    settled = int((said.get("settled_laws") or {}).get(name) or 0)
    settled = 0 if held is None else min(laws - held, settled)
    owed, under_way = int(said.get("owed") or 0), int(said.get("under_way") or 0)
    if not laws:
        state = NOT_BEGUN
    elif held is not None and held + settled >= laws:
        state = DONE
    else:
        state = UNDER_WAY if under_way or said.get("at") else NOT_BEGUN
    share = ((held + settled) / laws) if (laws and held is not None) else 0.0
    return {"step": str(step["step"]), "key": name, "kind": "central", "version": step.get("version"),
            "done": (held or 0) + settled, "held": held or 0, "settled": settled,
            "cannot": [{key: one.get(key) for key in ("law", "class", "n", "seed", "why")}
                       for one in said.get("cannot_said") or [] if one.get("requirement") in (None, name)],
            "pushed": int(said.get("pushed") or 0), "of": laws, "share": 1.0 if state == DONE else min(share, 0.999), "state": state,
            "unit": "central laws", "owed": owed, "under_way": under_way, "waits": int(said.get("waits") or 0),
            "at": said.get("at"), "sizes": list(need.get("sizes") or []), "seeds": need.get("seeds"),
            "what": f"{name}: {str(entry.get('definition') or '').split('. ')[0]}" if entry.get("definition") else name}


CHECKED = ("import", "re-run")


def checked(timeline: list[dict] | None) -> list[dict]:
    by_key = {str(phase.get("key")): phase for phase in timeline or []}
    return [_phase_step(name, by_key.get(PHASE_OF[name])) for name in CHECKED]


def of(timeline: list[dict] | None, *, register: dict | None = None, central: dict | None = None) -> dict:
    from graph_scale_dynamics.observability import measurement_register as R
    register = R.load() if register is None else register
    by_key = {str(phase.get("key")): phase for phase in timeline or []}
    entries = {str(entry.get("name")): entry for entry in register.get("entries") or []}
    steps = []
    for step in R.steps(register):
        name = str(step["step"])
        if name in PHASE_OF:
            steps.append(_phase_step(name, by_key.get(PHASE_OF[name])))
        else:
            steps.append(_central_step(step, central, entries.get(str(step.get("entry")))))
    current = next((one["step"] for one in steps if one["state"] != DONE), None)
    return {"contract": CONTRACT, "steps": steps, "current": current,
            "now": [one["step"] for one in steps if one["state"] == UNDER_WAY]}


__all__ = ["CHECKED", "CONTRACT", "DONE", "NOT_BEGUN", "PHASE_OF", "UNDER_WAY", "WHAT", "checked", "of"]
