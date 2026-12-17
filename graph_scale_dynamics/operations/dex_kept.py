from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

CONTRACT = "gsd-dex-kept-1"
FOLDER = "dex_kept"
NAME = "kept.json.gz"
PROBES, EVIDENCE, SECONDS = "probes", "evidence", "seconds"
SAID = ("what a write of the folder's dex keeps for the next write: since a write runs in a process of its own, "
        "nothing it read stays in memory, so the two parts that took four fifths of a write's first step are kept in "
        "one file under the folder's var: the size from which each probe first read each law, under the number of "
        "measurements it was read from, and each finished run's chains as its compact evidence gives them, under "
        "that evidence's own hash, with its chains' seconds summed over their chunks under the measurement they "
        "were read from; a law with a new measurement, a run with other evidence and a run measured again are read "
        "again, and a file of another build or science, or one that cannot be read, is left unread and written anew")


def path_of(root) -> Path:
    return Path(root) / "var" / FOLDER / NAME


def stamp_of(build, science) -> dict:
    return {"contract": CONTRACT, "build": None if build is None else str(build),
            "science": None if science is None else str(science)}


class Kept:
    def __init__(self, path: Path | None, stamp: dict, found: dict | None = None):
        self.path = None if path is None else Path(path)
        self.stamp = dict(stamp)
        found = found if isinstance(found, dict) and found.get("stamp") == self.stamp else {}
        self.probes: dict[str, list] = dict(found.get(PROBES) or {})
        self.evidence: dict[str, dict] = dict(found.get(EVIDENCE) or {})
        self.seconds: dict[str, list] = dict(found.get(SECONDS) or {})
        self.read = {PROBES: len(self.probes), EVIDENCE: len(self.evidence), SECONDS: len(self.seconds)}
        self.used = {PROBES: 0, EVIDENCE: 0, SECONDS: 0}
        self.made = {PROBES: 0, EVIDENCE: 0, SECONDS: 0}
        self.fresh: set[str] = set()

    def has_seconds(self, job_id: str, measured: str) -> bool:
        held = self.seconds.get(str(job_id))
        return isinstance(held, list) and len(held) == 2 and held[0] == str(measured)

    def seconds_of(self, job_id: str, measured: str):
        if not self.has_seconds(job_id, measured):
            return None
        if str(job_id) not in self.fresh:
            self.used[SECONDS] += 1
        return self.seconds[str(job_id)][1]

    def keep_seconds(self, job_id: str, measured: str, raw) -> None:
        if raw is None or isinstance(raw, (str, dict)):
            self.seconds[str(job_id)] = [str(measured), raw]
            self.fresh.add(str(job_id))
            self.made[SECONDS] += 1

    def evidence_of(self, job_id: str, artifact: str | None) -> list[dict] | None:
        held = self.evidence.get(str(job_id))
        if not held or not artifact or held.get("artifact") != str(artifact):
            return None
        self.used[EVIDENCE] += 1
        return held.get("rows")

    def keep_evidence(self, job_id: str, artifact: str | None, rows: list[dict]) -> None:
        if not artifact:
            return
        try:
            same = json.loads(json.dumps(rows, allow_nan=False)) == rows
        except (TypeError, ValueError):
            same = False
        if same:
            self.evidence[str(job_id)] = {"artifact": str(artifact), "rows": rows}
            self.made[EVIDENCE] += 1

    def restored(self, count: int) -> None:
        self.used[PROBES] = int(count)

    def only(self, jobs: set[str]) -> None:
        before = (len(self.evidence), len(self.seconds))
        self.evidence = {job: held for job, held in self.evidence.items() if job in jobs}
        self.seconds = {job: held for job, held in self.seconds.items() if job in jobs}
        self.dropped = {EVIDENCE: before[0] - len(self.evidence), SECONDS: before[1] - len(self.seconds)}

    def said(self) -> dict:
        return {"contract": CONTRACT, "read": dict(self.read), "used": dict(self.used), "made": dict(self.made),
                "dropped": dict(getattr(self, "dropped", {}) or {})}

    def save(self) -> bool:
        if self.path is None:
            return False
        temporary = self.path.with_name(f".{self.path.name}.{os.getpid()}.tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(temporary, "wt", encoding="utf-8", compresslevel=1) as out:
                json.dump({"stamp": self.stamp, PROBES: self.probes, EVIDENCE: self.evidence, SECONDS: self.seconds}, out,
                          separators=(",", ":"), allow_nan=False)
            os.replace(temporary, self.path)
            return True
        except (OSError, TypeError, ValueError):
            try:
                temporary.unlink()
            except OSError:
                pass
            return False


def opened(root, *, build, science) -> Kept:
    path = path_of(root)
    try:
        with gzip.open(path, "rt", encoding="utf-8") as held:
            found = json.load(held)
    except (OSError, ValueError, EOFError):
        found = None
    return Kept(path, stamp_of(build, science), found)


__all__ = ["CONTRACT", "EVIDENCE", "FOLDER", "Kept", "NAME", "PROBES", "SAID", "SECONDS", "opened", "path_of",
           "stamp_of"]
