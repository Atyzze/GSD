from __future__ import annotations

from graph_scale_dynamics.operations import cap_trials

CONTRACT = "gsd-retired-1"
KEY, BACK, STATE = "retired", "brought_back", "retired_laws"
AT_N, SEEDS, WHOLE, AS_LONG = 4096, 3, 0.5, 2.0
PIECES = "in pieces"
NOTHING = ("empty", "full", PIECES)
LEFT_BELOW = "NOT_RECORDED"
ARCHIVE, SPACE = "archive", ("d_s", "d_V", "d_B")
ARCHIVE_SAID = ("A law read at N=4,096 or above on three seeds that no space probe (d_s, d_V or d_B) read there, from any start, is not in "
                "the dex: it is in its archive, a record only, and no study runs it unless you press. A law not read at 4,096 yet stays in "
                "the dex and runs")
UNREAD = ("not in the dex: no space probe (d_s, d_V or d_B) read it at N={n:,} or above, from any start; kept in the dex's "
          "archive as a record only")
WHY = "nothing left to read: at N={n:,} every start that came so far ended {said}"
SAID = ("On three seeds at N=4,096, every start of these laws that came so far ended at rest with nothing left to read: an empty "
        "graph, a graph filled up to the degree cap, or pieces smaller than half the graph. No study has read more from them, "
        "there or at a larger size. Their records stay in the dex and are compared as before; no study runs them unless you press")
ALL = "all"
ASKED = "asked to run again: it was kept as a record only"
NOT_ONE = "{law} is not kept as a record only: it is run as every law of the dex is"


def ended(word: str | None, cells: dict | None) -> str | None:
    from graph_scale_dynamics.observability import conditions as C
    if word in (C.IS_EMPTY, C.IS_FULL):
        return word
    if word != C.IS_DARK:
        return None
    giant = (cells or {}).get("giant_fraction")
    return PIECES if isinstance(giant, (list, tuple)) and giant and giant[0] is not None and float(giant[0]) < WHOLE else None


def listed(words: list[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} or {words[-1]}"


def _ends(reading: dict) -> dict[str, str | None]:
    return {start: ended(word, reading["numbers"].get(start)) for start, word in reading["words"].items()}


def _shows(reading: dict) -> bool:
    from graph_scale_dynamics.research import landscape
    return any(end is None and reading["words"][start] != landscape.NOT_AT_REST for start, end in _ends(reading).items())


def _settled(row: dict, reading: dict) -> bool:
    from graph_scale_dynamics.research import behaviours
    left = {start for start, block in (row.get("refused_starts") or {}).items() if (block or {}).get("refused") == LEFT_BELOW}
    ends = _ends(reading)
    return bool(ends) and all(start in left or ends.get(start) is not None for start in behaviours.order())


def whole_at(rows: list[dict]) -> list[dict]:
    return [row for row in rows if int(row.get("n") or 0) == AT_N and int(row.get("seeds") or 0) >= SEEDS]


def of_law(rows: list[dict], spec: dict | None, ran: dict, filled: set) -> dict | None:
    from graph_scale_dynamics.research import landscape
    here = whole_at(rows)
    if not here:
        return None
    enough = [row for row in rows if int(row.get("seeds") or 0) >= SEEDS]
    found = landscape.readings_of(enough, spec, rows, ran, filled, only=lambda n: n == AT_N)
    longest = max((one["length"] or 0.0 for one in found), default=0.0)
    found = [one for one in found if (one["length"] or 0.0) * AS_LONG >= longest]
    places = {landscape._identity(row)[1:]: row for row in here}
    done = [one for one in found if _settled(places[one["place"]], one)]
    if not done or any(_shows(one) for one in found):
        return None
    if any(_shows(one) for one in landscape.readings_of(enough, spec, rows, ran, filled, only=lambda n: n > AT_N)):
        return None
    ends = _ends(max(done, key=lambda one: (one["length"] or 0.0, one["ran"], one["place"])))
    return {"contract": CONTRACT, "n": AT_N, "starts": dict(sorted(ends.items())), "readings": len(here),
            "why": WHY.format(n=AT_N, said=listed([word for word in NOTHING if word in ends.values()]))}


def _laws(many: int) -> str:
    return f"{many:,} law{'' if many == 1 else 's'}"


def beside(found: dict[str, dict]) -> str:
    left = sum(1 for why in found.values() if (why or {}).get("kind") != ARCHIVE)
    parts = [f"{_laws(len(found) - left)} no space probe read at N={AT_N:,} or above" if len(found) > left else "",
             f"{_laws(left)} with nothing left to read there" if left else ""]
    return (f"; {' and '.join(part for part in parts if part)} {'is' if len(found) == 1 else 'are'} in the dex's archive, kept as a record only "
            "and not run") if found else ""


def words(found: dict[str, dict], parts: list[dict]) -> list[str]:
    if not found:
        return []
    before = {str(law) for part in parts for law, entry in (part.get("laws") or {}).items() if (entry or {}).get(KEY)}
    unread_here = {law for law, why in found.items() if archived({KEY: why or {}})}
    left = {law for law, why in found.items() if (why or {}).get("kind") != ARCHIVE and not runs(why)}
    read = sorted(law for law, why in found.items() if runs(why))
    out = []
    if read:
        out.append(f"{_laws(len(read))} with nothing left to read at N={AT_N:,} that a space probe read above it: in the dex, and run as "
                   "its other laws are")
    if left:
        new = len(left - before)
        out.append(f"{_laws(len(left))} kept as a record only, nothing left to read at N={AT_N:,}"
                   + (f" ({new:,} of them since the dex read in)" if before and new else "")
                   + ": a study that reads this dex does not run them")
    if unread_here:
        new = len(unread_here - before)
        out.append(f"{_laws(len(unread_here))} in the dex's archive, not in the dex: no space probe read them at N={AT_N:,} or above, "
                   f"{len(unread_here & left):,} of them with nothing left to read too"
                   + (f" ({new:,} of them since the dex read in)" if before and new else "")
                   + ": kept as a record only and not run")
    return out


def waits(entry: dict | None, rows: list[dict]) -> bool:
    again = (entry or {}).get(BACK)
    return isinstance(again, dict) and len(whole_at(rows)) <= int(again.get("readings") or 0)


def of_rows(laws: dict[str, dict], rungs: list[dict], chains: list[dict]) -> dict[str, dict]:
    from graph_scale_dynamics.research import landscape
    by_law: dict[str, list[dict]] = {}
    for row in rungs:
        by_law.setdefault(str(row.get("law")), []).append(row)
    wanted = sorted(law for law, entry in laws.items() if whole_at(by_law.get(law) or []) and not waits(entry, by_law[law]))
    of = set(wanted)
    runs = [row for row in chains if int(row.get("n") or 0) >= AT_N and str(row.get("law")) in of]
    ran, filled = landscape.lengths_of(runs), landscape.filled_of(runs)
    found = ((law, of_law(by_law[law], (laws[law] or {}).get("spec"), ran, filled)) for law in wanted)
    return {law: why for law, why in found if why is not None}


def space_read(rows: list[dict], at: int = AT_N) -> bool:
    for row in rows:
        if int(row.get("n") or 0) < at:
            continue
        for cells in (row.get("per_start") or {}).values():
            if any(isinstance(found := (cells or {}).get(probe), (list, tuple)) and found and found[0] is not None
                   for probe in SPACE):
                return True
    return False


def judged(rows: list[dict], at: int = AT_N) -> bool:
    return any(int(row.get("n") or 0) >= at and int(row.get("seeds") or 0) >= SEEDS for row in rows)


def unread(laws: dict[str, dict], rungs: list[dict]) -> dict[str, dict]:
    by_law: dict[str, list[dict]] = {}
    for row in rungs:
        by_law.setdefault(str(row.get("law")), []).append(row)
    out = {}
    for law, entry in sorted(laws.items()):
        rows = by_law.get(law) or []
        if space_read(rows) or waits(entry, rows) or not judged(rows):
            continue
        out[law] = {"contract": CONTRACT, "n": AT_N, "kind": ARCHIVE, "readings": len(whole_at(rows)), "why": UNREAD.format(n=AT_N)}
    return out


def kept_apart(laws: dict[str, dict], rungs: list[dict], chains: list[dict]) -> dict[str, dict]:
    by_law: dict[str, list[dict]] = {}
    for row in rungs:
        by_law.setdefault(str(row.get("law")), []).append(row)
    left = {law: dict(why, read=space_read(by_law.get(law) or [])) for law, why in of_rows(laws, rungs, chains).items()}
    out, capped = {}, cap_trials.at_the_cap(chains, AT_N)
    for law, why in {**unread(laws, rungs), **left}.items():
        stays = cap_trials.keeps(law, capped.get(law), AT_N) if why.get("kind") != ARCHIVE and archived({KEY: why}) else None
        if stays is None:
            out[law] = as_it_was(laws[law], why)
    return out


def as_it_was(entry: dict, why: dict) -> dict:
    was = entry.get(KEY)
    same = isinstance(was, dict) and why.get("kind") == ARCHIVE and was.get("starts") and was.get("contract") == CONTRACT and was.get("readings") == why["readings"]
    return dict(was) if same else why


def runs(why: dict | None) -> bool:
    return isinstance(why, dict) and why.get("read") is True


def archived(entry: dict | None) -> bool:
    mark = (entry or {}).get(KEY)
    return isinstance(mark, dict) and (mark.get("kind") == ARCHIVE or mark.get("read") is False)


def of_part(part: dict) -> dict[str, dict]:
    return {} if part.get("hand_fed") else kept_apart(part.get("laws") or {}, part.get("rungs") or [], part.get("chains") or [])


def held(state: dict | None) -> dict:
    found = (state or {}).get(STATE)
    return found if isinstance(found, dict) else {}


def here(state: dict | None) -> dict[str, dict]:
    return dict(held(state).get("laws") or {})


def back(state: dict | None) -> dict[str, dict]:
    return dict(held(state).get(BACK) or {})


def mark(dex: dict, state: dict | None) -> dict[str, dict]:
    laws = {str(entry["law"]): entry for entry in dex.get("laws") or []}
    for law, again in back(state).items():
        if law in laws:
            laws[law][BACK] = dict(again)
    found = kept_apart(laws, dex.get("rungs") or [], dex.get("chains") or [])
    for law, entry in laws.items():
        entry.pop(KEY, None)
        if law in found:
            entry.pop(BACK, None)
            entry[KEY] = found[law]
    return found


def note(state: dict, laws: dict[str, dict], bundle: str) -> None:
    if laws:
        kept = state.setdefault(STATE, {"contract": CONTRACT, "laws": {}})
        kept.setdefault("laws", {}).update({law: dict(why, bundle=bundle) for law, why in laws.items()})


def marks(own: dict | None, imports: list[dict]) -> dict[str, dict]:
    out, read = {}, set()
    for part in ([own] if own is not None else []) + list(imports):
        for law, entry in part["laws"].items():
            if law not in read and entry.get(KEY):
                out[law] = entry[KEY]
            read.add(law)
    return out


def hold(repo, campaign_id: str, spec: dict) -> str:
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import campaign_laws
    return campaign_laws.put(repo, campaign_id, spec, CandidateState.STOPPED.value)


def shown(state: dict | None, marked: dict[str, dict]) -> dict[str, dict]:
    again, out = back(state), {}
    for law, why in sorted({**here(state), **marked}.items()):
        asked = again.get(law)
        waiting = asked is not None and int(why.get("readings") or 0) <= int(asked.get("readings") or 0)
        out[law] = dict(why, again=asked["at"] if waiting else None)
    return out


def bring_back(repo, state: dict, laws: list[str], marked: dict[str, dict]) -> dict:
    from graph_scale_dynamics.domain.model import CandidateState, utc_now
    from graph_scale_dynamics.operations import dex_check, focus, push_ladder, register, study_seed
    known = shown(state, marked)
    for law in laws:
        if law not in known:
            raise ValueError(NOT_ONE.format(law=law[:12]))
    kept = state.setdefault(STATE, {"contract": CONTRACT, "laws": {}})
    campaign, at, runs = study_seed.campaign_of(state), utc_now(), []
    for law in laws:
        kept.setdefault(BACK, {})[law] = {"at": at, "readings": int(known[law].get("readings") or 0)}
        spec = focus._spec_of(repo, campaign, law) if law in kept.setdefault("laws", {}) and campaign is not None else None
        kept["laws"].pop(law, None)
        if not spec:
            continue
        ((state.get(dex_check.STATE) or {}).get("laws") or {}).pop(law, None)
        noted = register.held(state)
        noted["held_laws"] = [one for one in noted.get("held_laws") or [] if one != law]
        focus._insert(repo, campaign, spec)
        push_ladder._store(repo, campaign).set_law_state(str(campaign), law, CandidateState.PROPOSED.value, rule=ASKED, next_n=None,
                                                         done_ok=True, stopped_ok=True)
        runs.append(law)
    state.setdefault("events", []).append({"at": at, "brought_back": len(laws), "runs_here": len(runs)})
    return {"laws": len(laws), "runs_here": len(runs)}


def pressed(repo, laws, folder=None) -> dict:
    from graph_scale_dynamics.db.control_documents import mutation_lock
    from graph_scale_dynamics.operations import dex_law, focus
    marked = dex_law.marked(repo, folder)
    with mutation_lock(repo, focus.FLAG):
        state = focus.load(repo)
        if state is None:
            raise ValueError("this folder has no study in focus: there is none to run a law in")
        known = shown(state, marked)
        asked = [law for law, why in known.items() if not why["again"]] if laws == ALL else [str(law) for law in laws or []]
        if not asked:
            raise ValueError("name the laws to run again")
        found = bring_back(repo, state, asked, marked)
        focus.save(repo, state)
    return found


__all__ = ["ALL", "ARCHIVE", "ARCHIVE_SAID", "AT_N", "BACK", "CONTRACT", "KEY", "SAID", "SPACE", "STATE", "UNREAD", "archived", "back", "beside",
           "bring_back", "ended", "held", "here", "hold", "kept_apart", "mark", "marks", "note", "of_law", "of_part", "of_rows",
           "pressed", "shown", "space_read", "unread", "whole_at", "words"]
