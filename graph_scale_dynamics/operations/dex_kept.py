from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

CONTRACT = "gsd-dex-kept-1"
FOLDER = "dex_kept"
NAME = "kept.json.gz"
PROBES, EVIDENCE, SECONDS, VALUES = "probes", "evidence", "seconds", "values"
MEASURED = (SECONDS, VALUES)
SAID = ("what a write of the folder's dex keeps for the next write: since a write runs in a process of its own, "
        "nothing it read stays in memory, so the two parts that took four fifths of a write's first step are kept in "
        "one file under the folder's var: the size from which each probe first read each law, under the number of "
        "measurements it was read from, and each finished run's chains as its compact evidence gives them, under "
        "that evidence's own hash, with its chains' seconds summed over their chunks and each chain's probe values "
        "and census under the measurement they were read from; a law with a new measurement, a run with other evidence and a run measured again are read "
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
        self.by_measurement: dict[str, dict[str, list]] = {part: dict(found.get(part) or {}) for part in MEASURED}
        self.read = {PROBES: len(self.probes), EVIDENCE: len(self.evidence),
                     **{part: len(held) for part, held in self.by_measurement.items()}}
        self.used = {PROBES: 0, EVIDENCE: 0, SECONDS: 0, VALUES: 0}
        self.made = {PROBES: 0, EVIDENCE: 0, SECONDS: 0, VALUES: 0}
        self.fresh: dict[str, set[str]] = {part: set() for part in MEASURED}

    @property
    def seconds(self) -> dict[str, list]:
        return self.by_measurement[SECONDS]

    def has_measured(self, part: str, job_id: str, measured: str) -> bool:
        held = self.by_measurement[part].get(str(job_id))
        return isinstance(held, list) and len(held) == 2 and held[0] == str(measured)

    def measured_of(self, part: str, job_id: str, measured: str):
        if not self.has_measured(part, job_id, measured):
            return None
        if str(job_id) not in self.fresh[part]:
            self.used[part] += 1
        return self.by_measurement[part][str(job_id)][1]

    def keep_measured(self, part: str, job_id: str, measured: str, raw) -> None:
        if raw is not None and not isinstance(raw, (str, dict)):
            return
        try:
            json.dumps(raw, allow_nan=False)
        except (TypeError, ValueError):
            return
        self.by_measurement[part][str(job_id)] = [str(measured), raw]
        self.fresh[part].add(str(job_id))
        self.made[part] += 1

    def has_seconds(self, job_id: str, measured: str) -> bool:
        return self.has_measured(SECONDS, job_id, measured)

    def seconds_of(self, job_id: str, measured: str):
        return self.measured_of(SECONDS, job_id, measured)

    def keep_seconds(self, job_id: str, measured: str, raw) -> None:
        self.keep_measured(SECONDS, job_id, measured, raw)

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
        before = {EVIDENCE: len(self.evidence), **{part: len(held) for part, held in self.by_measurement.items()}}
        self.evidence = {job: held for job, held in self.evidence.items() if job in jobs}
        self.by_measurement = {part: {job: one for job, one in held.items() if job in jobs}
                               for part, held in self.by_measurement.items()}
        self.dropped = {EVIDENCE: before[EVIDENCE] - len(self.evidence),
                        **{part: before[part] - len(held) for part, held in self.by_measurement.items()}}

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
                json.dump({"stamp": self.stamp, PROBES: self.probes, EVIDENCE: self.evidence, **self.by_measurement}, out,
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


__all__ = ["CONTRACT", "EVIDENCE", "FOLDER", "Kept", "MEASURED", "NAME", "PROBES", "SAID", "SECONDS", "VALUES", "opened",
           "path_of", "stamp_of"]
