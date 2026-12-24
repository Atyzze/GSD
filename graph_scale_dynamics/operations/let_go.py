from __future__ import annotations

import os
import signal
import socket
import threading
import time
from contextlib import contextmanager

STOPS = (signal.SIGTERM, signal.SIGINT)
WITHIN_SECONDS = 2.0
ENDED = 0
_LETS_GO = threading.Event()


@contextmanager
def at_a_stop():
    _LETS_GO.set()
    try:
        yield
    finally:
        _LETS_GO.clear()


def _watch(channel: socket.socket, within: float, leave) -> None:
    while True:
        heard = channel.recv(1)
        if not heard:
            return
        if heard[0] in STOPS:
            break
    until = time.monotonic() + within
    while not (_LETS_GO.is_set() and time.monotonic() >= until):
        time.sleep(0.05)
    leave(ENDED)


def listen(*, within: float = WITHIN_SECONDS, leave=os._exit) -> threading.Thread:
    ours, theirs = socket.socketpair()
    theirs.setblocking(False)
    signal.set_wakeup_fd(theirs.fileno(), warn_on_full_buffer=False)
    watcher = threading.Thread(target=_watch, args=(ours, float(within), leave), name="let-go", daemon=True)
    watcher.held = theirs
    watcher.start()
    return watcher


__all__ = ["ENDED", "STOPS", "WITHIN_SECONDS", "at_a_stop", "listen"]
