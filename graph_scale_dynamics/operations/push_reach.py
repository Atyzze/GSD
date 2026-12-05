from __future__ import annotations

CONTRACT = "gsd-push-reach-1"
GIB = 1024 ** 3
BOTH, SCOUTS_GIVEN, OVERRIDE = "both", "scouts", "none"
LEVELS = (BOTH, SCOUTS_GIVEN, OVERRIDE)
KEEPS = {BOTH: "both reserves kept", SCOUTS_GIVEN: "the scouts' reserve given to the push",
         OVERRIDE: "no reserve kept"}
WARNING = ("no memory is kept free for the system. A seed that grows past what was priced can take the host down, "
           "and nothing is stopped to save it. A new run is still not started while the host is nine tenths full")
SEEDS = 3
BEYOND = 3
STEP = 4


def level(value) -> str:
    found = BOTH if value in (None, "") else str(value)
    if found not in LEVELS:
        raise ValueError(f"a push keeps one of {', '.join(LEVELS)}: not {value!r}")
    return found


def rooms(host: dict) -> dict[str, int]:
    drained = (int(host.get("available_bytes") or 0) + int(host.get("children_bytes") or 0)
               + int(host.get("movable_bytes") or 0))
    reserve = int(host.get("reserve_bytes") or 0)
    return {BOTH: max(0, drained - 2 * reserve), SCOUTS_GIVEN: max(0, drained - reserve), OVERRIDE: max(0, drained)}


def host_now(repo, *, snapshot=None) -> dict:
    from graph_scale_dynamics.scheduling import memory, memory_hold
    mem = snapshot or memory.system_memory()
    parts = memory_hold.reach(repo.conn, snapshot=mem)
    return {"total_bytes": int(mem.total), "available_bytes": int(parts["available_bytes"]),
            "children_bytes": int(parts["children_bytes"]), "movable_bytes": int(parts["movable_bytes"]),
            "reserve_bytes": int(memory.host_available_floor_bytes(int(mem.total))),
            "quarter_bytes": int(int(mem.total) * memory.SINGLE_JOB_CEILING_FRACTION)}


def now(repo, kept=None, *, snapshot=None) -> dict:
    host = host_now(repo, snapshot=snapshot)
    found = rooms(host)
    return {"level": level(kept), "reach_bytes": found[level(kept)], "rooms": found, "host": host}


def level_of(state: dict | None, law: str) -> str:
    from graph_scale_dynamics.operations import push
    entry = next((e for e in push.entries(state) if str(e.get("law")) == str(law)), None)
    return level((entry or {}).get("room"))


def lead_level(state: dict | None) -> str:
    from graph_scale_dynamics.operations import push
    first = push.ahead(state, {}) if state else None
    return BOTH if first is None else level_of(state, first)


def level_now(repo) -> str:
    from graph_scale_dynamics.operations import modes
    found = modes.here(repo) or {}
    return level(found.get("room")) if found.get("mode") == modes.PUSH else BOTH


def seed_ceiling(room_bytes: int, quarter_bytes: int, ask_bytes: int) -> int:
    return max(int(quarter_bytes), min(int(room_bytes), int(ask_bytes)))


def peaks_of(sizes: list[dict]) -> dict[int, list[int]]:
    out: dict[int, list[int]] = {}
    for row in sizes or []:
        found = [int(p) for p in row.get("peaks") or [] if p] or ([int(row["peak_bytes"])] if row.get("peak_bytes") else [])
        if found:
            out[int(row["n"])] = found
    return out


def _lists(peaks: dict) -> dict[int, list[int]]:
    return {int(n): [int(p) for p in ([found] if isinstance(found, (int, float)) else found or []) if p]
            for n, found in (peaks or {}).items() if found}


def needs(peaks: dict, n: int) -> dict | None:
    from graph_scale_dynamics.operations import push
    found = push.seed_memory(_lists(peaks), int(n))
    if found is None:
        return None
    if not found["priced"]:
        return {"needs_bytes": int(found["asks"]), "run": True, "from": f"its own run at N={int(n):,}"}
    first, top = found["from"]
    return {"needs_bytes": int(found["asks"]), "run": False, "growth": found["growth"][1],
            "from": f"N={top:,}" if first == top else f"N={first:,} to N={top:,}"}


def fits_at(needs_bytes: int | None, found: dict[str, int]) -> str | None:
    if needs_bytes is None:
        return None
    return next((kept for kept in LEVELS if int(needs_bytes) <= int(found[kept])), None)


def largest(peaks: dict, room_bytes: int) -> int | None:
    from graph_scale_dynamics.operations import depth_reach
    peaks = _lists(peaks)
    top = max(peaks, default=None)
    if top is None or int(room_bytes) <= 0:
        return None
    priced = needs(peaks, int(top) * STEP)
    if priced is None:
        return None
    growth, highest = float(priced["growth"]), max(peaks[top])
    grown = float(room_bytes) / (float(highest) * depth_reach.SAFETY)
    if grown < 1.0:
        return int(top) if int(highest) <= int(room_bytes) else None
    return int(float(top) * grown ** (1.0 / growth))


def how_far(sizes: list[dict], host: dict, ladder) -> dict:
    peaks = peaks_of(sizes)
    found = rooms(host)
    wanted = sorted({int(n) for n in ladder})
    rows, n, beyond = [], None, 0
    for n in wanted:
        rows.append(_row(peaks, n, found))
    while rows and rows[-1]["fits"] is not None and rows[-1]["needs_bytes"] is not None and beyond < BEYOND:
        n = int(n) * STEP
        beyond += 1
        rows.append(dict(_row(peaks, n, found), beyond=True))
    broken = next((row for row in rows if not row["run"] and row["needs_bytes"] is not None and row["fits"] != BOTH),
                  None)
    top = max(peaks, default=None)
    return {"contract": CONTRACT, "host": dict(host), "rooms": found, "sizes": rows,
            "largest": {kept: largest(peaks, found[kept]) for kept in LEVELS},
            "breaks": None if broken is None else {"n": broken["n"], "needs_bytes": broken["needs_bytes"],
                                                   "fits": broken["fits"], "from": broken["from"]},
            "priced_from": None if top is None else (needs(peaks, int(top) * STEP) or {}).get("from"),
            "warning": WARNING, "keeps": dict(KEEPS)}


def _row(peaks: dict[int, int], n: int, found: dict[str, int]) -> dict:
    priced = needs(peaks, n)
    asked = None if priced is None else int(priced["needs_bytes"])
    return {"n": int(n), "run": bool(priced and priced["run"]), "needs_bytes": asked,
            "from": None if priced is None else priced["from"], "fits": fits_at(asked, found),
            "at_once": {kept: (0 if not asked or asked > found[kept] else min(SEEDS, int(found[kept] // asked)))
                        for kept in LEVELS}}


def judge(reach: dict, n: int, kept: str) -> dict | None:
    kept = level(kept)
    row = next((r for r in reach["sizes"] if int(r["n"]) == int(n)), None)
    if row is None or row["run"] or row["needs_bytes"] is None:
        return None
    room = int(reach["rooms"][kept])
    if int(row["needs_bytes"]) <= room:
        return None
    return {"n": int(n), "needs_bytes": int(row["needs_bytes"]), "from": row["from"], "level": kept,
            "room_bytes": room, "fits": row["fits"],
            "fits_room_bytes": None if row["fits"] is None else int(reach["rooms"][row["fits"]]),
            "largest_n": reach["largest"].get(kept), "host_bytes": int(reach["rooms"][OVERRIDE])}


def _gib(value) -> str:
    return f"{float(value) / GIB:,.1f} GiB"


def words(refused: dict) -> str:
    said = (f"N={refused['n']:,} is not started: one seed would need about {_gib(refused['needs_bytes'])}, priced "
            f"from its runs at {refused['from']}, and with {KEEPS[refused['level']]} a push may use {_gib(refused['room_bytes'])}")
    if refused["fits"] is None:
        said += (f". It does not fit this host as it stands: with no reserve kept a push may use "
                 f"{_gib(refused['host_bytes'])}")
    elif refused["fits"] == OVERRIDE:
        said += f". It fits only with no reserve kept ({_gib(refused['fits_room_bytes'])}): {WARNING}"
    else:
        said += f". It fits with {KEEPS[refused['fits']]} ({_gib(refused['fits_room_bytes'])})"
    if refused.get("largest_n"):
        said += f". The largest size that fits as asked is about N={int(refused['largest_n']):,}"
    return said


def reading(repo, law: str, sizes: list[dict], ladder, state: dict | None = None, *, snapshot=None) -> dict:
    found = how_far(sizes, host_now(repo, snapshot=snapshot), ladder)
    found["level"] = level_of(state, law) if state else BOTH
    return found


__all__ = ["BEYOND", "BOTH", "CONTRACT", "KEEPS", "LEVELS", "OVERRIDE", "SCOUTS_GIVEN", "SEEDS", "WARNING", "fits_at",
           "host_now", "how_far", "judge", "largest", "lead_level", "level", "level_now", "level_of", "needs", "now",
           "peaks_of", "reading", "rooms", "seed_ceiling", "words"]
