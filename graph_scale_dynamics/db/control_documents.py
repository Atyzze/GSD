from __future__ import annotations

import json
import time
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from functools import wraps

from graph_scale_dynamics.db.connection import DatabaseOperationalError


LOCK_TIMEOUT = "55P03"
BUSY = ("the study's state is being written by the controller or by another action; nothing was changed here: "
        "ask again in a moment")

_HELD = ContextVar("control_document_locks", default=frozenset())
_PASS = ContextVar("control_document_pass", default=None)


class StudyBusy(ValueError):
    pass


@contextmanager
def patient_pass(waiting=None):
    spans: list[dict] = []
    token = _PASS.set((spans, waiting))
    try:
        yield spans
    finally:
        _PASS.reset(token)


def summed(spans: list[dict]) -> dict | None:
    if not spans:
        return None
    longest = max(spans, key=lambda span: span["held"])
    return {"locks": len(spans), "held_seconds": round(sum(span["held"] for span in spans), 3),
            "waited_seconds": round(sum(span["waited"] for span in spans), 3),
            "longest": longest["what"], "longest_held_seconds": round(longest["held"], 3),
            "longest_waited_seconds": round(max(span["waited"] for span in spans), 3)}


def _rolled_back(repo) -> None:
    rollback = getattr(getattr(repo, "conn", None), "rollback_if_open", None)
    if callable(rollback):
        rollback()


def _taken(repo, name: str, patient) -> None:
    wait = getattr(repo, "wait_for_advisory_lock", None)
    if patient is not None and callable(wait):
        if patient[1] is None:
            wait(name)
        else:
            wait(name, waiting=patient[1])
        return
    try:
        repo.acquire_advisory_lock(name)
    except DatabaseOperationalError as exc:
        if exc.sqlstate != LOCK_TIMEOUT:
            raise
        _rolled_back(repo)
        raise StudyBusy(BUSY) from exc


@contextmanager
def mutation_lock(repo, key: str, *, what: str | None = None):
    name = f"control document:{key}"
    identity = (id(repo), name)
    held = _HELD.get()
    acquire = getattr(repo, "acquire_advisory_lock", None)
    release = getattr(repo, "release_advisory_lock", None)
    if identity in held or not callable(acquire) or not callable(release):
        yield
        return
    patient = _PASS.get()
    asked = time.monotonic()
    _taken(repo, name, patient)
    taken = time.monotonic()
    token = _HELD.set(held | {identity})
    try:
        yield
    except BaseException:
        _rolled_back(repo)
        raise
    finally:
        _HELD.reset(token)
        release(name)
        if patient is not None:
            patient[0].append({"what": what or key, "waited": taken - asked, "held": time.monotonic() - taken})


def guarded_mutation(key: str):
    def decorate(function):
        what = f"{function.__module__.rsplit('.', 1)[-1]}.{function.__name__}"

        @wraps(function)
        def guarded(repo, *args, **kwargs):
            with mutation_lock(repo, key, what=what):
                return function(repo, *args, **kwargs)
        return guarded
    return decorate


class ControlDocument:
    def __init__(self, repo, key: str, *, default=None, contract=None, validator=None):
        self.repo, self.key = repo, key
        self.default, self.contract, self.validator = default, contract, validator

    def read(self):
        try:
            value = json.loads(self.repo.get_flag(self.key, "") or "null")
        except (TypeError, ValueError):
            value = None
        if (isinstance(value, dict) and (self.contract is None or value.get("contract") == self.contract)
                and (self.validator is None or self.validator(value))):
            return value
        return deepcopy(self.default)

    def write(self, document, *, clear_empty=False, **options):
        self.repo.set_flag(self.key, "" if clear_empty and not document else json.dumps(document, **options))

    def update(self, mutate, **options):
        with mutation_lock(self.repo, self.key):
            value = mutate(self.read())
            self.write(value, **options)
            return value


study_mutation = guarded_mutation("study_focus")
