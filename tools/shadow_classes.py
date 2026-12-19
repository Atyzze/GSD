#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import retired  # noqa: E402
from graph_scale_dynamics.research import behaviours as B  # noqa: E402


def members(by_law: dict) -> list[str]:
    return sorted(law for law, by_n in by_law.items()
                  if retired.space_read([{"n": n, "per_start": cells} for n, cells in by_n.items()]))


def said(found: dict, ends: int) -> list[str]:
    out = [f"{found['changed']:,} of the {found['laws']:,} laws a space probe reads at N={retired.AT_N:,} or above would change class: "
           f"the class of scheme 916 at N={B.AT_CLASS:,}, and the shadow's at the largest size where all eight starts read"
           + ("" if ends else "; no start's end was recorded in this bundle (before 1102), so the shadow reads none full")]
    out += [f"  {count:,} {kind}" for kind, count in found["by_kind"].items()]
    out += [f"  {found['by_the_words']:,} by the words alone (the shadow's class at N={B.AT_CLASS:,}), {found['by_the_size']:,} by the size "
            f"alone (916's class at the largest size where all eight starts read)"]
    out += [f"  {one['law'][:12]}: {one['now'] or '-'} at N={one['at']:,}, {one['shadow'] or '-'} "
            + (f"at N={one['shadow_at']:,}" if one["shadow_at"] else "at no size") for one in found["rows"]]
    return out


def main(argv: list[str] | None = None) -> int:
    from tools import behaviour_reading as T
    parser = argparse.ArgumentParser(description="tools/shadow_classes.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .tar.zst")
    parser.add_argument("--json", help="write every row as JSON here")
    args = parser.parse_args(argv)
    held = T.opened(Path(args.bundle))
    found = B.shadow_classes(held["held"], held["by_law"], held["ends"], held["specs"], laws=members(held["by_law"]))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(said(found, len(held["ends"]))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
