from __future__ import annotations



def _gib(value) -> str:
    return f"{max(0, int(value or 0)) / (1 << 30):.1f} GiB"


def _utc(epoch) -> str:
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(float(epoch)))


def memory_room(conn, admission: dict | None, *, now: float | None = None) -> dict:
    import time
    from graph_scale_dynamics.scheduling import memory_hold
    clock = time.time() if now is None else float(now)
    row = memory_hold.read(conn) or {}
    scratch = memory_hold.scratch_room(conn, now=clock)
    admission = admission or {}
    hold = None
    if row.get("state") == "holding" and clock < float(row.get("until_epoch") or 0):
        ask = int(row.get("requested_bytes") or 0)
        hold = {**{k: row.get(k) for k in ("job_id", "campaign_id", "n", "requested_bytes", "since_utc")},
                "until_utc": _utc(row["until_epoch"]),
                "left_to_simulations_bytes": max(0, int(admission.get("headroom_bytes") or 0) - ask),
                "left_to_small_seeds_bytes": max(0, int(admission.get("small_pool_headroom_bytes") or 0) - ask),
                "analyses_held_back": False}
    unfit = row.get("unfit") or None
    if unfit and clock - float(unfit.get("at_epoch") or 0) > memory_hold.UNFIT_SHOWN_SECONDS:
        unfit = None
    parts = {"available_bytes": int(admission.get("available_bytes") or 0),
             "children_bytes": int(admission.get("held_bytes") or 0),
             "movable_bytes": int((scratch or {}).get("movable_bytes") or 0),
             "floor_bytes": int(admission.get("floor_bytes") or 0)}
    resting = row.get("state") == "rested" and clock < float(row.get("rest_until_epoch") or 0)
    return {"hold": hold, "unfit": unfit, "scratch": scratch,
            "reach": dict(parts, reach_bytes=memory_hold.reach_bytes(**parts)) if admission else None,
            "rested_until_utc": _utc(row["rest_until_epoch"]) if resting else None,
            "run_outs": int(row.get("run_outs") or 0)}


def room_reading(room: dict | None) -> str:
    room = room or {}
    said = []
    hold, unfit, scratch = room.get("hold"), room.get("unfit"), room.get("scratch")
    if hold:
        said.append(f"A {int(hold.get('n') or 0):,} seed (job {str(hold.get('job_id'))[:12]}, campaign "
                    f"{hold.get('campaign_id')}) is held for: it asks {_gib(hold.get('requested_bytes'))}, held since "
                    f"{hold.get('since_utc')} until {hold.get('until_utc')}; "
                    f"{_gib(hold.get('left_to_simulations_bytes'))} of the headroom is left to other simulations "
                    f"({_gib(hold.get('left_to_small_seeds_bytes'))} to seeds of at most 1% of the host), and no "
                    "analysis is held back.")
    elif room.get("rested_until_utc"):
        said.append(f"No seed is held until {room['rested_until_utc']}: the last hold ran out "
                    f"({int(room.get('run_outs') or 0)} in a row).")
    if unfit and not (hold and str(hold.get("job_id")) == str(unfit.get("job_id"))):
        said.append(f"A {int(unfit.get('n') or 0):,} seed asks {_gib(unfit.get('requested_bytes'))}; with the RAM "
                    f"scratch spilled and nothing running, this host gives at most {_gib(unfit.get('reach_bytes'))} "
                    f"({_gib(unfit.get('available_bytes'))} available + {_gib(unfit.get('children_bytes'))} held by "
                    f"running children + {_gib(unfit.get('movable_bytes'))} the relief may move - the "
                    f"{_gib(unfit.get('floor_bytes'))} floor), so no room is held for it: it waits, refused, as any "
                    "seed larger than the room does, and smaller seeds run meanwhile.")
    if scratch:
        said.append(f"The RAM scratch holds {_gib(scratch.get('used_bytes'))} of {_gib(scratch.get('total_bytes'))} "
                    f"({float(scratch.get('fraction') or 0.0):.0%}); the relief {scratch.get('doing')}.")
    return " ".join(said)


def memory_floor_verdict(admission: dict | None, *, waiting: int, deferred: int, idle: int,
                         reservation_percent: float = 0.0, slots: int = 0,
                         room: dict | None = None) -> tuple[str, str, str] | None:
    material = max(2, int(int(slots) * 0.25)) if int(slots) > 0 else 2
    if not admission or int(idle) < material or int(waiting) + int(deferred) <= 0:
        return None
    if int(deferred) <= 0 and float(reservation_percent or 0.0) < 97.0:
        return None
    held = (room or {}).get("hold")
    reading = room_reading(room)
    tail = f" {reading}" if reading else ""
    small = int(admission.get("small_pool_limit_bytes") or (1 << 30))
    if int(admission.get("headroom_bytes") or 0) >= small:
        left = (f"the headroom less the {_gib(held.get('requested_bytes'))} held for a {int(held.get('n') or 0):,} "
                "seed" if held else "the headroom, no room being held for a lane's seed")
        return ("SEEDS_LARGER_THAN_HEADROOM", "normal",
                f"The fleet is not at its floor: {_gib(admission.get('headroom_bytes'))} headroom beyond the "
                f"{_gib(admission.get('floor_bytes'))} the host keeps available ({_gib(admission.get('available_bytes'))} "
                f"available, {_gib(admission.get('unrealised_bytes'))} still to be taken by running children). "
                f"{int(deferred)} seed(s) were refused in the last few seconds: each asked more than the room left "
                f"to it, {left}. A worker refused takes a smaller seed "
                f"instead, so {int(idle)} slot(s) stay idle only while every seed that waits is larger than that."
                + tail)
    return ("MEMORY_FLOOR", "normal",
            f"The fleet is using memory down to the {_gib(admission.get('floor_bytes'))} the host keeps available: "
            f"{_gib(admission.get('available_bytes'))} available, {_gib(admission.get('unrealised_bytes'))} more "
            f"reserved by running children than they have taken yet, {_gib(admission.get('headroom_bytes'))} "
            f"headroom. {int(waiting) + int(deferred)} job(s) wait for memory with {int(idle)} slot(s) idle. "
            "This is the operating point the floor sets: work starts as children finish or the host frees "
            f"memory, and simulations are stopped if the host's own use takes available memory under "
            f"{_gib(admission.get('shed_below_bytes'))}." + tail)

