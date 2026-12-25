from __future__ import annotations

import http.client
import json
import os
import re
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import imageio_ffmpeg
import psutil
import pytest

from graph_scale_dynamics.infrastructure import film_parts
from graph_scale_dynamics.operations import films, law_code, small_videos
from graph_scale_dynamics.services.api import focus_route
from graph_scale_dynamics.services.web import main as web

ROOT = Path(__file__).resolve().parents[2]
LAW = "a1" * 32
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CELLS = [("empty", 1), ("empty", 2), ("square", 1)]
node = shutil.which("node")


def _name(start: str, seed: int) -> str:
    return f"C0_{law_code.short(LAW)}_N64_{start}_seed{seed}.mp4"


def _filmed(path: Path, *, size="1080x1350", seconds=3) -> Path:
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate=30:duration={seconds}", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(path)], check=True, timeout=120)
    return path


def _told(path: Path) -> tuple[int, int, int]:
    said = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True, timeout=120).stderr
    wide, high = re.search(r"Video: .*? (\d{2,4})x(\d{2,4})\b", said).groups()
    return int(wide), int(high), int(re.findall(r"frame=\s*(\d+)", said)[-1])


@pytest.fixture(scope="module")
def filmed(tmp_path_factory):
    return _filmed(tmp_path_factory.mktemp("filmed") / "film.mp4")


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(small_videos, "_ASKED", {})
    monkeypatch.setattr(small_videos, "_REFUSED", set())
    monkeypatch.setattr(small_videos, "_CALLED", threading.Event())
    (tmp_path / "video").mkdir()
    (tmp_path / "var").mkdir()
    return tmp_path


def _held(folder: Path) -> list[str]:
    place = small_videos.folder_of(folder / "var")
    return sorted(path.name for path in place.iterdir()) if place.is_dir() else []


def _all_made(folder: Path) -> int:
    return next((made for made in range(10) if small_videos.one(folder / "var", folder / "video", threading.Event()) is None), 10)


def test_it_has_every_frame_is_narrower_and_begins_with_what_a_player_reads_first(folder, filmed):
    film = Path(shutil.copy(filmed, folder / "video" / _name("empty", 1)))
    assert small_videos.standing(folder / "var", film)["state"] == small_videos.COMING
    assert _all_made(folder) == 1
    found = small_videos.standing(folder / "var", film)
    assert found["state"] == small_videos.READY and _told(film) == (1080, 1350, 90) and _told(found["film"]) == (small_videos.WIDTH, 540, 90)
    assert found["film"].stat().st_size * 3 < film.stat().st_size and _told(found["picture"])[:2] == (small_videos.WIDTH, 540)
    begins = found["film"].read_bytes()
    assert 0 < begins.index(b"moov") < begins.index(b"mdat")


def test_a_busy_film_stays_under_what_a_phone_s_line_carries(folder):
    film = folder / "video" / "busy.mp4"
    subprocess.run([FFMPEG, "-v", "error", "-f", "lavfi", "-i", "nullsrc=size=540x676:rate=30:duration=12,geq=random(1)*255:128:128", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30", "-pix_fmt", "yuv420p", str(film)], check=True, timeout=240)
    assert _all_made(folder) == 1
    a_second = small_videos.standing(folder / "var", film)["film"].stat().st_size * 8 / 12
    assert film.stat().st_size * 8 / 12 > 4e6 and a_second < 1.5 * 1000 * int(small_videos.MOST_A_SECOND[:-1])


def test_the_one_a_phone_asked_for_is_made_first_then_the_newest(folder):
    paths = [_filmed(folder / "video" / f"{name}.mp4", size="64x80", seconds=1) for name in ("oldest", "asked", "newest")]
    for at, path in enumerate(paths):
        os.utime(path, (1000 + at, 1000 + at))
    small_videos.standing(folder / "var", paths[1])
    made = [small_videos.one(folder / "var", folder / "video", threading.Event()) for _ in range(4)]
    assert made == [small_videos.name_of(paths[1]), small_videos.name_of(paths[2]), small_videos.name_of(paths[0]), None]


def _made_now(film: Path) -> int | None:
    for child in psutil.Process().children(recursive=True):
        try:
            if str(film) in child.cmdline() and small_videos.MODULE not in child.cmdline():
                return child.nice()
        except psutil.Error:
            continue
    return None


def _when(told, seconds: float = 60.0):
    until = time.monotonic() + seconds
    while (found := told()) is None and time.monotonic() < until:
        time.sleep(0.01)
    return found


def test_one_a_phone_has_open_is_made_beside_the_runs_and_the_others_give_way_to_it(folder):
    others, wanted, stop = _filmed(folder / "video" / "others.mp4", seconds=40), _filmed(folder / "wanted.mp4", seconds=10), threading.Event()
    keeper = threading.Thread(target=small_videos.keep_ready, args=(lambda: folder / "var", lambda: folder / "video", stop), kwargs={"every": 0.05}, daemon=True)
    keeper.start()
    try:
        behind = _when(lambda: _made_now(others))
        assert small_videos.standing(folder / "var", wanted)["state"] == small_videos.COMING
        beside = _when(lambda: _made_now(wanted))
        assert (behind, beside) == (os.nice(0) + small_videos.NICE, os.nice(0)) and small_videos.NICE >= 5
        assert f"{small_videos.name_of(others)}.mp4" not in _held(folder), "the one under way was let go for it"
        assert _when(lambda: small_videos.standing(folder / "var", wanted)["film"]) and _when(lambda: _made_now(others)) == behind, "and is begun again after it, no refusal"
    finally:
        stop.set()
        keeper.join(10)


def test_a_video_deleted_or_changed_takes_its_small_version_with_it(folder):
    first, second = (_filmed(folder / "video" / f"{name}.mp4", size="64x80", seconds=1) for name in ("first", "second"))
    assert _all_made(folder) == 2 and len(_held(folder)) == 4
    (small_videos.folder_of(folder / "var") / "left.mp4.part").write_bytes(b"left by a stop")
    was = small_videos.name_of(second)
    first.unlink()
    _filmed(second, size="96x120", seconds=1)
    assert _all_made(folder) == 1
    assert _held(folder) == [f"{small_videos.name_of(second)}.jpg", f"{small_videos.name_of(second)}.mp4"] and small_videos.name_of(second) != was
    (folder / "video").rename(folder / "elsewhere")
    small_videos.one(folder / "var", folder / "video", threading.Event())
    assert len(_held(folder)) == 2, "a video/ that is not there at all says nothing of its videos"


def test_a_file_that_is_no_video_is_tried_once_and_a_phone_is_sent_the_file_itself(folder):
    film = folder / "video" / "broken.mp4"
    film.write_bytes(b"no video" * 1000)
    assert _all_made(folder) == 1 and _held(folder) == []
    assert small_videos.standing(folder / "var", film)["state"] == small_videos.REFUSED


def test_a_dashboard_that_closes_waits_for_no_video(folder):
    film, stop = _filmed(folder / "video" / "long.mp4", seconds=20), threading.Event()
    keeper = threading.Thread(target=small_videos.keep_ready, args=(lambda: folder / "var", lambda: folder / "video", stop), kwargs={"every": 0.05}, daemon=True)
    keeper.start()
    until = time.monotonic() + 30
    while f"{small_videos.name_of(film)}.mp4.part" not in _held(folder) and time.monotonic() < until:
        time.sleep(0.02)
    assert f"{small_videos.name_of(film)}.mp4.part" in _held(folder)
    began = time.monotonic()
    stop.set()
    keeper.join(10)
    assert not keeper.is_alive() and time.monotonic() - began < 5 and _held(folder) == [f"{small_videos.name_of(film)}.jpg"]
    assert small_videos.standing(folder / "var", film)["state"] == small_videos.COMING, "one that was stopped is no refusal"


class _Api(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    pages: dict = {}
    asked: list = []
    make_all = staticmethod(lambda: 0)

    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        if url.path == "/api/focus/film":
            self.asked.append((query.get("file", query.get("attempt"))[0], query.get("part", ["film"])[0], query.get("size", ["whole"])[0], self.headers.get("Range")))
            return focus_route.film(self, None, query)
        if url.path == "/api/make-them-all":
            return self._json(self.make_all())
        return self._json(self.pages.get(url.path, {}), 404 if url.path == "/api/events" or url.path.startswith("/api/candidate/") else 200)

    def _json(self, body, code=200):
        sent = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(sent)))
        self.end_headers()
        self.wfile.write(sent)
        return True

    def _send_file(self, path, content_type, code=200, *, download=None):
        body = Path(path).read_bytes()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            self.close_connection = True
        return True

    def log_message(self, *args):
        pass


@pytest.fixture
def served(folder, filmed, monkeypatch):
    names = [_name(*cell) for cell in CELLS]
    for at, name in enumerate(names):
        shutil.copy(filmed, folder / "video" / name)
        os.utime(folder / "video" / name, (2000 + at, 2000 + at))
    cover = folder / "cover.jpg"
    subprocess.run([FFMPEG, "-v", "error", "-i", str(filmed), "-frames:v", "1", "-update", "1", str(cover)], check=True, timeout=60)

    def by_attempt(_repo, attempt, part, *, video=None, blobs=None):
        return (folder / "video" / attempt, "video/mp4", attempt) if part == "film" else (cover, "image/jpeg", "cover.jpg")
    monkeypatch.setattr(films, "served", by_attempt)
    monkeypatch.setattr(focus_route, "video_folder", lambda: folder / "video")
    monkeypatch.setattr(focus_route, "var_folder", lambda: folder / "var")
    monkeypatch.setattr(_Api, "asked", [])
    api = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    api.daemon_threads = True
    server = web.BoundedThreadingHTTPServer(("127.0.0.1", 0), web.build_handler(api_host="127.0.0.1", api_port=api.server_address[1], bind_host="127.0.0.1", allowed_hosts=(), base_path="", reports=None))
    for each in (api, server):
        threading.Thread(target=each.serve_forever, daemon=True).start()
    yield server.server_address[1]
    for each in (server, api):
        each.shutdown()
        each.server_close()


def _asked(port, asked: str | None = None, **query):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    conn.request("GET", f"/api/focus/film?{urlencode(query)}", headers={"Host": "127.0.0.1", **({"Range": asked} if asked else {})})
    response = conn.getresponse()
    body = response.read()
    conn.close()
    return response, body


def test_it_goes_out_in_small_parts_once_it_is_there_and_nobody_else_is_sent_it(served, folder, monkeypatch):
    monkeypatch.setattr(small_videos, "PART_BYTES", 40_000)
    name = _name("empty", 1)
    whole = (folder / "video" / name).read_bytes()
    response, body = _asked(served, "bytes=0-", law=LAW, file=name, size="small")
    assert response.status == 503 and json.loads(body)["retryable"] is True and "being made" in json.loads(body)["error"]
    _response, cover = _asked(served, attempt=name, part="cover", size="small")
    assert cover == (folder / "cover.jpg").read_bytes(), "until then its picture is the one there is"
    assert _all_made(folder) == len(CELLS)
    small = small_videos.standing(folder / "var", folder / "video" / name)
    want, got = small["film"].read_bytes(), b""
    while len(got) < len(want):
        response, body = _asked(served, f"bytes={len(got)}-", law=LAW, file=name, size="small")
        assert response.status == 206 and 0 < len(body) <= small_videos.PART_BYTES and response.getheader("Content-Range") == f"bytes {len(got)}-{len(got) + len(body) - 1}/{len(want)}"
        got += body
    assert got == want and len(want) > small_videos.PART_BYTES
    assert _asked(served, attempt=name, part="film", size="small", asked="bytes=0-9")[1] == want[:10]
    assert _asked(served, attempt=name, part="cover", size="small")[1] == small["picture"].read_bytes()
    assert _asked(served, law=LAW, file=name)[1] == whole and _asked(served, attempt=name, part="cover")[1] == (folder / "cover.jpg").read_bytes()
    assert _asked(served, "bytes=0-", law=LAW, file=name)[1] == whole[:film_parts.PART_BYTES]


def test_one_no_small_version_can_be_made_of_is_sent_as_it_is_and_one_that_is_gone_is_gone(served, folder):
    name = _name("empty", 2)
    (folder / "video" / name).write_bytes(b"no video" * 1000)
    assert _all_made(folder) == len(CELLS)
    response, body = _asked(served, "bytes=0-", law=LAW, file=name, size="small")
    assert response.status == 206 and body == b"no video" * 1000
    (folder / "video" / name).unlink()
    assert _asked(served, "bytes=0-", law=LAW, file=name, size="small")[0].status == 404


def test_the_dashboard_keeps_them_ready(folder, monkeypatch):
    from graph_scale_dynamics.services.api import main as api
    begun = []
    monkeypatch.setattr(small_videos, "keep_ready", lambda *given, **_more: begun.append(given))
    monkeypatch.setattr(api.BoundedThreadingHTTPServer, "serve_forever", lambda self, *_given: time.sleep(0.5))
    monkeypatch.setattr(api, "start_heartbeat_thread", lambda *_given, **_more: None)
    (folder / "var" / "blobs").mkdir()
    api.main(["--db", str(folder / "none.db"), "--blobs", str(folder / "var" / "blobs"), "--port", "0"])
    assert [given[:2] for given in begun] == [(focus_route.var_folder, focus_route.video_folder)] and begun[0][2].is_set(), "and lets go of them when it closes"


def _pages() -> dict:
    kept = [{"file": _name(start, seed), "n": 64, "start": start, "seed": seed, "sweep": None, "bytes": 1000, "attempt": _name(start, seed), "cover": True, "end_said": None} for start, seed in CELLS]
    seeds = [{"n": 64, "start": one["start"], "seed": one["seed"], "job": None, "settled": True, "status": None, "attempt": None, "failed": None, "refused": None, "made": True} for one in kept]
    shown = [{"attempt": one["file"], "law": LAW, "start": one["start"], "n": 64, "seed": one["seed"], "ends": "lowest", "cover": True} for one in kept]
    why = "it is over"
    run = {"contract": "gsd-run-window-2", "job": "job-1", "law": LAW, "name": "C0", "campaign": "3", "spec": {"terms": [], "dynamics": {}}, "n": 64, "start": "empty", "seed": 1, "state": "over", "status": "done", "asked_by": "a press", "asked_utc": "2026-12-24T18:00:00Z",
           "spent": {"before": 600, "since": None}, "presses": {key: {"shown": False, "why": why} for key in ("pause", "go_on", "end")}, "lowest": -4, "saved": None, "not_saved": why, "graph": None, "curves": None, "decisions": None, "engines": None, "videos": {"kept": kept[:1], "films": []}}
    craft = {"base": {"law": LAW, "spec": {"dsl_version": 1, "init": "empty", "terms": [], "dynamics": {"kind": "equilibrium", "beta": 4, "move_mix": {"add": 0.5, "delete": 0.5, "swap": 0}, "sweeps": 250}}}, "operators": [], "scales": ["one"],
             "limits": {"c0": 1000, "power": [-2, 2], "beta": 100}, "sizes": [64], "first": [64], "starts": {"empty": "empty"}, "focus": True, "file": "gsd-hand-fed-1", "join": {"n": 1024, "said": ""},
             "laws": [{"law": LAW, "saved": {}, "asked_utc": "2026-12-24T18:00:00Z", "films": True, "going": False, "runs": [{"n": 64, "start": "empty", "seed": 1, "status": "done", "film": dict(shown[0], status="done", file=kept[0]["file"])}]}]}
    return {"/api/focus/law": {"law": LAW, "focus": True, "stamp": "one", "films": {"contract": films.CONTRACT, "video": "video", "owed": 0, "films": [], "kept": kept, "seeds": seeds}},
            "/api/focus/law-now": {"law": LAW, "stamp": "one", "films": []}, "/api/focus/dex-law": {"law": LAW, "sources": []}, "/api/focus/run": run, "/api/focus/craft": craft, "/api/focus/craft-check": {"problems": [], "law": LAW, "here": True, "floor": None},
            "/api/focus/own-films": {"contract": "gsd-own-films-1", "said": "", "share": 0.125, "shares": [0, 0.125], "at_once": 2, "running": 0, "queued": 0, "made": 3, "count": 1, "refused": 0,
                                     "laws": [{"law": LAW, "n": 64, "links": 7, "starts": ["empty"], "settled": ["empty"], "videos": 3, "on_the_way": 0, "films": shown}]}}


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_on_a_phone_every_page_plays_them_and_on_a_desktop_none_does(served, folder, monkeypatch):
    monkeypatch.setattr(_Api, "pages", _pages())
    seen, making = {}, []

    def make_all() -> int:
        if not making:
            making.append(threading.Thread(target=_all_made, args=(folder,), daemon=True))
            making[0].start()
        return sum(name.endswith(small_videos.FILM) for name in _held(folder))
    monkeypatch.setattr(_Api, "make_all", staticmethod(make_all))
    for screen in ("phone", "desktop"):
        _Api.asked.clear()
        result = subprocess.run([node, str(ROOT / "tests" / "ui" / "phone_videos_check.js"), str(served), LAW, screen, str(len(CELLS))], capture_output=True, text=True, timeout=200)
        if result.stdout.startswith("SKIP"):
            pytest.skip(result.stdout.strip())
        assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]
        seen[screen] = dict(json.loads(result.stdout.strip().splitlines()[-1]), asked=list(_Api.asked))
    phone, desktop = seen["phone"], seen["desktop"]
    assert phone["errors"] == desktop["errors"] == []
    assert phone["playing"] == desktop["playing"] == [1080] * len(CELLS), "until a small version is there a phone plays the video itself"
    assert phone["again"] == desktop["again"] == 0, "none that plays is begun again"
    assert phone["kept"] == desktop["kept"] == len(CELLS), "and goes on with it when the page is drawn again"
    assert phone["button"] == desktop["button"] == ["play", "pause"], "the button changes once, at the press"
    assert phone["made"] == len(CELLS) and phone["then"] == [small_videos.WIDTH] * len(CELLS), "once they are there it plays those"
    assert desktop["then"] == [1080] * len(CELLS) and phone["rested"] == desktop["rested"] == 0
    assert phone["larger"] == {"wide": 1080, "whole_first": False} and desktop["larger"] == {"wide": 1080, "whole_first": True}, "the larger window plays the video itself, on a phone from its first part on"
    assert set(phone["pages"]) == {"law", "run", "dex", "custom"} and all(count > 0 and small == count for count, small in phone["pages"].values()), phone["pages"]
    assert set(desktop["pages"]) == set(phone["pages"]) and all(count > 0 and small == 0 for count, small in desktop["pages"].values()), desktop["pages"]
    assert phone["downloads"] == desktop["downloads"] == [len(CELLS), 0], "a download is the video itself"
    assert {size for _of, _part, size, _range in desktop["asked"]} == {"whole"}
    assert all(asked is not None for _of, part, _size, asked in phone["asked"] if part == "film"), "a phone asks for no video whole"
