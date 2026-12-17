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

from graph_scale_dynamics.research import healing_scaling as HS  # noqa: E402

MEMBERS = ("manifest.json", "laws.ndjson.gz")


def members(path: Path) -> dict[str, bytes]:
    import shutil
    import subprocess
    import tarfile
    from graph_scale_dynamics.operations import dex as D
    path = Path(path)
    if path.is_dir():
        root = D._root_of(path)
        return {name: (root / name).read_bytes() for name in MEMBERS if (root / name).is_file()}
    zstd = shutil.which("zstd")
    if not zstd:
        raise ValueError("reading a .tar.zst needs the zstd executable; give the unpacked folder instead")
    found: dict[str, bytes] = {}
    with subprocess.Popen([zstd, "-dc", str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as unzip:
        with tarfile.open(fileobj=unzip.stdout, mode="r|") as archive:
            for member in archive:
                name = member.name.split("/", 1)[-1]
                if member.isfile() and name in MEMBERS and name not in found:
                    handle = archive.extractfile(member)
                    found[name] = handle.read() if handle is not None else b""
    return found


def opened(path: Path) -> tuple[dict, list[dict]]:
    found = members(Path(path))
    missing = [name for name in MEMBERS if name not in found]
    if missing:
        raise ValueError(f"{path} is no dex with a central section: {', '.join(missing)} missing")
    laws = [json.loads(line) for line in gzip.decompress(found["laws.ndjson.gz"]).decode("utf-8").splitlines()
            if line.strip()]
    return json.loads(found["manifest.json"])["document"], laws


def words_of(laws: list[dict]) -> tuple[dict[tuple[str, str], str], dict[str, str]]:
    starts, classes = {}, {}
    for row in laws:
        held = (row.get("entry") or {}).get("classes") or []
        if not held:
            continue
        classes[str(row["law"])] = str(held[-1].get("name"))
        for start, word in (held[-1].get("words") or {}).items():
            starts[(str(row["law"]), str(start))] = str(word)
    return starts, classes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/healing_scaling.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex folder or its .tar.zst")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    document, laws = opened(Path(args.dex))
    starts, classes = words_of(laws)
    found = HS.reading((document.get("central") or {}).get("readings") or [], starts, classes)
    found["dex"] = Path(args.dex).name.split(".")[0]
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(HS.lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
