from __future__ import annotations

import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import dex as D

CONTRACT = "gsd-dex-press-1"
RULE = ("each part read as a folder reads a dex in, a record made before every run carried its verdict kept apart "
        "(its laws given no reading and no class); the parts merged by one rule; the class numbers a dex with "
        "verdicts gave kept and the rest matched to them by their eight words; every class with its centre and bounds")


def matching(parts: list[dict]) -> list[dict]:
    from graph_scale_dynamics.operations import names
    out = []
    for index, part in enumerate(parts[1:], start=1):
        theirs = set(((part.get(names.KEY) or {}).get(names.NUMBERED)) or {})
        held = set(((D.registers_of(parts[:index]).get(names.KEY) or {}).get(names.NUMBERED)) or {})
        out.append({"part": str(part.get("name") or ""), "classes": len(theirs), "matched": len(theirs & held),
                    "new": len(theirs - held)})
    return out


def matching_words(found: list[dict]) -> list[str]:
    return [f"{one['part']}: {one['classes']:,} classes, {one['matched']:,} matched by their words to a class of "
            f"the parts before it, {one['new']:,} new" for one in found]


def press(paths, *, out: Path, label: str | None = None, science: dict | None = None, made_by: dict | None = None,
          verify_to=None, heal=None) -> dict:
    from graph_scale_dynamics.operations import prior
    began = time.monotonic()
    parts = [D.read_in(path) for path in paths or []]
    healed = None
    if heal:
        from graph_scale_dynamics.operations import heal as H
        record, folder = (D.read_part(path) for path in heal)
        healed = H.applied(record, folder)
    every = parts + ([healed] if healed is not None else [])
    if not every:
        raise ValueError("name a dex or study bundle, or a record to heal and the dex of the folder that read it again")
    if science is None:
        from graph_scale_dynamics.reporting import science_contract
        science = science_contract.science()[0]
    label = label or "_".join(sorted({str(part.get("study") or "x") for part in every}))
    dex = D.merge(every, science=science, made_by=dict(made_by or {"build": None, "folder": "tools/dex.py"},
                                                         study=label), verify_to=verify_to)
    kept_apart = prior.total(parts)
    from graph_scale_dynamics.operations import dex_export
    held = dex_export.held_laws(every, [{"laws": {str(entry["law"]): entry for entry in dex["laws"]}}])
    if kept_apart or held:
        dex["held_back"] = {**({"prior": kept_apart} if kept_apart else {}),
                            **({"held": held, "laws": len(held), "law_ids": [one["law"][:12] for one in held[:40]]}
                               if held else {})}
        changes = dex.get("changes") or {}
        dex["changes"] = dict(changes, words=list(changes.get("words") or []) + prior.words(kept_apart))
    from graph_scale_dynamics.operations import retired
    said_retired = retired.words(retired.mark(dex, None), every)
    changes = dex.get("changes") or {}
    dex["changes"] = dict(changes, words=list(changes.get("words") or []) + said_retired)
<<<<<<< origin/main
    from graph_scale_dynamics.operations import law_notes
    dex["changes"] = dict(dex["changes"], words=[*dex["changes"]["words"], *law_notes.words(law_notes.put(dex, every))])
=======
    from graph_scale_dynamics.operations import law_notes, limit_sweeps
    dex["changes"] = dict(dex["changes"], words=[*dex["changes"]["words"], *law_notes.words(law_notes.put(dex, every))])
    limit_sweeps.put(None, dex, every)
>>>>>>> release1138
    D.with_classes(D.with_trails(dex))
    dex["central"] = D.central_of(dex, None, every)
    path = D.write(dex, Path(out), label)
    table = (dex.get("classes") or {}).get("table") or {}
    found = matching(every)
    said = {"contract": CONTRACT, "rule": RULE, "utc": utc_now(), "path": str(path), "name": path.name,
            "parts": [str(part.get("name") or "") for part in every], "laws": len(dex["laws"]),
            "top": len(dex["top"]), "regions": len(dex["regions"]), "chains": len(dex["chains"]),
            "sources": len(dex["sources"]), "verify_to": dex.get("verify_to"),
            "classes": len(table.get("classes") or []),
            "not_classed": int((table.get("not_classed") or {}).get("laws") or 0), "radius": table.get("radius"),
            "held_back": kept_apart, "prior": prior.words(kept_apart), "matching": found, "held": len(held),
            "matching_words": matching_words(found), "seconds": round(time.monotonic() - began, 1)}
    return {"dex": dex, "path": path, "healed": healed, "said": said}


__all__ = ["CONTRACT", "RULE", "matching", "matching_words", "press"]
