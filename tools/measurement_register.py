#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import measurement_register as R  # noqa: E402


def dex_columns(root: Path) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    found = sorted(Path(root).rglob("manifest.json"))
    manifest = next((json.loads(p.read_text(encoding="utf-8")) for p in found
                     if "tables" in json.loads(p.read_text(encoding="utf-8"))), None)
    if manifest is None:
        raise SystemExit(f"no dex manifest under {root}")
    return {name.split(".")[0]: list(entry["columns"]) for name, entry in manifest["tables"].items()}, {}


def inner_names(value) -> set[str]:
    if isinstance(value, list):
        return {str(k) for item in value if isinstance(item, dict) for k in item}
    if isinstance(value, dict):
        if value and all(isinstance(inner, dict) for inner in value.values()):
            return {str(k) for inner in value.values() for k in inner}
        return {str(k) for k in value}
    return set()


def bundle_columns(root: Path, rows: int = 2000) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    tables: dict[str, list[str]] = {}
    nested: dict[str, set] = {name: set() for name in R.NESTED}
    for path in sorted((Path(root) / "tables").glob("*.ndjson.gz")):
        names: set[str] = set()
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for number, line in enumerate(handle):
                if number >= rows:
                    break
                row = json.loads(line)
                names |= set(row)
                for key in R.NESTED:
                    nested[key] |= inner_names(row.get(key))
        tables[path.name.split(".")[0]] = sorted(names)
    return tables, {k: sorted(v) for k, v in nested.items()}


def check(args) -> int:
    from tools.read_bundle import _unpack
    register = R.load()
    problems = [f"reference not found: {m}" for m in R.missing_references(register)]
    problems += [f"owned twice: {v} by {', '.join(o)}" for v, o in sorted(R.owners(register).items()) if len(o) > 1]
    for kind, path in (("dex", args.dex), ("bundle", args.bundle)):
        if path is None:
            continue
        root = _unpack(Path(path))
        tables, nested = dex_columns(root) if kind == "dex" else bundle_columns(root)
        problems += [f"a value of the {kind} the register does not name: {c}"
                     for c in R.unnamed(register, R.columns_of(tables, nested))]
    for line in problems:
        print(line)
    print(f"{len(register['entries'])} entries, {len(register['rules'])} rules, "
          f"{sum(len(k['names']) for k in register['keys'].values())} keys: "
          + ("every check holds" if not problems else f"{len(problems)} problem(s)"))
    return 1 if problems else 0


def page(args) -> int:
    text = R.page(R.load())
    if args.write:
        R.PAGE.write_text(text, encoding="utf-8")
        print(f"wrote {R.PAGE.relative_to(ROOT)}")
    else:
        sys.stdout.write(text)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="the measurement register: check it, or write its page")
    sub = parser.add_subparsers(dest="command", required=True)
    checked = sub.add_parser("check")
    checked.add_argument("--dex", type=Path)
    checked.add_argument("--bundle", type=Path)
    written = sub.add_parser("page")
    written.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    return check(args) if args.command == "check" else page(args)


if __name__ == "__main__":
    raise SystemExit(main())
