from __future__ import annotations

import json
import time

from graph_scale_dynamics.db.control_documents import ControlDocument
from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-behaviour-list-1"
FLAG = "behaviour_list"
EVERY_SECONDS = 120.0
SHOWN = 60
NOT_BEGUN, UNDER_WAY, DONE = "not begun", "under way", "done"
WHAT = ("the laws of the design's list and of the dex read in, read here at N={n:,}; a law ended below this size, its seeds "
        "not certified or past their budget, is counted as ended and not as read")
LIST, DEX = "the list", "the dex"
TO_N = 65536
STEP = "the listed laws"
STEP_WHAT = ("the {laws:,} laws the design lists, each run from its eight starts to N={n:,}: they take every worker the dex "
             "leaves free, and all of them once it is done")
_LAST: dict[str, float] = {}


def campaigns(repo) -> dict[str, dict]:
    from graph_scale_dynamics.operations import study_design as SD
    out = {}
    lister = getattr(repo, "all_campaigns", None)
    for campaign in lister() if callable(lister) else []:
        design = (campaign.get("spec") or {}).get("study_design") or {}
        if design.get("kind") == SD.LISTED:
            out[str(campaign["campaign_id"])] = design
    return out


def reads_to_the_largest(repo, campaign_id: str) -> bool:
    return TO_N in (((repo.campaign(campaign_id) or {}).get("spec") or {}).get("ladder") or ())


def laws_of(design: dict, tree=None) -> list[dict]:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import study_design as SD
    root = PROJECT_ROOT if tree is None else tree
    return SD.listed_laws(SD.design_for(root, str(design["study"])), root)


def new_in_the_dex(design: dict, tree=None) -> set[str] | None:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import study_design as SD
    root = PROJECT_ROOT if tree is None else tree
    source = SD.design_for(root, str(design["study"]))[SD.LISTED]["source"]
    dex = SD.given_laws(source, root).get("dex")
    return None if dex is None else {str(law) for law in dex["not_read_at_65536"]}


def dex_laws(repo) -> tuple[str | None, dict[str, dict]]:
    from graph_scale_dynamics.operations import focus, study_seed
    state = focus.load(repo)
    home = study_seed.campaign_of(state)
    if home is None:
        return None, {}
    gone = study_seed.let_go(state)
    out = {}
    for row in repo.candidates(str(home)):
        if str(row["candidate_id"]) not in gone and row.get("spec"):
            out[str(row["candidate_id"])] = row["spec"]
    return str(home), out


def ended_of(repo, campaign_id: str) -> dict[str, str]:
    from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES
    return {str(row["candidate_id"]): str(row.get("state_reason") or row.get("state"))
            for row in repo.candidates(str(campaign_id)) if str(row.get("state")) in TERMINAL_CANDIDATE_STATES}


def steps(read_to: dict[int, int], deepest: dict[str, int], ended: dict[str, str], laws: int) -> list[dict]:
    out = []
    for n, read in read_to.items():
        short = sum(1 for law in ended if deepest.get(law, 0) < int(n))
        done = min(laws, int(read) + short)
        out.append({"step": f"N={int(n):,}", "key": str(n), "kind": "list", "n": int(n), "done": done, "read": int(read),
                    "ended": short, "of": laws, "share": done / laws if laws else 0.0, "unit": "laws",
                    "state": DONE if laws and done >= laws else UNDER_WAY if read or short else NOT_BEGUN,
                    "what": WHAT.format(n=int(n))})
    return out


def exceptions_of(repo, rule: dict, home: dict[str, str]) -> list[dict]:
    from graph_scale_dynamics.operations import focus
    known: dict = {}
    return [dict(one, campaign=home.get(one["law"]), label=focus.label(repo, home[one["law"]], one["law"], known)
                 if home.get(one["law"]) else one["law"][:12]) for one in rule["exceptions"][:SHOWN]]


def compute(repo, *, tree=None) -> dict | None:
    from graph_scale_dynamics.reporting import study_tables as T
    from graph_scale_dynamics.research import behaviours as B
    specs: dict[str, dict] = {}
    home: dict[str, str] = {}
    ended: dict[str, str] = {}
    found = {campaign_id: design for campaign_id, design in campaigns(repo).items() if reads_to_the_largest(repo, campaign_id)}
    read = list(found)
    for campaign_id, design in found.items():
        for law in laws_of(design, tree):
            specs[law["candidate_id"]], home[law["candidate_id"]] = law["spec"], campaign_id
        ended.update(ended_of(repo, campaign_id))
    if not specs:
        return None
    of = {LIST: sorted(specs), DEX: []}
    judged_on = set(specs)
    dex_home, taken_in = dex_laws(repo)
    if dex_home is not None:
        read.append(dex_home)
        of[DEX] = sorted(law for law in taken_in if law not in specs)
        new = new_in_the_dex(next(iter(found.values())), tree)
        judged_on |= set(of[DEX]) if new is None else set(of[DEX]) & new
        ended.update({law: why for law, why in ended_of(repo, dex_home).items() if law in taken_in})
        for law in of[DEX]:
            specs[law], home[law] = taken_in[law], dex_home
    by_law = B.deepest_rows(T.rung_rows(repo, read), keep=lambda row: home.get(str(row.get("candidate_id"))) == str(row.get("campaign_id")))
    held = B.read(by_law, specs)
    out = B.reading(by_law, held, laws=sorted(specs), judged_on=sorted(judged_on))
    deepest = {law: max(sizes, default=0) for law, sizes in held.items()}
    low, high = B.MAIN[1]
    pair = {one["rule"]: one for one in out.pop("rules") if one["from"] == [low, high]}
    for one in pair.values():
        one["exceptions"] = exceptions_of(repo, one, home)
    parts = [{"part": part, "laws": len(laws), "read_to": B.read_to(held, laws),
              "ended": sum(1 for law in laws if law in ended and deepest.get(law, 0) < B.TO_N)} for part, laws in of.items() if laws]
    return dict(out, contract=CONTRACT, at=utc_now(), parts=parts, judged_on=len(judged_on),
                steps=steps(out["read_to"], deepest, ended, len(specs)),
                main=dict(pair[B.SHARP], said=B.SAID[B.SHARP].format(to=B.TO_N)), plain=pair[B.PLAIN])


def tick(repo, *, now: float | None = None, force: bool = False, tree=None) -> dict | None:
    if not campaigns(repo):
        return None
    key = str(getattr(repo, "db_target", "") or id(repo))
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(key, -1e18) < EVERY_SECONDS:
        return None
    _LAST[key] = clock
    found = compute(repo, tree=tree)
    if found is not None:
        repo.set_flag(FLAG, json.dumps(found, sort_keys=True, separators=(",", ":")))
    return found


def said(repo) -> dict | None:
    return ControlDocument(repo, FLAG, default={}).read() or None


def listed_step(found: dict | None, share: float | None = None) -> dict | None:
    part = next((one for one in (found or {}).get("parts") or [] if one["part"] == LIST), None)
    if part is None:
        return None
    laws = int(part["laws"])
    done = min(laws, int((part["read_to"] or {}).get(str(TO_N)) or 0) + int(part["ended"]))
    begun = any((part["read_to"] or {}).values()) or done
    state = DONE if laws and done >= laws else UNDER_WAY if begun else NOT_BEGUN
    return {"step": STEP, "key": "listed", "kind": "list", "done": done, "of": laws, "unit": "laws", "state": state,
            "share": 1.0 if state == DONE else min(0.999, float(done / laws if laws and share is None else share or 0.0)),
            "read_to": dict(part["read_to"] or {}), "ended": int(part["ended"]), "what": STEP_WHAT.format(laws=laws, n=TO_N)}


def strip(found: dict | None, timeline: list[dict] | None = None, share: float | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_strip
    listed = listed_step(found, share)
    rows = (dex_strip.checked(timeline) if timeline else []) + ([listed] if listed else [])
    return {"contract": dex_strip.CONTRACT, "steps": rows, "current": next((s["step"] for s in rows if s["state"] != DONE), None),
            "now": [s["step"] for s in rows if s["state"] == UNDER_WAY]}


__all__ = ["CONTRACT", "DEX", "EVERY_SECONDS", "FLAG", "LIST", "campaigns", "compute", "dex_laws", "ended_of", "laws_of",
           "STEP", "TO_N", "listed_step", "new_in_the_dex", "said", "steps", "strip",
           "tick"]
