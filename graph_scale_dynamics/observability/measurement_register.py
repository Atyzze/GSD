from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "graph_scale_dynamics" / "resources" / "register" / "measurement_register.json"
PAGE = ROOT / "docs" / "MEASUREMENT_REGISTER.md"
CONTRACT = "gsd-measurement-register-4"
EVERY, CENTRAL, NONE = "of every reading", "of central laws", "not of a dex record"
SCOPES = (EVERY, CENTRAL, NONE)
FIRST_STEPS = ("import", "re-run", "classify", "bounds", "push")
LAST_STEP = "dex written"
KINDS = ("metric", "probe", "experiment")
NESTED = ("per_start", "work_parts", "along")


def load(path: Path | None = None) -> dict:
    found = json.loads(Path(path or PATH).read_text(encoding="utf-8"))
    if found.get("contract") != CONTRACT:
        raise ValueError(f"not a measurement register: {found.get('contract')!r}")
    return found


def owners(register: dict) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for item in list(register["entries"]) + list(register["rules"]):
        for value in item.get("values") or []:
            out.setdefault(str(value), []).append(str(item["name"]))
    for group, keys in register["keys"].items():
        for value in keys["names"]:
            out.setdefault(str(value), []).append(str(group))
    return out


def defined(path: Path, symbol: str) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    name = re.escape(symbol)
    return re.search(rf"^\s*(?:def|class)\s+{name}\b|^\s*{name}\s*[:=]|[\"']{name}[\"']", text, re.M) is not None


def readers(register: dict) -> dict[str, dict]:
    return {str(e["name"]): dict(e["on_a_graph"]) for e in register["entries"] if e.get("on_a_graph")}


def missing_references(register: dict, root: Path = ROOT) -> list[str]:
    missing = []
    for item in list(register["entries"]) + list(register["rules"]):
        reader = (item.get("on_a_graph") or {}).get("reader")
        need = item.get("of_central_laws") or {}
        for reference in (list(item.get("reference") or []) + ([reader] if reader else [])
                          + [need[key] for key in ("reads", "said") if need.get(key)]):
            path, _, symbol = str(reference).partition("::")
            if not symbol or not defined(Path(root) / path, symbol):
                missing.append(f"{item['name']}: {reference}")
    return missing


def steps(register: dict | None = None) -> list[dict]:
    register = load() if register is None else register
    asked = [{"step": str(e["dex"].get("step") or e["name"]), "entry": str(e["name"]), "version": e["dex"]["version"]}
             for e in register["entries"] if (e.get("dex") or {}).get("scope") == CENTRAL]
    return ([{"step": step} for step in FIRST_STEPS] + asked + [{"step": LAST_STEP}])


def dex_gaps(register: dict, dex_columns: set[str]) -> list[str]:
    gaps = []
    for e in register["entries"]:
        found = e.get("dex") or {}
        scope = found.get("scope")
        if scope not in SCOPES:
            gaps.append(f"{e['name']}: no scope of a dex record")
            continue
        if scope == NONE:
            if not found.get("why"):
                gaps.append(f"{e['name']}: not of a dex record, and no why")
            carried = sorted(set(e.get("values") or []) & set(dex_columns))
            if carried:
                gaps.append(f"{e['name']}: said not of a dex record, but a dex carries {', '.join(carried)}")
            continue
        if not found.get("version"):
            gaps.append(f"{e['name']}: {scope} with no version")
        if scope == EVERY and int((found.get("requirement") or {}).get("seeds") or 0) < 3:
            gaps.append(f"{e['name']}: of every reading with fewer than three seeds asked")
        if scope == CENTRAL and (found.get("requirement") != "of_central_laws" or not e.get("of_central_laws")):
            gaps.append(f"{e['name']}: of central laws with no requirement of them")
    return gaps


def unnamed(register: dict, columns: set[str]) -> list[str]:
    return sorted(set(columns) - set(owners(register)))


def columns_of(tables: dict[str, list[str]], nested: dict[str, list[str]] | None = None) -> set[str]:
    return {str(c) for names in tables.values() for c in names} | {str(c) for names in (nested or {}).values()
                                                                   for c in names}


def _cell(value) -> str:
    return str(value if value not in (None, "", []) else "").replace("|", "\\|").replace("\n", " ")


def page(register: dict) -> str:
    lines = ["# The measurement register", "",
             "Written by `tools/measurement_register.py page --write` from "
             "`graph_scale_dynamics/resources/register/measurement_register.json` "
             f"({register['contract']}, since {register['since']}); the file is the register, this page shows it. What "
             "the register is and how an entry is added: `docs/roadmap/measurements/measurement_register.md`.", "",
             "**Read on one graph**: " + register["on_a_graph"] + ".", ""]
    for kind in KINDS:
        mine = [e for e in register["entries"] if e["kind"] == kind]
        said = register["kinds"][kind]
        lines += [f"## {kind.capitalize()}s ({len(mine)})", "", said[:1].upper() + said[1:] + ".", "",
                  "| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Read on one graph | Status |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for e in mine:
            status = e["status"] + (f", {e['since']}" if e.get("since") else "")
            graph = e.get("on_a_graph") or {}
            alone = (f"`{graph['reader'].rpartition('/')[2]}`: " + ", ".join(f"`{k}`" for k in graph["keys"])
                     if graph else "")
            lines.append("| " + " | ".join(_cell(x) for x in (
                e["name"], e["definition"], ", ".join(f"`{r}`" for r in e["reference"]),
                ", ".join(f"`{v}`" for v in e["values"]), e["vote"], e["directed"], alone, status)) + " |")
        lines.append("")
    needs = [e for e in register["entries"] if e.get("of_central_laws")]
    lines += ["## What every class's central law must hold", "", register["of_central_laws"][:1].upper()
              + register["of_central_laws"][1:] + ".", "", "| Name | Sizes | Seeds | Version | From |",
              "| --- | --- | --- | --- | --- |"]
    for e in needs:
        need = e["of_central_laws"]
        lines.append("| " + " | ".join(_cell(x) for x in (
            e["name"], ", ".join(f"{int(n):,}" for n in need["sizes"]), need["seeds"], f"`{need['version']}`",
            need.get("from"))) + " |")
    lines.append("")
    lines += ["## How each entry stands to a dex's records", "", register["dex"][:1].upper() + register["dex"][1:] + ".",
              "", "| Name | Scope | Version | Seeds | Why not |", "| --- | --- | --- | --- | --- |"]
    for e in register["entries"]:
        found = e.get("dex") or {}
        need = found.get("requirement")
        seeds = (need.get("seeds") if isinstance(need, dict) else (e.get("of_central_laws") or {}).get("seeds"))
        lines.append("| " + " | ".join(_cell(x) for x in (
            e["name"], found.get("scope"), f"`{found['version']}`" if found.get("version") else "", seeds,
            found.get("why"))) + " |")
    lines += ["", "The Dex page's steps, drawn from this file: " + " → ".join(one["step"] for one in steps(register))
              + ".", ""]
    lines += ["## The rules that read the register", "", "| Rule | Reads | Effect | Reference | Values it owns |",
              "| --- | --- | --- | --- | --- |"]
    for r in register["rules"]:
        lines.append("| " + " | ".join(_cell(x) for x in (
            r["name"], ", ".join(r["reads"]), r["effect"], ", ".join(f"`{x}`" for x in r["reference"]),
            ", ".join(f"`{v}`" for v in r["values"]))) + " |")
    lines += ["", "## The keys a record carries beside its readings", "", "| Group | What | Names |", "| --- | --- | --- |"]
    for group, keys in register["keys"].items():
        lines.append("| " + " | ".join(_cell(x) for x in (group, keys["what"],
                                                           ", ".join(f"`{n}`" for n in keys["names"]))) + " |")
    return "\n".join(lines) + "\n"


__all__ = ["CENTRAL", "CONTRACT", "EVERY", "FIRST_STEPS", "KINDS", "LAST_STEP", "NESTED", "NONE", "PAGE", "PATH",
           "SCOPES", "columns_of", "defined", "dex_gaps", "load", "missing_references", "owners", "page", "readers",
           "steps", "unnamed"]
