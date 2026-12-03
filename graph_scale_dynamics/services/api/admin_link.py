from __future__ import annotations

import os
import secrets
import threading
import time
from pathlib import Path

from graph_scale_dynamics.observability.console import iso_utc_now

CONTRACT = "gsd-admin-link-1"
SAY_EVERY_SECONDS = 60.0
STATES = ("current", "stale", "none")
ADMIN_RULE = ("the admin token (the admin link's #admin=...), or the folder's passphrase (?snek=... in any page's "
              "address, kept in its file .admin-passphrase), from any device, through the dashboard")
PASSPHRASE_FILE = ".admin-passphrase"
PASSPHRASE_ENV = "GSD_DASHBOARD_ADMIN_PASSPHRASE_FILE"
PASSPHRASE_LEAST = 4
STALE_HINT = ("this page's admin link is not this run's: every start makes a new one; open the link the run made "
              "(var/run/dashboard-admin)")


def _said(line: str) -> None:
    print(line, flush=True)


def _same(supplied: str, held: str) -> bool:
    return bool(supplied and held) and secrets.compare_digest(supplied.encode("utf-8", "surrogatepass"),
                                                              held.encode("utf-8", "surrogatepass"))


class Passphrase:
    def __init__(self, path: str | Path | None):
        self.path = Path(path) if path else None
        self._seen: tuple | None = None
        self._value = ""

    def value(self) -> str:
        if self.path is None:
            return ""
        try:
            stat = self.path.stat()
        except OSError:
            self._seen, self._value = None, ""
            return ""
        seen = (stat.st_mtime_ns, stat.st_size)
        if seen != self._seen:
            try:
                first = (self.path.read_text(encoding="utf-8").splitlines() or [""])[0].strip()
            except (OSError, UnicodeDecodeError):
                first = ""
            self._seen, self._value = seen, first if len(first) >= PASSPHRASE_LEAST else ""
        return self._value


def passphrase_from_environment() -> Passphrase:
    from graph_scale_dynamics import PROJECT_ROOT
    return Passphrase(os.environ.get(PASSPHRASE_ENV, "").strip() or Path(PROJECT_ROOT) / PASSPHRASE_FILE)


class AdminLink:
    def __init__(self, token: str, *, say=None, clock=time.monotonic, minted_utc: str | None = None,
                 passphrase: Passphrase | None = None):
        self._token = token or ""
        self._passphrase = passphrase or Passphrase(None)
        self.minted_utc = minted_utc or iso_utc_now()
        self._say = say or _said
        self._clock = clock
        self._lock = threading.Lock()
        self._refused = {"stale": 0, "none": 0}
        self._unsaid = {"stale": 0, "none": 0}
        self._said_at: float | None = None

    def matches(self, supplied: str) -> bool:
        if not supplied:
            return False
        return _same(supplied, self._token) or _same(supplied, self._passphrase.value())

    def state(self, supplied: str) -> str:
        if not supplied:
            return "none"
        return "current" if self.matches(supplied) else "stale"

    def refused(self, supplied: str, route: str) -> None:
        kind = self.state(supplied)
        if kind == "current":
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
        self._say(f"{iso_utc_now()} [api] admin: refused {stale + none} write(s) since the last such line: {stale} "
                  f"with an admin link that is not this run's (this run's was made {self.minted_utc}), {none} with "
                  f"none; the last on {route}")

    def accepted(self, route: str, action: str | None = None) -> None:
        self._say(f"{iso_utc_now()} [api] admin: {route}{' ' + action if action else ''} accepted, with this run's "
                  f"admin link (made {self.minted_utc})")

    def payload(self, supplied: str, *, loopback: bool) -> dict:
        state = self.state(supplied)
        with self._lock:
            refused = dict(self._refused)
        return {"contract": CONTRACT, "link": state, "admin": bool(loopback and state == "current"),
                "minted_utc": self.minted_utc, "refused": refused}

    def access(self, supplied: str, *, loopback: bool) -> dict:
        payload = self.payload(supplied, loopback=loopback)
        return dict(payload, local_admin=payload["admin"], admin_rule=ADMIN_RULE, can_pause=payload["admin"])

    def refusal(self, supplied: str, said: str) -> dict:
        return {"error": said, "hint": STALE_HINT} if self.state(supplied) == "stale" else {"error": said}
