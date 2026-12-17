from __future__ import annotations

CONTRACT = "gsd-dex-export-1"
WHY = ("read in from another folder and not verified here: a suggestion until a run here agrees with it within the "
       "probes' tolerances, so it is held in this folder and not written out")


def _laws_of(rows) -> set[str]:
    return {str(row.get("law")) for row in rows or [] if row.get("law") is not None}


def verified_laws(full: dict, state: dict | None, checks: dict[str, dict]) -> set[str]:
    from graph_scale_dynamics.operations import dex, register, retired
    held = dex.registered(full)
    out = {str(law) for zone in held.get("zones") or [] if (zone.get("verified") or {}).get("here")
           for law in zone.get("laws") or {}}
    out |= {str(law) for law, found in (register.held(state).get("verified") or {}).items() if found.get("here")}
    out |= {str(law) for law, found in (((state or {}).get("dex_check") or {}).get("laws") or {}).items()
            if isinstance(found, dict) and found.get("verdict") == "confirmed"}
    out |= {str(law) for law, check in (checks or {}).items() if register.counter_agreement(check)}
    out |= set(retired.here(state))
    return out


def differing(state: dict | None, checks: dict[str, dict]) -> list[str]:
    from graph_scale_dynamics.operations import register
    noted = register.held(state).get("verified") or {}
    out = {str(law) for law, found in noted.items() if found.get("how") == register.OTHERWISE}
    out |= {str(law) for law, check in (checks or {}).items()
            if int(check.get("differ") or 0) and not (noted.get(str(law)) or {}).get("here")}
    return sorted(out)


def _runs(chains: list[dict]) -> set[str]:
    out = set()
    for row in chains:
        if row.get("run"):
            out.add(str(row["run"]))
        out |= {str(once["run"]) for once in row.get("again") or [] if once.get("run")}
    return out


def _holders(region: dict) -> set[str]:
    return {str(law) for law in region.get("holders") or region.get("laws") or []}


def kept_part(part: dict, keep: set[str]) -> dict:
    laws = {law: entry for law, entry in (part.get("laws") or {}).items() if str(law) in keep}
    chains = [row for row in part.get("chains") or [] if str(row.get("law")) in keep]
    runs = _runs(chains)
    zones = [dict(zone, laws={law: entry for law, entry in (zone.get("laws") or {}).items() if str(law) in keep})
             for zone in part.get("zones") or [] if {str(law) for law in zone.get("laws") or {}} & keep]
    return dict(part, laws=laws, chains=chains, zones=zones,
                rungs=[row for row in part.get("rungs") or [] if str(row.get("law")) in keep],
                regions=[region for region in part.get("regions") or [] if _holders(region) & keep],
                lucky=[hit for hit in part.get("lucky") or [] if str(hit.get("law")) in keep],
                executions={key: run for key, run in (part.get("executions") or {}).items() if key in runs})


def kept_own(own: dict, keep: set[str]) -> dict:
    name = own.get("name")
    read_here = _laws_of(own.get("chains")) | _laws_of(own.get("rungs"))
    laws = {}
    for law, entry in (own.get("laws") or {}).items():
        if str(law) in keep:
            laws[law] = entry
            continue
        seen = [s for s in entry.get("seen") or [] if s.get("source") == name]
        if seen or str(law) in read_here or entry.get("fingerprint"):
            laws[law] = dict(entry, seen=seen)
    regions = []
    for region in own.get("regions") or []:
        holders = [law for law in region.get("holders") or [] if str(law) in laws]
        if holders:
            regions.append(dict(region, holders=holders))
    return dict(own, laws=laws, regions=regions,
                lucky=[hit for hit in own.get("lucky") or [] if str(hit.get("law")) in laws])


def held_laws(parts: list[dict], kept: list[dict], why_of: dict[str, str] | None = None) -> list[dict]:
    from graph_scale_dynamics.operations import register
    written = {str(law) for part in kept for law in part.get("laws") or {}}
    held: dict[str, dict] = {}
    for part in parts:
        for law, entry in (part.get("laws") or {}).items():
            law = str(law)
            if law in written or law in held:
                continue
            held[law] = {"law": law, "code": register.first_named((entry or {}).get("codes"), law[:10]),
                         "spec": (entry or {}).get("spec"), "from": str(part.get("name") or ""),
                         "why": (why_of or {}).get(law) or WHY}
        for one in part.get("held") or []:
            law = str((one or {}).get("law") or "")
            if law and law not in written and law not in held:
                held[law] = dict(one)
    return [held[law] for law in sorted(held)]


def held_back(parts: list[dict], kept: list[dict], differ: list[str], why_of: dict[str, str] | None = None) -> dict:
    def count(key: str, many) -> int:
        return sum(len(many(part.get(key))) for part in parts) - sum(len(many(part.get(key))) for part in kept)

    held = held_laws(parts, kept, why_of)
    laws = [one["law"] for one in held]
    return {"contract": CONTRACT, "why": WHY, "laws": len(laws), "law_ids": [law[:12] for law in laws[:40]],
            "held": held, "chains": count("chains", lambda v: v or []), "rungs": count("rungs", lambda v: v or []),
            "zones": count("zones", lambda v: v or []), "differ": [law[:12] for law in differ[:40]],
            "differ_count": len(differ)}


def words(found: dict | None) -> list[str]:
    if not found:
        return []
    out = []
    if found.get("laws"):
        out.append(f"{found['laws']} law{'' if found['laws'] == 1 else 's'} read in and not verified here held back: "
                   f"suggestions, not written out ({found.get('chains') or 0} chains, {found.get('rungs') or 0} "
                   f"readings)")
    under = found.get("under_seeds") or {}
    if under.get("readings"):
        out.append(f"{under['readings']} reading{'' if under['readings'] == 1 else 's'} on fewer than "
                   f"{under['seeds_at_least']} seeds left out ({under.get('imported') or 0} read in, "
                   f"{under.get('here') or 0} run here): their chains kept, each reading in the dex or bundle it "
                   "came from")
    cut = found.get("cut_short") or {}
    if cut.get("replaced") or cut.get("marked"):
        out.append(f"{cut['replaced']} reading{'' if cut['replaced'] == 1 else 's'} read in from runs cut short of a smaller "
                   f"size's run left out for this folder's own at the same size, {cut['marked']} kept and marked, not run "
                   "here yet")
    if found.get("differ_count"):
        out.append(f"{found['differ_count']} law{'' if found['differ_count'] == 1 else 's'} read here apart from "
                   f"the record: this folder's reading written, the record's held back")
    return out


__all__ = ["CONTRACT", "WHY", "differing", "held_back", "held_laws", "kept_own", "kept_part", "verified_laws", "words"]
