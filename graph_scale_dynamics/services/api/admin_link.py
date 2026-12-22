from __future__ import annotations

import os
import secrets
import threading
import time
from pathlib import Path
from typing import NamedTuple

from graph_scale_dynamics.infrastructure.request_policy import WRONG_TOKEN_WAIT_SECONDS
from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.observability.console import iso_utc_now

CONTRACT = "gsd-admin-link-2"
SAY_EVERY_SECONDS = 60.0
CURRENT, STALE, NONE, BUSY = "current", "stale", "none", "busy"
STATES = (CURRENT, STALE, NONE, BUSY)
BY_LINK, BY_PASSPHRASE = "link", "passphrase"
ADMIN_RULE = ("the admin token (the admin link's #admin=..., which the browser keeps once this run has accepted it), "
              "or the passphrase (#snek=... after any page's address, which the browser never sends, kept for that "
              "tab; ?snek=... still taken, which the first request carries to the server; the first line of the file "
              ".admin-passphrase in this folder or the nearest folder above it), from any device, through the "
              "dashboard")
PASSPHRASE_FILE = ".admin-passphrase"
PASSPHRASE_ENV = "GSD_DASHBOARD_ADMIN_PASSPHRASE_FILE"
PASSPHRASE_LEAST = 4
STALE_HINT = ("this page's admin link is not this run's: every start makes a new one; open the link the run made "
              "(var/run/dashboard-admin)")
BUSY_HINT = (f"a wrong token is held for {WRONG_TOKEN_WAIT_SECONDS:g} second(s), and only this run's admin link is "
             f"judged meanwhile: try again")
WAIT_RULE = (f"a token that is neither this run's admin link nor the passphrase is answered after "
             f"{WRONG_TOKEN_WAIT_SECONDS:g} second(s), one at a time: while one waits, no other but this run's admin "
             f"link is judged at all, so guesses come one a wait from everywhere together; nobody is locked out and "
             f"no address is kept")


class Judged(NamedTuple):
    state: str
    by: str | None = None


def _said(line: str) -> None:
    print(line, flush=True)


def _same(supplied: str, held: str) -> bool:
    return bool(supplied and held) and secrets.compare_digest(supplied.encode("utf-8", "surrogatepass"),
                                                              held.encode("utf-8", "surrogatepass"))


def _first_line(path: Path) -> str:
    try:
        first = (path.read_text(encoding="utf-8").splitlines() or [""])[0].strip()
    except (OSError, UnicodeDecodeError):
        return ""
    return first if len(first) >= PASSPHRASE_LEAST else ""


class Passphrase:
    def __init__(self, path: str | Path | None, *, above: tuple[Path, ...] | list[Path] = (), owner=os.getuid):
        self.path = Path(path) if path else None
        self.above = tuple(Path(each) for each in above)
        self._owner = owner
        self._seen: tuple | None = None
        self._value = ""

    def found(self) -> tuple[Path | None, tuple | None, list[str]]:
        passed_over = []
        own = [(self.path, True)] if self.path is not None else []
        for path, is_own in own + [(each, False) for each in self.above]:
            try:
                stat = path.stat()
            except OSError:
                continue
            if not is_own and stat.st_uid != self._owner():
                passed_over.append(str(path))
                continue
            return path, (str(path), stat.st_mtime_ns, stat.st_size), passed_over
        return None, None, passed_over

    def value(self) -> str:
        path, seen, _passed_over = self.found()
        if path is None:
            self._seen, self._value = None, ""
            return ""
        if seen != self._seen:
            self._seen, self._value = seen, _first_line(path)
        return self._value

    def where(self) -> dict:
        path, _seen, passed_over = self.found()
        in_force = bool(self.value())
        if path is None:
            said = f"no {PASSPHRASE_FILE} in this folder or above it"
        elif not in_force:
            said = f"{path} holds no line of {PASSPHRASE_LEAST} characters or more, so no passphrase is in force"
        else:
            said = f"in force, from {path}" + ("" if path == self.path else ", a folder above this one")
        if passed_over:
            said += f"; not taken, another user's file: {', '.join(passed_over)}"
        return {"in_force": in_force, "file": None if path is None else str(path),
                "own_folder": path is not None and path == self.path, "passed_over": passed_over, "said": said}


def files_above(folder: str | Path) -> tuple[Path, ...]:
    return tuple(parent / PASSPHRASE_FILE for parent in Path(folder).resolve().parents)


def passphrase_from_environment() -> Passphrase:
    from graph_scale_dynamics import PROJECT_ROOT
    named = os.environ.get(PASSPHRASE_ENV, "").strip()
    if named:
        return Passphrase(named)
    return Passphrase(Path(PROJECT_ROOT) / PASSPHRASE_FILE, above=files_above(PROJECT_ROOT))


class AdminLink:
    def __init__(self, token: str, *, say=None, clock=time.monotonic, minted_utc: str | None = None,
                 passphrase: Passphrase | None = None, wait=time.sleep):
        self._token = token or ""
        self._passphrase = passphrase or Passphrase(None)
        self.minted_utc = minted_utc or iso_utc_now()
        self._say = say or _said
        self._clock = clock
        self._wait = wait
        self._lock = threading.Lock()
        self._judging = threading.Lock()
        self._held = False
        self._refused = {"stale": 0, "none": 0}
        self._unsaid = {"stale": 0, "none": 0}
        self._guesses = {"wrong": 0, "not_judged": 0}
        self._said_at: float | None = None
        self._guesses_said_at: float | None = None

    def read(self, supplied: str) -> Judged:
        if not supplied:
            return Judged(NONE)
        if _same(supplied, self._token):
            return Judged(CURRENT, BY_LINK)
        if _same(supplied, self._passphrase.value()):
            return Judged(CURRENT, BY_PASSPHRASE)
        return Judged(STALE)

    def judge(self, supplied: str) -> Judged:
        if not supplied:
            return Judged(NONE)
        if _same(supplied, self._token):
            return Judged(CURRENT, BY_LINK)
        with self._judging:
            if self._held:
                self._guesses["not_judged"] += 1
                return Judged(BUSY)
            if _same(supplied, self._passphrase.value()):
                return Judged(CURRENT, BY_PASSPHRASE)
            self._held = True
            self._guesses["wrong"] += 1
        try:
            self._wait(WRONG_TOKEN_WAIT_SECONDS)
        finally:
            with self._judging:
                self._held = False
        self._say_guesses()
        return Judged(STALE)

    def _of(self, given: str | Judged) -> Judged:
        return given if isinstance(given, Judged) else self.read(given)

    def matches(self, supplied: str) -> bool:
        return self.read(supplied).state == CURRENT

    def state(self, supplied: str) -> str:
        return self.read(supplied).state

    def _say_guesses(self) -> None:
        with self._lock:
            now = self._clock()
            if self._guesses_said_at is not None and now - self._guesses_said_at < SAY_EVERY_SECONDS:
                return
            self._guesses_said_at = now
            wrong, not_judged = self._guesses["wrong"], self._guesses["not_judged"]
        self._say(f"{clock.line_stamp()} [api] admin: {wrong} wrong token(s) since this run began, each answered after "
                  f"{WRONG_TOKEN_WAIT_SECONDS:g} s; {not_judged} not judged while one waited")

    def refused(self, given: str | Judged, route: str) -> None:
        kind = self._of(given).state
        if kind not in self._refused:
            return
        with self._lock:
            self._refused[kind] += 1
            self._unsaid[kind] += 1
            now = self._clock()
            if self._said_at is not None and now - self._said_at < SAY_EVERY_SECONDS:
                return
            stale, none = self._unsaid["stale"], self._unsaid["none"]
            self._unsaid = {"stale": 0, "none": 0}
            self._said_at = now
        self._say(f"{clock.line_stamp()} [api] admin: refused {stale + none} write(s) since the last such line: {stale} "
                  f"with an admin link that is not this run's (this run's was made {self.minted_utc}), {none} with "
                  f"none; the last on {route}")

    def accepted(self, route: str, action: str | None = None) -> None:
        self._say(f"{clock.line_stamp()} [api] admin: {route}{' ' + action if action else ''} accepted, with this run's "
                  f"admin link (made {self.minted_utc})")

    def payload(self, given: str | Judged, *, loopback: bool) -> dict:
        judged = self._of(given)
        with self._lock:
            refused = dict(self._refused)
            guesses = dict(self._guesses, wait_seconds=WRONG_TOKEN_WAIT_SECONDS, rule=WAIT_RULE)
        admin = bool(loopback and judged.state == CURRENT)
        return {"contract": CONTRACT, "link": judged.state, "by": judged.by, "admin": admin,
                "minted_utc": self.minted_utc, "refused": refused, "guesses": guesses,
                **({"passphrase": self._passphrase.where()} if admin else {})}

    def access(self, given: str | Judged, *, loopback: bool) -> dict:
        payload = self.payload(given, loopback=loopback)
        return dict(payload, local_admin=payload["admin"], admin_rule=ADMIN_RULE, can_pause=payload["admin"])

    def refusal(self, given: str | Judged, said: str) -> dict:
        kind = self._of(given).state
        if kind == STALE:
            return {"error": said, "hint": STALE_HINT}
        if kind == BUSY:
            return {"error": said, "hint": BUSY_HINT, "retryable": True}
        return {"error": said}
