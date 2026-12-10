from __future__ import annotations

CONTRACT = "gsd-recorded-seeds-1"
FLAG = "dex_recorded_seeds"
RULE = ("a law read in from a dex runs again on the seeds its record ran it on, size by size: at a size the record ran, "
        "its own seeds there, the lowest first, the campaign's own seeds after them where the record ran fewer; at a size "
        "it never ran, the seeds it ran at the most sizes; so a run here meets the record's run of the same seed and is "
        "compared with it chain by chain")


def of_chains(rows) -> dict[str, dict[str, list[int]]]:
    found: dict[str, dict[str, set[int]]] = {}
    for row in rows or []:
        if not row.get("ran") or not row.get("n") or row.get("seed") is None or row.get("law") is None:
            continue
        found.setdefault(str(row["law"]), {}).setdefault(str(int(row["n"])), set()).add(int(row["seed"]))
    return {law: {n: sorted(seeds) for n, seeds in sorted(sizes.items(), key=lambda item: int(item[0]))}
            for law, sizes in sorted(found.items())}


def _document(repo):
    from graph_scale_dynamics.db.control_documents import ControlDocument
    return ControlDocument(repo, FLAG, default={"contract": CONTRACT, "laws": {}}, contract=CONTRACT)


def held(repo) -> dict[str, dict[str, list[int]]]:
    return dict(_document(repo).read().get("laws") or {})


def note(repo, seeds: dict[str, dict[str, list[int]]]) -> int:
    added = []

    def mutate(found: dict) -> dict:
        laws = dict((found or {}).get("laws") or {})
        for law, sizes in (seeds or {}).items():
            if str(law) not in laws and sizes:
                laws[str(law)] = sizes
                added.append(str(law))
        return {"contract": CONTRACT, "rule": RULE, "laws": laws}
    _document(repo).update(mutate, sort_keys=True, separators=(",", ":"))
    return len(added)


def reads_a_record(spec: dict | None) -> bool:
    from graph_scale_dynamics.operations import study_design, zone_search
    design = (spec or {}).get("study_design") or {}
    return design.get("kind") == study_design.SEED or (design.get("focus") or {}).get("part") == zone_search.VERIFY


def for_rung(recorded: dict | None, law: str, n: int, count: int, fallback: list[int]) -> list[int] | None:
    sizes = (recorded or {}).get(str(law)) or {}
    if not sizes:
        return None
    own = sizes.get(str(int(n)))
    if not own:
        tally: dict[tuple, int] = {}
        for seeds in sizes.values():
            tally[tuple(seeds)] = tally.get(tuple(seeds), 0) + 1
        own = list(max(tally, key=lambda key: (tally[key], -len(key), [-seed for seed in key])))
    chosen = sorted(int(seed) for seed in own)[:int(count)]
    return chosen + [seed for seed in fallback if seed not in chosen][:max(0, int(count) - len(chosen))]


__all__ = ["CONTRACT", "FLAG", "RULE", "for_rung", "held", "note", "of_chains", "reads_a_record"]
