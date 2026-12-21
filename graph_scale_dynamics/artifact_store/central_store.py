from __future__ import annotations

import json
import re
from pathlib import Path

from graph_scale_dynamics.artifact_store.graph_archive import _write_once, canonical, utc_stamp

CONTRACT = "gsd-central-store-2"
READING_CONTRACT = "gsd-central-reading-2"
FOLDER = "central"
SUFFIX = ".json"


class StoreError(ValueError):
    pass


def slug(text: str) -> str:
    found = re.sub(r"[^A-Za-z0-9]+", "_", str(text)).strip("_").lower()
    if not found:
        raise StoreError(f"nothing to name a folder by in {text!r}")
    return found


def root_of(blob_root) -> Path:
    return Path(blob_root).parent / FOLDER


def run_of(path: Path) -> tuple[int, str] | None:
    seed, _, start = path.stem.partition("-")
    return (int(seed), start) if seed.isdigit() and start else None


class CentralStore:
    def __init__(self, root) -> None:
        self.root = Path(root)

    def path(self, requirement: str, version: str, law: str, n: int, seed: int, start: str) -> Path:
        law = str(law)
        if not re.fullmatch(r"[0-9a-f]{16,64}", law):
            raise StoreError(f"not a law's fingerprint: {law!r}")
        return (self.root / slug(requirement) / slug(version) / law[:2] / law / str(int(n))
                / f"{int(seed)}-{slug(start)}{SUFFIX}")

    def put(self, requirement: str, version: str, law: str, n: int, seed: int, start: str, records: list[dict],
            **origin) -> bool:
        body = {"contract": READING_CONTRACT, "requirement": str(requirement), "version": str(version),
                "law": str(law), "n": int(n), "seed": int(seed), "start": str(start), "records": list(records), "kept_utc": utc_stamp(),
                **origin}
        return _write_once(self.path(requirement, version, law, n, seed, start), canonical(body))

    def get(self, requirement: str, version: str, law: str, n: int, seed: int, start: str) -> dict | None:
        path = self.path(requirement, version, law, n, seed, start)
        if not path.is_file():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def held(self, requirement: str, law: str) -> dict[str, dict[int, dict[str, list[int]]]]:
        out: dict[str, dict[int, dict[str, list[int]]]] = {}
        base = self.root / slug(requirement)
        if not base.is_dir():
            return out
        for version in sorted(p for p in base.iterdir() if p.is_dir()):
            folder = version / str(law)[:2] / str(law)
            if not folder.is_dir():
                continue
            for size in sorted((p for p in folder.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name)):
                for seed, start in sorted({run for p in size.glob(f"*{SUFFIX}") if (run := run_of(p)) is not None}):
                    out.setdefault(version.name, {}).setdefault(int(size.name), {}).setdefault(start, []).append(seed)
        return out

    def readings(self, requirement: str, version: str, law: str, n: int) -> list[dict]:
        folder = self.root / slug(requirement) / slug(version) / str(law)[:2] / str(law) / str(int(n))
        if not folder.is_dir():
            return []
        runs = {run: p for p in folder.glob(f"*{SUFFIX}") if (run := run_of(p)) is not None}
        return [json.loads(runs[run].read_text(encoding="utf-8")) for run in sorted(runs)]

    def count(self) -> dict:
        files = [p for p in self.root.rglob(f"*{SUFFIX}")] if self.root.is_dir() else []
        return {"contract": CONTRACT, "readings": len(files), "bytes": sum(p.stat().st_size for p in files)}


__all__ = ["CONTRACT", "CentralStore", "FOLDER", "READING_CONTRACT", "StoreError", "root_of", "slug"]
