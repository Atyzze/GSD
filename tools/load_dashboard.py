from __future__ import annotations

import argparse
import http.client
import json
import os
import random
import subprocess
import sys
import tempfile
import threading
import time
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.domain.cadence import PAGE_SECONDS, TICK_SECONDS  # noqa: E402
from graph_scale_dynamics.services.api import deltas  # noqa: E402
from graph_scale_dynamics.services.dashboard_record import cpu_seconds, megabytes, resident_bytes  # noqa: E402

CONTRACT = "gsd-load-dashboard-3"
PER_HOST = 6
HEADER_RESTS_SECONDS = TICK_SECONDS
TOKEN = "load-dashboard-admin"
INTERNAL = "load-dashboard-internal"
TIMINGS = {"overview_seconds": 1.2, "query_seconds": 0.025, "connect_seconds": 0.005, "landscape_seconds": 20.0,
           "work_every": 2.0, "scan_seconds": 2.0}
READING = ("the dashboard's own web and API servers, in a process of their own, over a timed stand-in database: "
           "each viewer a browser of six "
           "connections whose tabs share one event stream, ask for the header when the stream says it moved and four "
           "seconds after they last did, and are sent what changed as the pages are; the operator presses "
           "make the study bundle beside them, on the operator's lane, whose database work is not a viewer's. "
           "Every browser opens at once; `opening` is the first quarter of the "
           "run, and `routes`, `database` and `servers` are counted after it, so the target holds within that "
           "quarter of a burst. `queries_per_minute` counts the stand-in's database work; `in_requests_per_minute` "
           "the part of it done on a request's own thread rather than by a snapshot's producer; `servers` the CPU, "
           "in cores, and the resident memory of the servers' process.")
TARGET = {"p99_seconds": 0.3, "routes": ("overview", "reports-status", "landscape-meta"), "press_seconds": 2.0,
          "cores": 1.0, "database_share": 0.15, "opening_seconds": 2.0, "opening": ("page", "access")}


CONTROL = threading.local()
ANSWERED = (200, 202, deltas.STATUS, 304)


def _percentile(values: list[float], share: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int(share * len(ordered)))], 3)


class Ledger:
    def __init__(self, timings: dict, batches: int):
        self.timings, self.batches = dict(timings), int(batches)
        self.lock = threading.Lock()
        self.queries: list[float] = []
        self.asked: list[float] = []
        self.connections = 0
        self.open = 0
        self.most_open = 0
        self.overviews = 0

    def query(self, seconds: float | None = None) -> None:
        now = time.monotonic()
        with self.lock:
            self.queries.append(now)
            if not threading.current_thread().name.startswith("gsd-") and not getattr(CONTROL, "on", False):
                self.asked.append(now)
        time.sleep(self.timings["query_seconds"] if seconds is None else seconds)

    def opened(self) -> None:
        time.sleep(self.timings["connect_seconds"])
        with self.lock:
            self.connections += 1
            self.open += 1
            self.most_open = max(self.most_open, self.open)

    def closed(self) -> None:
        with self.lock:
            self.open -= 1

    def since(self, start: float, end: float = float("inf")) -> tuple[int, int]:
        with self.lock:
            return (sum(1 for at in self.queries if start <= at < end),
                    sum(1 for at in self.asked if start <= at < end))


def stand_in(ledger: Ledger):
    timings, batches = ledger.timings, ledger.batches

    class Note:
        payload = json.dumps({"table": "jobs", "status": "done"})

    class Raw:
        def __init__(self):
            self.next = time.monotonic() + timings["work_every"]

        def notifies(self, timeout=None, stop_after=None):
            wait, left = float(timeout or 0.0), max(0.0, self.next - time.monotonic())
            time.sleep(min(wait, left) if timings["work_every"] else wait)
            if not timings["work_every"] or left > wait:
                return []
            self.next = time.monotonic() + timings["work_every"]
            return [Note()]

    class Rows:
        def __init__(self, rows):
            self.rows = rows

        def fetchall(self):
            return self.rows

        def fetchone(self):
            return self.rows[0] if self.rows else None

        def __iter__(self):
            return iter(self.rows)

    class Conn:
        def __init__(self):
            self.raw = Raw()

        def execute(self, sql, *_args):
            ledger.query()
            if "campaign_id FROM campaigns" in str(sql):
                return Rows([{"campaign_id": str(i)} for i in range(1, batches + 1)])
            return Rows([])

        def listen_for_work(self):
            return None

    class Repo:
        def __init__(self, _target=None):
            ledger.opened()
            self.conn, self.db_target, self._closed = Conn(), "load-dashboard", False

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            self.close()

        def close(self):
            if not self._closed:
                self._closed = True
                ledger.closed()

        def get_flag(self, _key, default=""):
            ledger.query()
            return default

        def campaign(self, campaign_id):
            ledger.query()
            return {"campaign_id": str(campaign_id), "status": "active", "spec": {}}

        def active_campaigns(self):
            ledger.query()
            return [{"campaign_id": str(i), "spec": {}} for i in range(1, batches + 1)]

        def all_campaigns(self):
            ledger.query()
            return [{"campaign_id": str(i), "status": "active", "spec": {}} for i in range(1, batches + 1)]

    def overview(_repo, campaign_id):
        started = time.monotonic()
        ledger.query(timings["overview_seconds"])
        with ledger.lock:
            ledger.overviews += 1
        return {"campaign_id": str(campaign_id), "status": "active", "paused": False, "active": [], "proposed": [],
                "rung_distribution": [], "analysis_backlog": 0, "runtime_counts": {}, "analysis_queue": {},
                "dashboard_response": {"build_ms": round((time.monotonic() - started) * 1000.0, 1)}}

    def in_flight(repo, now=None, *, beside=None):
        repo.conn.execute("SELECT campaign_id, kind, COUNT(*) FROM jobs WHERE status='leased'")
        return {"total": 0, "by_campaign": {}, "beside": {}, "reading": "nothing is in flight"}

    def stamp(conn):
        conn.execute("SELECT relname, n_tup_ins FROM pg_stat_user_tables")
        return f"inputs-{int(time.time())}"

    def scan(repo):
        ledger.query(timings["scan_seconds"])
        return {"compute": {}, "work": {}, "queued": {}}

    return SimpleNamespace(Repo=Repo, overview=overview, in_flight=in_flight, stamp=stamp, scan=scan)


def _landscape_run(real_run, timings):
    def run(cmd, *args, **kwargs):
        if any("landscape_worker" in str(part) for part in cmd):
            time.sleep(timings["landscape_seconds"])
            os.utime(Path(cmd[cmd.index("--output") + 1]))
            return subprocess.CompletedProcess(cmd, 0, "", "")
        if any("study_scope" in str(part) for part in cmd):
            time.sleep(0.2)
            return subprocess.CompletedProcess(cmd, 0, b"", b"")
        return real_run(cmd, *args, **kwargs)
    return run


def _seed_files(work: Path, batches: int, study_scope) -> Path:
    cache = work / "tmp" / "dashboard-cache"
    cache.mkdir(parents=True, exist_ok=True)
    revisions = []
    for i in range(1, batches + 1):
        (cache / f"landscape-{i}.json").write_text(json.dumps({"campaign_id": str(i), "revision": f"r{i}",
                                                               "dimension_points": [], "top_candidates": [],
                                                               "counts": {}}))
        (cache / f"landscape-{i}.meta.json").write_text(json.dumps({"campaign_id": str(i), "revision": f"r{i}",
                                                                    "inputs": "never"}))
        revisions.append(f"r{i}")
    wanted = study_scope.revision_of(revisions)
    (cache / "landscape-study.json").write_text(json.dumps({"campaign_id": "study", "revision": wanted,
                                                            "dimension_points": []}))
    (cache / "landscape-study.meta.json").write_text(json.dumps({"campaign_id": "study", "revision": wanted}))
    reports = work / "reports" / "live_campaign_1"
    (reports / "reports").mkdir(parents=True, exist_ok=True)
    (reports / "catalog.json").write_text(json.dumps({"reports": [{"code": "R1", "number": 1}]}))
    return reports


def serve(work: Path, ledger: Ledger, *, slots: int = 4, api_threads: int = 16):
    os.environ["GSD_DASHBOARD_DB_CONCURRENCY"] = str(slots)
    from graph_scale_dynamics.domain.version import runtime_fingerprint
    os.environ.setdefault("GSD_RUNTIME_FINGERPRINT", runtime_fingerprint())
    from graph_scale_dynamics.operations import campaign_control, quiet_report
    from graph_scale_dynamics.services.api import campaign_manager, dashboard_workers, landscape_inputs
    from graph_scale_dynamics.services.api import main as api_main
    from graph_scale_dynamics.services.api import readings_route, study_scope
    from graph_scale_dynamics.services.web import main as web_main
    fake = stand_in(ledger)
    batches = ledger.batches
    api_main.Repo = readings_route.Repo = fake.Repo
    api_main.build_fast_overview = fake.overview
    api_main.host_snapshot = lambda: {}
    api_main.choose_volatile_dir = lambda **_kwargs: {"path": None}
    quiet_report.work_in_flight = fake.in_flight
    quiet_report.in_progress = lambda repo: False
    quiet_report.holding = lambda repo: None
    quiet_report.ensure_runner = lambda *args, **kwargs: False
    quiet_report.request = lambda repo, campaign_id, action="start", **kwargs: (
        {"accepted": True, "campaign_id": campaign_id}, 200)
    campaign_control.reporting_focus = lambda repo: (repo.get_flag("reporting_focus"), "1")[1]
    dashboard_workers.budgeted_of = lambda repo: SimpleNamespace(
        live_population=lambda include_controls=True: [str(i) for i in range(1, batches + 1)])
    landscape_inputs.stamp = fake.stamp
    readings_route.names = lambda repo: {"laws": {}, "codes": {}}
    campaign_manager._slow_scan = fake.scan
    import graph_scale_dynamics.db.repo as repo_module
    repo_module.Repo = fake.Repo
    subprocess.run = _landscape_run(subprocess.run, ledger.timings)
    reports = _seed_files(work, batches, study_scope)
    handler = api_main.build_handler(
        "folder", str(work / "blobs"), TOKEN, 0, snapshot_tmp=work / "tmp", calibration_root=work / "calibration",
        repository_root=work, internal_token=INTERNAL, report_root=reports, report_campaign_id="1")
    posted = handler.do_POST

    def do_POST(self):
        CONTROL.on = True
        try:
            return posted(self)
        finally:
            CONTROL.on = False

    handler.do_POST = do_POST
    api = api_main.BoundedThreadingHTTPServer(("127.0.0.1", 0), handler, max_request_threads=api_threads)
    web = web_main.BoundedThreadingHTTPServer(("127.0.0.1", 0), web_main.build_handler(
        api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(),
        base_path="", report_root=reports))
    for server in (api, web):
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True).start()
    return SimpleNamespace(api=api, web=web, port=web.server_address[1], handler=handler)


class Run:
    def __init__(self, port: int, seconds: float):
        self.port, self.seconds = port, float(seconds)
        self.started = time.monotonic()
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.rows: list[dict] = []

    def note(self, **row) -> None:
        with self.lock:
            self.rows.append(dict(row, t=round(time.monotonic() - self.started, 3)))


class Browser:
    def __init__(self, run: Run, name: str):
        self.run, self.name = run, name
        self.free = threading.BoundedSemaphore(PER_HOST)
        self.idle: list = []
        self.lock = threading.Lock()

    def _connection(self, fresh: bool = False):
        with self.lock:
            if self.idle and not fresh:
                return self.idle.pop(), True
        return http.client.HTTPConnection("127.0.0.1", self.run.port, timeout=60), False

    def ask(self, route: str, path: str, *, method: str = "GET", body: dict | None = None, admin: bool = False,
            seen: dict | None = None):
        asked = time.monotonic()
        if not self.free.acquire(timeout=60):
            self.run.note(route=route, status=0, seconds=None, error="no connection of the browser free in 60 s")
            return None, None
        try:
            for attempt in (0, 1):
                conn, reused = self._connection(fresh=attempt > 0)
                headers = {"Host": f"127.0.0.1:{self.run.port}"}
                if admin:
                    headers["X-GSD-Admin-Token"] = TOKEN
                if seen is not None:
                    headers |= {deltas.ASKED: deltas.MANNER, **({"If-None-Match": seen[path]} if path in seen else {})}
                sent = None
                if body is not None:
                    sent, headers["Content-Type"] = json.dumps(body), "application/json"
                try:
                    conn.request(method, path, body=sent, headers=headers)
                    answer = conn.getresponse()
                    data = answer.read()
                except (http.client.RemoteDisconnected, ConnectionResetError, BrokenPipeError) as exc:
                    conn.close()
                    if reused and attempt == 0:
                        continue
                    self.run.note(route=route, status=0, seconds=time.monotonic() - asked, error=type(exc).__name__)
                    return None, None
                except OSError as exc:
                    conn.close()
                    self.run.note(route=route, status=0, seconds=time.monotonic() - asked, error=type(exc).__name__)
                    return None, None
                if (answer.getheader("Connection") or "").lower() == "close":
                    conn.close()
                else:
                    with self.lock:
                        self.idle.append(conn)
                error = None
                if seen is not None and answer.getheader("ETag"):
                    seen[path] = answer.getheader("ETag")
                if answer.status >= 400:
                    try:
                        error = json.loads(data or b"{}").get("error")
                    except (ValueError, AttributeError):
                        error = data[:80].decode("utf-8", "replace")
                self.run.note(route=route, status=answer.status, seconds=time.monotonic() - asked, error=error)
                return answer.status, data
            return None, None
        finally:
            self.free.release()

    def follow(self, tabs: list) -> None:
        while not self.run.stop.is_set():
            if not self.free.acquire(timeout=5):
                continue
            conn = http.client.HTTPConnection("127.0.0.1", self.run.port, timeout=60)
            try:
                conn.request("GET", "/api/events", headers={"Host": f"127.0.0.1:{self.run.port}"})
                answer = conn.getresponse()
                self.run.note(route="events", status=answer.status, seconds=None,
                              error=None if answer.status == 200 else "refused")
                while answer.status == 200 and not self.run.stop.is_set():
                    line = answer.fp.readline()
                    if not line:
                        break
                    if line.startswith(b"event: work"):
                        self.run.note(route="work heard", status=200, seconds=None, error=None)
                    elif line.startswith(b"data: ") and b'"overview:' in line:
                        for tab in tabs:
                            tab.told.set()
            except OSError:
                pass
            finally:
                conn.close()
                self.free.release()
            self.run.stop.wait(5.0)


class Tab:
    def __init__(self, browser: Browser, hidden: bool):
        self.browser, self.hidden = browser, hidden
        self.told, self.seen = threading.Event(), {}

    def ask(self, route: str, path: str) -> None:
        self.browser.ask(route, path, seen=self.seen)

    def header(self) -> None:
        while not self.browser.run.stop.is_set():
            self.told.wait(HEADER_RESTS_SECONDS)
            self.told.clear()
            if self.browser.run.stop.wait(random.uniform(0.0, PAGE_SECONDS)):
                return
            if not self.hidden:
                self.ask("overview", "/api/overview/study")

    def every(self, seconds: float, work) -> None:
        while not self.browser.run.stop.wait(seconds * random.uniform(0.9, 1.1)):
            if not self.hidden:
                work()

    def reports(self) -> None:
        self.ask("catalog", "/reports/catalog.json")
        self.ask("reports-status", "/api/reports/status/1")
        self.ask("reports-study", "/api/reports/study")

    def start(self) -> None:
        for path in ("/", "/assets/system.js", "/assets/app.js"):
            self.browser.ask("page", path)
        self.browser.ask("access", "/api/access")
        threading.Thread(target=self.header, daemon=True).start()
        for seconds, work in ((4.0, lambda: self.ask("landscape-meta", "/api/landscape/study?meta=1")), (4.0, self.reports),
                              (30.0, lambda: self.ask("access", "/api/access"))):
            threading.Thread(target=self.every, args=(seconds, work), daemon=True).start()


def press(browser: Browser, every: float) -> None:
    while every > 0 and not browser.run.stop.wait(every):
        browser.ask("make-bundle", "/api/reports/trigger", method="POST", admin=True,
                    body={"campaign_id": "1", "action": "start"})


def summary(rows: list[dict], start: float, end: float = float("inf")) -> dict:
    routes: dict = defaultdict(list)
    for row in rows:
        if start <= row["t"] < end:
            routes[row["route"]].append(row)
    out = {}
    for route, found in sorted(routes.items()):
        seconds = [row["seconds"] for row in found if row["seconds"] is not None]
        errors: dict = defaultdict(int)
        for row in found:
            if row["status"] not in ANSWERED:
                errors[f"{row['status']} {row['error']}"[:80]] += 1
        out[route] = {"asked": len(found), "answered": sum(1 for row in found if row["status"] in ANSWERED),
                      "p50_s": _percentile(seconds, 0.5), "p99_s": _percentile(seconds, 0.99),
                      "max_s": _percentile(seconds, 1.0), "errors": dict(errors)}
    return out


def _keep_ledger(ledger: Ledger, place: Path, stop: threading.Event) -> None:
    target = place / "ledger.json"
    while True:
        with ledger.lock:
            said = {"queries": list(ledger.queries), "asked": list(ledger.asked), "connections": ledger.connections,
                    "most_open": ledger.most_open, "overviews": ledger.overviews}
        staged = target.with_suffix(".tmp")
        staged.write_text(json.dumps(said), encoding="utf-8")
        staged.replace(target)
        if stop.wait(0.5):
            return


def serve_apart(place: Path, timings: dict, batches: int) -> int:
    ledger = Ledger(timings, batches)
    served = serve(place, ledger)
    stop = threading.Event()
    keeper = threading.Thread(target=_keep_ledger, args=(ledger, place, stop), daemon=True)
    keeper.start()
    print(f"ready {served.port}", flush=True)
    sys.stdin.read()
    stop.set()
    keeper.join(5)
    return 0


def _start_servers(place: Path, timings: dict, batches: int) -> tuple[subprocess.Popen, int]:
    child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--serve", str(place),
                              "--batches", str(batches), "--timings", json.dumps(timings)],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    line = child.stdout.readline().split()
    if len(line) != 2 or line[0] != "ready":
        child.kill()
        raise RuntimeError("the dashboard's servers did not start")
    return child, int(line[1])


def measure(*, viewers: int, tabs: int, seconds: float, hidden: int = 0, press_every: float = 8.0,
            batches: int = 5, timings: dict | None = None, work: Path | None = None) -> dict:
    timings = {**TIMINGS, **(timings or {})}
    place = Path(work) if work is not None else Path(tempfile.mkdtemp(prefix="gsd-load-"))
    child, port = _start_servers(place, timings, batches)
    run = Run(port, seconds)
    try:
        for b in range(int(viewers)):
            browser = Browser(run, f"b{b}")
            opened = [Tab(browser, hidden=t >= int(tabs) - int(hidden)) for t in range(int(tabs))]
            for tab in opened:
                threading.Thread(target=tab.start, daemon=True).start()
            threading.Thread(target=browser.follow, args=(opened,), daemon=True).start()
        operator = Browser(run, "operator")
        threading.Thread(target=press, args=(operator, press_every), daemon=True).start()
        warm = seconds / 4.0
        time.sleep(warm)
        counted_from = time.monotonic()
        cpu_from, memory_from = cpu_seconds(child.pid), resident_bytes(child.pid)
        time.sleep(seconds - warm)
        counted_to = time.monotonic()
        cpu_to, memory_to = cpu_seconds(child.pid), resident_bytes(child.pid)
        status, data = operator.ask("capacity", "/api/capacity", admin=True)
        run.stop.set()
        time.sleep(1.0)
    finally:
        child.stdin.close()
        try:
            child.wait(10)
        except subprocess.TimeoutExpired:
            child.kill()
    kept = json.loads((place / "ledger.json").read_text(encoding="utf-8"))
    queries = sum(1 for at in kept["queries"] if counted_from <= at < counted_to)
    asked = sum(1 for at in kept["asked"] if counted_from <= at < counted_to)
    minutes = max(1e-9, counted_to - counted_from) / 60.0
    return {"contract": CONTRACT, "reading": READING, "viewers": int(viewers), "tabs": int(tabs),
            "hidden_tabs": int(hidden), "seconds": float(seconds), "timings": timings, "batches": batches,
            "opening": summary(run.rows, 0.0, warm), "routes": summary(run.rows, warm, counted_to - run.started),
            "database": {"queries_per_minute": round(queries / minutes, 1),
                         "in_requests_per_minute": round(asked / minutes, 1),
                         "connections_opened": kept["connections"], "most_open": kept["most_open"],
                         "overviews_built": kept["overviews"]},
            "servers": {"cpu_cores": (None if cpu_from is None or cpu_to is None
                                      else round((cpu_to - cpu_from) / max(1e-9, counted_to - counted_from), 3)),
                        "rss_mb_from": megabytes(memory_from), "rss_mb_to": megabytes(memory_to)},
            "capacity": json.loads(data) if status == 200 else None}


def _lost_or_failed(said: dict) -> dict:
    codes = {error: int(error.split(" ", 1)[0]) if error.split(" ", 1)[0].isdigit() else 0
             for error in said["errors"]}
    return {error: count for error, count in said["errors"].items() if codes[error] == 0 or codes[error] >= 500}


def judge(found: dict, *, alone: dict | None = None, target: dict | None = None) -> list[str]:
    target = {**TARGET, **(target or {})}
    misses = []
    for route in target["routes"]:
        said = found["routes"].get(route)
        if not said or not said["asked"]:
            misses.append(f"{route}: never asked")
        elif said["p99_s"] is None or said["p99_s"] > target["p99_seconds"]:
            misses.append(f"{route}: p99 {said['p99_s']} s above {target['p99_seconds']} s")
    for route in target["opening"]:
        said = (found.get("opening") or {}).get(route)
        if said and said["p99_s"] is not None and said["p99_s"] > target["opening_seconds"]:
            misses.append(f"opening {route}: p99 {said['p99_s']} s above {target['opening_seconds']} s")
    for part in ("opening", "routes"):
        for route, said in sorted((found.get(part) or {}).items()):
            failed = _lost_or_failed(said)
            if failed:
                misses.append(f"{part} {route}: {failed}")
    pressed = found["routes"].get("make-bundle")
    if pressed and pressed["asked"] and (pressed["answered"] < pressed["asked"]
                                         or (pressed["max_s"] or 0.0) > target["press_seconds"]):
        misses.append(f"the press: {pressed['answered']} of {pressed['asked']} answered, slowest {pressed['max_s']} s")
    cores = (found.get("servers") or {}).get("cpu_cores")
    if cores is not None and cores > target["cores"]:
        misses.append(f"the servers used {cores} cores, above {target['cores']}")
    if found["database"]["in_requests_per_minute"]:
        misses.append(f"a viewer's request read the database: {found['database']['in_requests_per_minute']} a minute")
    if alone is not None:
        most = alone["database"]["queries_per_minute"] * (1.0 + target["database_share"])
        if found["database"]["queries_per_minute"] > most:
            misses.append(f"the database work grew with the viewers: {found['database']['queries_per_minute']} a "
                          f"minute against {alone['database']['queries_per_minute']} for {alone['viewers']}")
    return misses


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/load_dashboard.py: see docs/TOOLS.md")
    parser.add_argument("--viewers", type=int, default=10)
    parser.add_argument("--tabs", type=int, default=3)
    parser.add_argument("--hidden", type=int, default=0, help="tabs of each browser left hidden")
    parser.add_argument("--seconds", type=float, default=60.0)
    parser.add_argument("--press-every", type=float, default=8.0)
    parser.add_argument("--batches", type=int, default=5)
    parser.add_argument("--scan-seconds", type=float, default=TIMINGS["scan_seconds"])
    parser.add_argument("--overview-seconds", type=float, default=TIMINGS["overview_seconds"])
    parser.add_argument("--out", default=None)
    parser.add_argument("--judge", action="store_true", help="exit 1 and say each miss of the target")
    parser.add_argument("--serve", default=None, help=argparse.SUPPRESS)
    parser.add_argument("--timings", default=None, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.serve:
        return serve_apart(Path(args.serve), {**TIMINGS, **json.loads(args.timings or "{}")}, args.batches)
    found = measure(viewers=args.viewers, tabs=args.tabs, seconds=args.seconds, hidden=args.hidden,
                    press_every=args.press_every, batches=args.batches,
                    timings={"scan_seconds": args.scan_seconds, "overview_seconds": args.overview_seconds})
    text = json.dumps(found, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    if args.judge:
        misses = judge(found)
        for miss in misses:
            print(f"miss: {miss}", file=sys.stderr)
        return 1 if misses else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
