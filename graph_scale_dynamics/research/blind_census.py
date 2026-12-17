from __future__ import annotations

import collections
import gzip
import json

CONTRACT = "gsd-blind-census-1"
BLIND = "blind"
TWINS = ("empty", "random", "given")
SIZES = (64, 256, 1024, 4096, 16384, 65536)
BANDS = ((1, 4), (5, 10), (11, 18), (19, 30), (31, None))
SAID = ("the blind draw of a study bundle, its laws counted by regime: how far each was read (`top_n`, its largest "
        "size), how many score and in which band, the chain each scorer scores best on (a twin, empty or random, or "
        "a lattice it was given) and the dimension that chain reads; read from the bundle's `tables/laws.ndjson.gz` "
        "and the blind campaigns its `study.json` names, nothing run again")


def rows(raw: bytes | None) -> list[dict]:
    if not raw:
        return []
    return [json.loads(line) for line in gzip.decompress(raw).decode("utf-8").splitlines() if line.strip()]


def blind_campaigns(study: dict) -> list[str]:
    return [str(c.get("campaign_id")) for c in study.get("campaigns") or []
            if (c.get("study_design") or {}).get("kind") == BLIND]


def score_of(row: dict) -> dict:
    found = row.get("law_score")
    return found if isinstance(found, dict) else {}


def band_of(score: int) -> str | None:
    for low, high in BANDS:
        if score >= low and (high is None or score <= high):
            return f"{low}+" if high is None else f"{low}-{high}"
    return None


def reach_of(top_n) -> str:
    if top_n is None:
        return "not read"
    n = int(top_n)
    return str(n) if n < SIZES[-1] else f"{SIZES[-1]}+"


def census(laws: list[dict], blind: list[str]) -> dict:
    mine = [row for row in laws if str(row.get("campaign_id")) in set(blind)]
    out: dict = {"contract": CONTRACT, "said": SAID, "campaigns": list(blind), "laws": len(mine), "regimes": {}}
    for regime in sorted({str(row.get("regime")) for row in mine}):
        held = [row for row in mine if str(row.get("regime")) == regime]
        scored = [(row, score_of(row)) for row in held if int(score_of(row).get("score") or 0) > 0]
        twins = [(row, s) for row, s in scored if str(s.get("chain")) in TWINS]
        ds = sorted(float(s["d"]) for _, s in twins if isinstance(s.get("d"), (int, float)))
        out["regimes"][regime] = {
            "laws": len(held),
            "reach": dict(sorted(collections.Counter(reach_of(row.get("top_n")) for row in held).items(),
                                 key=lambda kv: (kv[0] == "not read", int(kv[0].rstrip("+")) if kv[0][0].isdigit() else 0))),
            "scoring": len(scored),
            "bands": dict(collections.Counter(band_of(int(s["score"])) for _, s in scored)),
            "by_chain": dict(collections.Counter(str(s.get("chain")) for _, s in scored).most_common()),
            "twins_scoring": len(twins),
            "twins_d": [ds[0], ds[-1]] if ds else None,
            "best": [{"code": row.get("code"), "law": str(row.get("candidate_id"))[:12], "score": int(s["score"]),
                      "chain": s.get("chain"), "d": s.get("d"), "to_n": s.get("to_n")}
                     for row, s in sorted(scored, key=lambda rs: (-int(rs[1]["score"]), str(rs[0].get("code"))))[:5]]}
    every = [score_of(row) for row in mine]
    twins = [s for s in every if int(s.get("score") or 0) > 0 and str(s.get("chain")) in TWINS]
    ds = [float(s["d"]) for s in twins if isinstance(s.get("d"), (int, float))]
    out["scoring"] = sum(1 for s in every if int(s.get("score") or 0) > 0)
    out["twins_scoring"] = len(twins)
    out["twins_most_d"] = max(ds) if ds else None
    return out


def lines(found: dict) -> list[str]:
    out = [f"{found['laws']:,} blind laws in campaign{'s' if len(found['campaigns']) != 1 else ''} "
           f"{', '.join(found['campaigns'])}; {found['scoring']} score; {found['twins_scoring']} of them on a twin "
           f"(empty or random), the largest d a twin reads {found['twins_most_d']}"]
    head = ["regime", "laws", *[f"to {n:,}" for n in SIZES[:-1]], f"{SIZES[-1]:,}+", "scoring", "on a twin",
            "a twin's d", "on a lattice"]
    out.append(" | ".join(head))
    for regime, row in found["regimes"].items():
        reach = row["reach"]
        lattice = row["scoring"] - row["twins_scoring"]
        d = row["twins_d"]
        out.append(" | ".join([regime, f"{row['laws']:,}", *[f"{reach.get(str(n), 0):,}" for n in SIZES[:-1]],
                               f"{reach.get(f'{SIZES[-1]}+', 0):,}", str(row["scoring"]), str(row["twins_scoring"]),
                               "-" if d is None else f"{d[0]:.2f} to {d[1]:.2f}", str(lattice)]))
    for regime, row in found["regimes"].items():
        if row["best"]:
            out.append(f"  {regime}, the best: " + "; ".join(
                f"{b['code']} {b['score']} on {b['chain']}, d {b['d']}" for b in row["best"]))
    return out


__all__ = ["BANDS", "BLIND", "CONTRACT", "SAID", "SIZES", "TWINS", "band_of", "blind_campaigns", "census", "lines",
           "reach_of", "rows", "score_of"]
