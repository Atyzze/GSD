#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import start_table as T  # noqa: E402

MEMBERS = ("study.json", "tables/chains.ndjson.gz")
MEASURES = ("chains", "empty_share", "seconds_median", "seconds_p90", "seconds_total", "moves_median",
            "mean_degree_median")


def read(path: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    found = D.files(Path(path), MEMBERS)
    missing = [name for name in MEMBERS if name not in found]
    if missing:
        raise ValueError(f"{path} is no study bundle with its chains: {', '.join(missing)} missing")
    study = json.loads(found["study.json"])
    table = T.of_bundle(D._rows(found["tables/chains.ndjson.gz"]), study.get("campaigns") or [])
    return dict(table, study=study.get("study_id"), built_utc=study.get("built_utc"))


def _value(cell: dict | None, measure: str) -> str:
    if not cell or cell.get(measure) is None:
        return "-"
    value = cell[measure]
    if measure == "empty_share":
        return f"{100 * value:.0f}%"
    if measure.startswith("seconds"):
        return f"{value:.2f}s" if value < 10 else f"{value:,.0f}s"
    if measure == "mean_degree_median":
        return f"{value:.2f}"
    return f"{value:,}"


def text(table: dict, measures=("seconds_median",)) -> str:
    sizes = table["sizes"]
    names = table.get("names") or {}
    lines = [f"study {table.get('study')}, bundle of {table.get('built_utc')}: the blind campaigns "
             f"{', '.join(table['campaigns']) or 'none'}"]
    for measure in measures:
        lines.append("")
        lines.append(measure.ljust(12) + "".join(f"N={n:,}".rjust(12) for n in sizes))
        for start in table["starts"]:
            cells = table["cells"].get(start) or {}
            lines.append(names.get(start, start).ljust(12) + "".join(_value(cells.get(str(n)), measure).rjust(12)
                                                                      for n in sizes))
    memory = table.get("memory") or {}
    lines.append("")
    lines.append("seed memory".ljust(12) + "".join(
        (f"{memory[str(n)]['median_bytes'] / 2 ** 20:,.0f}MiB" if str(n) in memory else "-").rjust(12) for n in sizes))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="each start of a bundle's blind draw, size by size, as Home draws it")
    parser.add_argument("bundle")
    parser.add_argument("--measure", choices=MEASURES + ("all",), default="seconds_median")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    table = read(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(table, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(text(table, MEASURES if args.measure == "all" else (args.measure,)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
