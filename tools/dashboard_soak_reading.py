#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.services import dashboard_record as R  # noqa: E402
from tools.read_bundle import scratch_dir, unpacked  # noqa: E402

CONTRACT = "gsd-dashboard-soak-1"
GAP_SECONDS = 180.0
HEADER_ROUTES = ("/api/overview/study", "/api/reports/status/*", "/api/landscape/study")
PRESS = "/api/reports/trigger"
TARGET = {"hours": 4.0, "cores": 1.0, "p99_ms": 300.0, "press_ms": 2000.0, "memory_share": 0.05}
READING = ("the dashboard's own record over its latest stretch without a restart (no gap of more than three minutes "
           "in the API's rows), judged against the target of docs/agent/past/PLAN_DASHBOARD.md: at most one core for the "
           "API and the web together in every minute; the header's routes under 300 ms at the 99th percentile in "
           "every minute; no answer a server error; the press answered within 2 s; each process's memory within 5% "
           "from the stretch's first minute to its last, judged only over a stretch of four hours or more. A "
           "minute's percentile is the record's own, the header's as the web answered it (what a browser waits "
           "for); the fleet's runs finished in the stretch are counted beside.")


def _at(row: dict) -> float:
    return datetime.strptime(str(row["at_utc"])[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()


def latest_stretch(rows: list[dict]) -> tuple[float, float] | None:
    api = sorted(_at(row) for row in rows if row.get("process") == "api" and row.get("at_utc"))
    if not api:
        return None
    began = api[-1]
    for earlier, later in zip(reversed(api[:-1]), reversed(api[1:]), strict=True):
        if later - earlier > GAP_SECONDS:
            break
        began = earlier
    return began - 60.0, api[-1]


def _runs(root: Path) -> list[dict]:
    path = root / "tables" / "runs.ndjson.gz"
    if not path.is_file():
        return []
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _when(text) -> float | None:
    try:
        return _at({"at_utc": text})
    except (TypeError, ValueError):
        return None


def reading(rows: list[dict], runs: list[dict] | None = None, *, target: dict | None = None) -> dict:
    target = {**TARGET, **(target or {})}
    window = latest_stretch(rows)
    if window is None:
        return {"contract": CONTRACT, "reading": READING, "verdict": "no record",
                "misses": ["the bundle holds no row of the API's record"]}
    began, ended = window
    held = [row for row in rows if row.get("at_utc") and began <= _at(row) <= ended]
    hours = (ended - began) / 3600.0
    by_minute: dict[str, float] = defaultdict(float)
    by_process: dict[str, list[dict]] = defaultdict(list)
    for row in sorted(held, key=_at):
        by_process[str(row.get("process"))].append(row)
        if row.get("cpu_cores") is not None:
            by_minute[str(row["at_utc"])[:16]] += float(row["cpu_cores"])
    cores = list(by_minute.values())
    memory, door, errors = {}, {}, defaultdict(int)
    header = {route: {"minutes": 0, "above": 0, "worst_p99_ms": None} for route in HEADER_ROUTES}
    press = {"n": 0, "max_ms": None}
    streams = 0
    seen_by = "web" if "web" in by_process else "api"
    for process, found in sorted(by_process.items()):
        kept = [float(row["rss_mb"]) for row in found if row.get("rss_mb") is not None]
        if kept:
            memory[process] = {"first_mb": kept[0], "last_mb": kept[-1], "peak_mb": max(kept),
                               "growth": round((kept[-1] - kept[0]) / kept[0], 4) if kept[0] else None}
        refused = [int((row.get("door") or {}).get("refused") or 0) for row in found if row.get("door")]
        door[process] = (max(refused) - refused[0]) if refused else None
        for row in found:
            streams = max(streams, int(row.get("event_streams") or 0))
            for route, said in (row.get("routes") or {}).items():
                errors[f"{process} {route}"] += int(said.get("5xx") or 0)
                if route in header and process == seen_by and said.get("p99_ms") is not None:
                    header[route]["minutes"] += 1
                    header[route]["above"] += int(float(said["p99_ms"]) > target["p99_ms"])
                    header[route]["worst_p99_ms"] = max(float(said["p99_ms"]), header[route]["worst_p99_ms"] or 0.0)
                if route == PRESS and said.get("max_ms") is not None:
                    press["n"] += int(said.get("n") or 0)
                    press["max_ms"] = max(float(said["max_ms"]), press["max_ms"] or 0.0)
    finished = [run for run in runs or [] if (_when(run.get("finished_utc")) or 0.0) and
                began <= (_when(run.get("finished_utc")) or 0.0) <= ended]
    fleet = {"runs_finished": len(finished),
             "runs_an_hour": round(len(finished) / hours, 1) if hours > 0 else None,
             "cpu_hours_an_hour": (round(sum(float(run.get("user_cpu_seconds") or 0.0) for run in finished)
                                         / 3600.0 / hours, 2) if hours > 0 else None)}
    misses = []
    above = sum(1 for value in cores if value > target["cores"])
    if above:
        misses.append(f"{above} of {len(cores)} minutes above {target['cores']} core (peak {max(cores):.2f})")
    for route, said in header.items():
        if said["above"]:
            misses.append(f"{route}: {said['above']} of {said['minutes']} minutes with a p99 above "
                          f"{target['p99_ms']:.0f} ms (worst {said['worst_p99_ms']} ms)")
    failed = {key: count for key, count in sorted(errors.items()) if count}
    if failed:
        misses.append(f"server errors: {failed}")
    if press["max_ms"] is not None and press["max_ms"] > target["press_ms"]:
        misses.append(f"the press took {press['max_ms']} ms at its slowest")
    long_enough = hours >= target["hours"]
    for process, said in memory.items():
        if long_enough and said["growth"] is not None and said["growth"] > target["memory_share"]:
            misses.append(f"{process}'s memory grew {100 * said['growth']:.1f}% over the stretch")
    verdict = ("misses the target" if misses else "holds the target" if long_enough
               else f"holds so far, {hours:.1f} hours of the {target['hours']:.0f} a soak needs")
    return {"contract": CONTRACT, "reading": READING, "verdict": verdict, "misses": misses,
            "stretch": {"from_utc": datetime.fromtimestamp(began, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                        "to_utc": datetime.fromtimestamp(ended, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                        "hours": round(hours, 2), "minutes": len(cores)},
            "cores": {"mean": round(sum(cores) / len(cores), 3) if cores else None,
                      "peak": round(max(cores), 3) if cores else None, "minutes_above": above},
            "memory": memory, "header": header, "press": press, "server_errors": failed,
            "refused_at_the_door": door, "most_event_streams": streams, "fleet": fleet}


def read(bundle: Path) -> dict:
    root = unpacked(Path(bundle), scratch_dir("gsd_soak_"))
    found = [root / R.FILE] if (root / R.FILE).is_file() else sorted(root.rglob(R.FILE))
    if not found:
        return {"contract": CONTRACT, "reading": READING, "verdict": "no record",
                "misses": [f"the bundle holds no {R.FILE}: it was made before build 1039"]}
    return reading(R.read_rows(found[0]), _runs(found[0].parent))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/dashboard_soak_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle")
    parser.add_argument("--json", default=None)
    args = parser.parse_args(argv)
    found = read(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    stretch = found.get("stretch") or {}
    print(f"the dashboard {found['verdict']}"
          + (f" over {stretch['hours']} hours, {stretch['from_utc']} to {stretch['to_utc']}" if stretch else ""))
    for miss in found["misses"]:
        print(f"  miss: {miss}")
    if stretch:
        print(f"  cores (API and web): mean {found['cores']['mean']}, peak {found['cores']['peak']}")
        for process, said in found["memory"].items():
            print(f"  {process} memory: {said['first_mb']} MB to {said['last_mb']} MB, peak {said['peak_mb']} MB")
        for route, said in found["header"].items():
            print(f"  {route}: worst minute's p99 {said['worst_p99_ms']} ms over {said['minutes']} minutes")
        print(f"  the press: {found['press']['n']} answered, slowest {found['press']['max_ms']} ms; "
              f"most event streams {found['most_event_streams']}; refused at the door {found['refused_at_the_door']}")
        fleet = found["fleet"]
        print(f"  the fleet beside it: {fleet['runs_finished']} runs finished, {fleet['runs_an_hour']} an hour, "
              f"{fleet['cpu_hours_an_hour']} CPU-hours an hour")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
