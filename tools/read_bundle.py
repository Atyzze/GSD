#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def unpacked(bundle: Path, scratch: Path) -> Path:
    from graph_scale_dynamics.infrastructure import archives
    root, scratch = Path(bundle), Path(scratch)
    if not root.is_dir():
        archives.unpack(root, scratch)
        tops = [p for p in scratch.iterdir() if p.is_dir()]
        root = tops[0] if len(tops) == 1 else scratch
    found = [root] if (root / "study.json").is_file() else sorted(p.parent for p in root.rglob("study.json"))
    return found[0] if found else root


def scratch_dir(prefix: str) -> Path:
    import atexit
    import shutil
    folder = Path(tempfile.mkdtemp(prefix=prefix))
    atexit.register(shutil.rmtree, folder, True)
    return folder


def _unpack(path: Path) -> Path:
    return unpacked(path, scratch_dir("gsd_bundle_"))


def evidence_of(root: Path, name: str) -> list[Path]:
    return [*sorted(Path(root).glob(f"evidence/{name}")), *sorted(Path(root).glob(f"campaign_*_reports_*/evidence/{name}"))]


def _load(path: Path) -> dict:
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _n(value) -> str:
    return "-" if value is None else f"{int(value):,}"


def study_lines(study: dict) -> list[str]:
    campaigns = study.get("campaigns") or []
    lines = [f"study {study.get('study_id')}: build {study.get('build_number')}, built {study.get('built_utc')}; "
             f"{len(campaigns)} campaigns"]
    for one in campaigns:
        lines.append(f"  campaign {one.get('campaign_id')} ({one.get('name') or (one.get('quadrant') or {}).get('label')}): "
                     f"{one.get('state')}, {_n(one.get('laws'))} laws, {_n(one.get('graphs'))} simulations"
                     + (f" ({_n(one['graphs_finished'])} graphs)" if one.get("graphs_finished") is not None else ""))
        answers = (one.get("known_answers") or {}).get("overall")
        if answers:
            lines.append(f"    known answers: {answers}")
    lines += [f"  campaign {one.get('campaign_id')} left out: {one.get('why')}"
              for one in [*(study.get("left_out") or []), *(study.get("missing") or [])]]
    return lines


def table_lines(root: Path) -> list[str]:
    named = _load(root / "tables" / "README.json").get("tables") or {}
    if not named:
        return []
    return ["tables:"] + [f"  {name:<24} {_n(one.get('rows')):>10}  one row per {one.get('one_row_per')}"
                          + (f"; unavailable: {one['unavailable']}" if one.get("unavailable") else "")
                          for name, one in sorted(named.items())]


def operations_lines(found: dict) -> list[str]:
    if not found.get("sizes"):
        return []
    share = found.get("given_up_share")
    lines = [f"how it ran: {found['hours']:,} core hours in runs, {found['probe_hours']:,} in probe readings, "
             f"{found['given_up_hours']:,} given up" + (f" ({share:.1%})" if share is not None else ""),
             f"  {'N':>9} {'done':>9} {'running':>8} {'queued':>8} {'failed':>7} {'hours':>10} {'given up':>9}"]
    lines += [f"  {_n(one['n']):>9} {_n(one['done']):>9} {_n(one['leased']):>8} {_n(one['queued']):>8} {_n(one['failed']):>7} "
              f"{one['hours']:>10,.1f} {one['given_up_hours']:>9,.1f}" for one in found["sizes"]]
    readings = found.get("readings") or {}
    for title, rows in (("given up", found.get("given_up")), ("failed for good", found.get("failed")),
                        ("probe readings that stand failed", readings.get("failed"))):
        lines += [f"  {title}: {one['words']}, {_n(one['runs'])}" + (f" of {_n(one['laws'])} laws" if one.get("laws") is not None else "")
                  for one in rows or []]
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/read_bundle.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle (.zip, an older .tar.zst) or its unpacked folder")
    root = _unpack(Path(parser.parse_args(argv).bundle))
    study = _load(root / "study.json")
    if not study:
        raise SystemExit(f"no study.json in {root.name}: this is no study bundle")
    operations = next((_load(path) for path in evidence_of(root, "operations.json")), {})
    print("\n".join([*study_lines(study), *operations_lines(operations), *table_lines(root)]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
