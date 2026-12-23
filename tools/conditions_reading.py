from __future__ import annotations

import gzip
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import conditions as C  # noqa: E402

MEANS = ("d_s", "d_V", "d_B", "d_w", "reach", "mean_degree", "giant_fraction", "kappa", "triangles_per_node")


def _rows(root: Path, name: str):
    path = Path(root) / "tables" / name
    if not path.is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def _json(value):
    if isinstance(value, str) and value[:1] in "{[":
        return json.loads(value)
    return value if isinstance(value, (dict, list)) else {}


def focus_of(root: Path) -> dict:
    path = Path(root) / "focus.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def campaign_laws(root: Path, campaigns: set[str]) -> dict[str, dict[str, dict]]:
    out: dict[str, dict[str, dict]] = {campaign: {} for campaign in campaigns}
    for row in _rows(root, "laws.ndjson.gz"):
        campaign = str(row.get("campaign_id"))
        if campaign in out:
            out[campaign][str(row["candidate_id"])] = {"code": row.get("code"), "spec": _json(row.get("spec"))}
    return out


def seeds_of(root: Path, campaigns: set[str]) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = defaultdict(list)
    for row in _rows(root, "chains.ndjson.gz"):
        campaign = str(row.get("campaign_id"))
        if campaign not in campaigns or not row.get("ran"):
            continue
        edges, accepted = row.get("final_edges"), row.get("accepted_moves")
        moved = None if not edges or accepted is None else float(accepted) / float(edges)
        out[(campaign, str(row["candidate_id"]), str(row["chain"]), int(row["n"]))].append(
            {"moved": moved, "capped": bool(row.get("ended_at_cap")), "seconds": float(row.get("seconds") or 0.0),
             "degree": row.get("final_mean_degree")})
    return out


def _side(cell: dict, seeds: list[dict]) -> dict:
    each = [seed["moved"] for seed in seeds if seed["moved"] is not None]
    side = {key: {"mean": cell.get(key)} for key in MEANS}
    degrees = [float(seed["degree"]) for seed in seeds if isinstance(seed.get("degree"), (int, float))]
    if len(degrees) > 1 and side["mean_degree"]["mean"] is not None:
        mean = sum(degrees) / len(degrees)
        spread = (sum((d - mean) ** 2 for d in degrees) / (len(degrees) - 1)) ** 0.5
        side["mean_degree"]["se"] = spread / len(degrees) ** 0.5
    side["moved"] = {"median": cell.get("moved"), "values": each, "seeds": len(each), "of": len(seeds)}
    side["ended_at_cap"] = {"seeds": sum(1 for seed in seeds if seed["capped"]), "of": len(seeds)}
    return side


def load(root: Path, campaigns: list[str]) -> dict[str, dict[str, dict]]:
    root = Path(root)
    wanted = {str(campaign) for campaign in campaigns if campaign is not None}
    known = campaign_laws(root, wanted)
    seeds = seeds_of(root, wanted)
    held: dict[tuple, dict] = defaultdict(lambda: {"n": defaultdict(dict), "seconds": defaultdict(float)})
    for row in _rows(root, "rungs.ndjson.gz"):
        campaign, law, n = str(row["campaign_id"]), str(row["candidate_id"]), int(row["n"])
        if campaign not in wanted:
            continue
        one = held[(campaign, law)]
        for start, cell in (row.get("per_start") or {}).items():
            found = seeds.get((campaign, law, start, n)) or []
            moves = [seed["moved"] for seed in found if seed["moved"] is not None]
            means = {key: pair[0] for key, pair in cell.items()}
            one["n"][n][start] = _side(dict(means, moved=statistics.median(moves) if moves else None), found)
            one["seconds"][n] += sum(seed["seconds"] for seed in found)
    out: dict[str, dict[str, dict]] = {campaign: {} for campaign in sorted(wanted)}
    for (campaign, law), one in held.items():
        rungs = [{"n": n, **{k: v for k, v in starts.items() if k in C.TWINS},
                  "more_given": {k: v for k, v in starts.items() if k not in C.TWINS}} for n, starts in sorted(one["n"].items())]
        kept = (known.get(campaign) or {}).get(law) or {}
        out[campaign][law] = {"code": kept.get("code"), "spec": kept.get("spec") or {}, "chains": {"rungs": rungs},
                              "seconds": dict(one["seconds"])}
    return out


def family_of(spec: dict) -> str:
    from graph_scale_dynamics.operations import dex_groups
    return dex_groups.family_of(spec)


def searches_of(root: Path, focus: dict, known: dict[str, dict[str, dict]]) -> list[dict]:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import zone_search as Z
    held = [d for d in focus.get("done") or [] if (d.get("search") or {}).get("lines")]
    current = focus.get("current") or {}
    if (current.get("search") or {}).get("lines"):
        held.append(current)
    out = []
    for entry in held:
        spec = ((known.get(str(entry["of"])) or {}).get(str(entry["law"])) or {}).get("spec")
        lines = Z.lines_for(spec) if spec else {}
        search = entry["search"]
        steps = []
        for key, line in (search.get("lines") or {}).items():
            for step in (line.get("steps") or {}).values():
                law = step.get("law")
                if law is None and key in lines:
                    child = Z.stepped(spec, tuple(lines[key]["path"]), int(line["sign"]), float(step["at"]))
                    law = None if child is None else dsl.fingerprint(dsl.normalize(child))
                steps.append({"line": key, "param": line.get("param"), "at": float(step["at"]), "law": law,
                              "verdict": step.get("verdict"), "curves": (step.get("curves") or {}).get("alike"),
                              "light": step.get("light") if not isinstance(step.get("light"), dict)
                              else step["light"].get("alike")})
        out.append({"label": entry.get("label"), "law": str(entry["law"]), "of": str(entry["of"]), "stage": entry.get("stage"),
                    "search": search, "steps": steps})
    return out
