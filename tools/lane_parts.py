#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations.process_ownership import die_with_owner, owned_env  # noqa: E402

KEPT = ROOT / "var" / "gate"
PART_SECONDS, UNKNOWN_BYTES_A_SECOND = 180.0, 2000.0


def digest_of(files: dict[str, str]) -> str:
    return hashlib.sha256(json.dumps(sorted(files.items())).encode("utf-8")).hexdigest()


def folder_of(files: dict[str, str], kept: Path = KEPT) -> Path:
    mine = Path(kept) / digest_of(files)[:32]
    for other in Path(kept).glob("*") if Path(kept).is_dir() else ():
        if other != mine:
            shutil.rmtree(other, ignore_errors=True)
    mine.mkdir(parents=True, exist_ok=True)
    return mine


def every_file(targets: list[str], root: Path = ROOT) -> list[str]:
    return [name for target in targets for name in (
        sorted(str(path.relative_to(root)) for path in (root / target).glob("test_*.py")) if (root / target).is_dir() else [target])]


def parts(files: list[str], durations: dict, *, most: float = PART_SECONDS, root: Path = ROOT) -> list[list[str]]:
    out, held = [[]], 0.0
    for name in files:
        seconds = float(durations.get(name) or (root / name).stat().st_size / UNKNOWN_BYTES_A_SECOND)
        if out[-1] and held + seconds > most:
            out.append([])
            held = 0.0
        out[-1].append(name)
        held += seconds
    return [part for part in out if part]


def name_of(part: list[str]) -> str:
    return hashlib.sha256("\n".join(part).encode("utf-8")).hexdigest()[:24]


def passed(folder: Path) -> dict[Path, list[str]]:
    return {mark.with_suffix(".xml"): mark.read_text(encoding="utf-8").split() for mark in sorted(folder.glob("*.passed")) if mark.with_suffix(".xml").is_file()}


def joined(junits: list[Path], target: Path) -> Path:
    whole = ET.Element("testsuites")
    for junit in junits:
        root = ET.parse(junit).getroot()
        whole.extend([root] if root.tag == "testsuite" else list(root.iter("testsuite")))
    ET.ElementTree(whole).write(target, encoding="utf-8")
    return target


def run(folder: Path, junit: Path, files: list[str], durations: dict, pytest: list[str], *, call=subprocess.call) -> int:
    before = passed(folder)
    done = {name for names in before.values() for name in names}
    status, made = 0, [mine for mine, names in before.items() if names and names[0] in files]
    for part in parts([name for name in files if name not in done], durations):
        mine = folder / f"{name_of(part)}.xml"
        mine.unlink(missing_ok=True)
        code = call([*pytest, f"--junitxml={mine}", "-o", "junit_family=xunit2", *part], cwd=ROOT, env=owned_env())
        if code == 0 and mine.is_file():
            mine.with_suffix(".passed").write_text("\n".join(part) + "\n", encoding="utf-8")
        status = status or code
        if not mine.is_file():
            return status or 1
        made.append(mine)
    joined(made, junit)
    print(f"{len(done & set(files))} of {len(files)} files had passed on this same tree before", flush=True)
    return status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/lane_parts.py: see docs/TOOLS.md, tools/test_suite.py")
    parser.add_argument("lane", type=Path, help="what to run, as tools/test_suite.py wrote it")
    args = parser.parse_args(argv)
    lane = json.loads(args.lane.read_text(encoding="utf-8"))
    die_with_owner()
    return run(Path(lane["folder"]), Path(lane["junit"]), every_file(lane["targets"]), lane["durations"], lane["pytest"])


if __name__ == "__main__":
    raise SystemExit(main())
