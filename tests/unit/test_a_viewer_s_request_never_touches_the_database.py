from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "load_dashboard.py"


def _measure(tmp_path: Path, viewers: int, *extra: str) -> dict:
    out = tmp_path / f"load_{viewers}.json"
    done = subprocess.run([sys.executable, str(TOOL), "--viewers", str(viewers), "--tabs", "3", "--seconds", "16",
                           "--out", str(out), *extra], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads(out.read_text(encoding="utf-8"))


def _refused(route: dict) -> dict:
    lost = sum(count for said, count in route["errors"].items() if said.startswith("0 "))
    answered = {said: count for said, count in route["errors"].items() if not said.startswith("0 ")}
    return answered if lost * 50 <= route["asked"] else route["errors"]


def test_viewers_read_snapshots_and_the_database_work_is_the_producers_alone(tmp_path):
    found = _measure(tmp_path, 4, "--press-every", "0")
    assert found["contract"] == "gsd-load-dashboard-2" and found["viewers"] == 4 and found["tabs"] == 3
    assert found["servers"]["cpu_cores"] is not None and found["servers"]["rss_mb_to"] > 0
    assert found["opening"]["page"]["answered"] == found["opening"]["page"]["asked"] == 4 * 3 * 3
    database = found["database"]
    assert database["in_requests_per_minute"] == 0.0, (
        f"a viewer's request read the database itself: {database}")
    routes = found["routes"]
    for route in ("overview", "reports-status", "landscape-meta", "catalog"):
        assert routes[route]["asked"] > 0 and not _refused(routes[route]), (route, routes[route])
    assert routes["reports-status"]["p50_s"] < 0.1, routes["reports-status"]
    capacity = found["capacity"]
    assert capacity["snapshots"]["reports status"]["kept"] == 1 and capacity["slots"]["dashboard"]["refused"] == 0


def test_the_operator_s_press_is_answered_beside_the_viewers(tmp_path):
    found = _measure(tmp_path, 2, "--press-every", "3")
    pressed = found["routes"]["make-bundle"]
    assert pressed["asked"] >= 2 and pressed["answered"] == pressed["asked"] and not pressed["errors"], pressed
    assert pressed["max_s"] < 2.0, pressed


def test_a_kept_alive_connection_is_not_held_back_by_the_wait_for_an_acknowledgement(monkeypatch, tmp_path):
    import http.client
    import statistics
    import time

    from tests.support import dashboard_servers as D

    served = D.serve(monkeypatch, tmp_path)
    try:
        conn = http.client.HTTPConnection("127.0.0.1", served.web, timeout=10)
        took = []
        for _ in range(12):
            started = time.monotonic()
            conn.request("GET", "/api/access", headers={"Host": "127.0.0.1"})
            answer = conn.getresponse()
            answer.read()
            took.append(time.monotonic() - started)
            assert answer.status == 200
        conn.close()
    finally:
        D.stop(served)
    assert statistics.median(took[2:]) < 0.025, f"each answer on a kept-alive connection waited: {took}"


def test_a_study_of_many_slow_batches_leaves_the_reports_page_answered(tmp_path):
    found = _measure(tmp_path, 3, "--press-every", "6", "--batches", "12", "--overview-seconds", "2")
    routes, capacity = found["routes"], found["capacity"]
    assert routes["reports-status"]["asked"] > 0 and not _refused(routes["reports-status"]), routes["reports-status"]
    assert not _refused(routes["make-bundle"]) and not _refused(routes["overview"]), routes
    overview = capacity["snapshots"]["overview"]
    assert overview["turns"] == 3 and overview["failing"] == [], overview
    holders = [held["route"] for held in capacity["slots"]["dashboard"]["holders"]]
    assert holders.count("overview rebuild") <= 3, holders
