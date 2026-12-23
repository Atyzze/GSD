from __future__ import annotations

import json

from graph_scale_dynamics.classes.reader import NOT_READ
from graph_scale_dynamics.research import ends_told as ET

CONTRACT = "gsd-ends-shadow-1"
ROW = "ends_told"
LISTED = 20
SAID = ("each law classed since the last dex was written here was told by the laws that were classed before it, and is set beside what its starts then ended as; "
        "the test beside it tells every classed law from those of other terms than its own")
_HELD: dict[str, tuple[str, dict]] = {}


def rows_of(dex: dict) -> list[dict]:
    entries = {str(entry["law"]): entry for entry in (dex["laws"].values() if isinstance(dex["laws"], dict) else dex["laws"])}
    words = {int(row["number"]): {start: word for start, word in row["words"].items() if word not in NOT_READ} for row in ((dex.get("classes") or {}).get("table") or {}).get("classes") or []}
    numbers = (dex.get("classes") or {}).get("numbers") or {}
    return [ET.row(law, entries[law]["spec"], words[int(number)]) for law, number in sorted(numbers.items())
            if law in entries and (entries[law].get("spec") or {}).get("terms") and int(number) in words]


def compared(before: dict, rows: list[dict]) -> dict:
    count, wrong = before.get("since") or ET.tally(), list(before.get("wrong") or [])
    known = {one["law"] for one in before.get("rows") or []}
    fresh = [one for one in rows if one["law"] not in known]
    if known and fresh:
        held = ET.index(before["rows"])
        for one in fresh:
            said = ET.told(one, held)
            missed = ET.judge(count, said, one["words"])
            wrong += [{"law": one["law"], "start": name, "told": said[name]["word"], "share": said[name]["share"], "came": one["words"][name]} for name in missed]
    return {"since": count, "wrong": wrong[-LISTED:]}


def made(dex: dict, before: dict | None = None) -> dict:
    rows = rows_of(dex)
    held = before if (before or {}).get("contract") == CONTRACT and before.get("told_by") == ET.CONTRACT else {}
    return {"contract": CONTRACT, "told_by": ET.CONTRACT, "rows": rows, "tested": ET.tested(rows, ET.index(rows)) if rows else None, **compared(held or {}, rows)}


def _row(repo) -> dict | None:
    return repo.conn.execute("SELECT body_json, digest, written_utc FROM study_state WHERE key=?", (ROW,)).fetchone()


def kept(repo, dex: dict) -> dict:
    row = _row(repo)
    out = made(dex, json.loads(row["body_json"]) if row else None)
    repo.put_study_state(ROW, json.dumps(out, sort_keys=True, separators=(",", ":")))
    return out


def held(repo) -> tuple[dict, dict] | None:
    row = _row(repo)
    if row is None:
        return None
    mine = _HELD.get(ROW)
    if mine is None or mine[0] != row["digest"]:
        body = json.loads(row["body_json"])
        mine = (row["digest"], {"body": body, "index": ET.index(body["rows"]) if body["rows"] else None})
        _HELD[ROW] = mine
    return mine[1]["body"], mine[1]["index"]


def of_law(repo, law: str, spec: dict | None) -> dict | None:
    found = held(repo) if (spec or {}).get("terms") else None
    if found is None or found[1] is None:
        return None
    return {"contract": CONTRACT, "said": ET.SAID, "nearest": ET.NEAREST, "starts": ET.told(ET.row(law, spec, {}), found[1])}


def standing(body: dict) -> dict:
    return {"contract": CONTRACT, "said": f"{ET.SAID}. {SAID}", "nearest": ET.NEAREST, "sure": ET.SURE, **{key: body.get(key) for key in ("tested", "since", "wrong")}}


__all__ = ["CONTRACT", "ROW", "SAID", "compared", "held", "kept", "made", "of_law", "rows_of", "standing"]
