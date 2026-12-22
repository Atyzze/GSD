#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import paper_shadow  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402


def read(bundle: Path) -> dict:
    specs = {str(row["candidate_id"]): row["spec"] for row in S194.table(bundle, "laws") if row.get("spec")}
    return paper_shadow.compared((dict(row, start=row["chain"]) for row in S194.table(bundle, "chains") if row.get("ran")), specs.get)


def lines(found: dict) -> list[str]:
    total = sum(held["seconds"] for held in found["by_reason"].values()) or 1.0
    out = [f"{'what the paper says':<34}{'runs':>9}{'moved':>9}{'core hours':>12}{'share':>8}"]
    for reason, held in sorted(found["by_reason"].items(), key=lambda item: -item[1]["seconds"]):
        out.append(f"{reason:<34}{held['runs']:>9,}{held['moved']:>9,}{held['seconds'] / 3600:>12.2f}{held['seconds'] / total:>8.1%}")
    near = found["unlikely"]
    out.append(f"at a finite temperature, odds of any move under 1 in a million: {near['runs']:,} runs, {near['moved']} moved, {near['seconds'] / 3600:.2f} core hours")
    return out + [found["said"], f"wrong: {found['wrongs']}"] + [json.dumps(row, sort_keys=True) for row in found["wrong"]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=paper_shadow.SAID)
    parser.add_argument("bundle", type=Path, help="a study bundle, its folder or its .tar.zst")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    found = read(args.bundle)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 1 if found["wrongs"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
