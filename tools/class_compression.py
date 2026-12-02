#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main(argv=None) -> int:
    from graph_scale_dynamics.operations import compressed_classes as C
    from graph_scale_dynamics.operations import dex as D
    parser = argparse.ArgumentParser(prog="tools/class_compression.py", description="see docs/TOOLS.md")
    parser.add_argument("dex")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    held = D.files(args.dex, (D.NAME,))
    if D.NAME not in held:
        print(f"refused: {args.dex} is not a dex: it holds no {D.NAME}", file=sys.stderr)
        return 2
    document = json.loads(held[D.NAME])
    if document.get("contract") != D.CONTRACT:
        print(f"refused: {args.dex} is a dex of {document.get('contract')}, which records no zones' conditions",
              file=sys.stderr)
        return 2
    found_classes = ((document.get("classes") or {}).get("found") or {})
    by_zone = {int(zone): name for zone, name in (found_classes.get("zone_class") or {}).items()}
    found = C.compress(document.get("zones") or [], by_zone)
    print(C.words(found, len(found_classes.get("classes") or []) or None))
    for group in found["groups"]:
        print(f"  {len(group['zones']):>3} zones, {group['laws']:>3} laws: {group['role']}"
              + (f", keeps {', '.join(group['keeps'])}" if group["keeps"] else "")
              + (f" ({', '.join(group['classes'])})" if group["classes"] else ""))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
