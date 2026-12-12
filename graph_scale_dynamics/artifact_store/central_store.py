from __future__ import annotations

import json
import re
from pathlib import Path

from graph_scale_dynamics.artifact_store.graph_archive import _write_once, canonical, utc_stamp

CONTRACT = "gsd-central-store-1"
READING_CONTRACT = "gsd-central-reading-1"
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


class CentralStore:
    def __init__(self, root) -> None:
        self.root = Path(root)

    def path(self, requirement: str, version: str, law: str, n: int, seed: int) -> Path:
        law = str(law)
        if not re.fullmatch(r"[0-9a-f]{16,64}", law):
            raise StoreError(f"not a law's fingerprint: {law!r}")
        return (self.root / slug(requirement) / slug(version) / law[:2] / law / str(int(n))
                / f"{int(seed)}{SUFFIX}")

    def put(self, requirement: str, version: str, law: str, n: int, seed: int, records: list[dict],
            **origin) -> bool:
        body = {"contract": READING_CONTRACT, "requirement": str(requirement), "version": str(version),
                "law": str(law), "n": int(n), "seed": int(seed), "records": list(records), "kept_utc": utc_stamp(),
                **origin}
        return _write_once(self.path(requirement, version, law, n, seed), canonical(body))

    def get(self, requirement: str, version: str, law: str, n: int, seed: int) -> dict | None:
        path = self.path(requirement, version, law, n, seed)
        if not path.is_file():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def held(self, requirement: str, law: str) -> dict[str, dict[int, list[int]]]:
        out: dict[str, dict[int, list[int]]] = {}
        base = self.root / slug(requirement)
        if not base.is_dir():
            return out
        for version in sorted(p for p in base.iterdir() if p.is_dir()):
            folder = version / str(law)[:2] / str(law)
            if not folder.is_dir():
                continue
            for size in sorted((p for p in folder.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name)):
                seeds = sorted(int(p.stem) for p in size.glob(f"*{SUFFIX}") if p.stem.lstrip("-").isdigit())
                if seeds:
                    out.setdefault(version.name, {})[int(size.name)] = seeds
        return out

    def readings(self, requirement: str, version: str, law: str, n: int) -> list[dict]:
        folder = self.root / slug(requirement) / slug(version) / str(law)[:2] / str(law) / str(int(n))
        if not folder.is_dir():
            return []
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob(f"*{SUFFIX}"),
                                                                          key=lambda p: int(p.stem))]

    def count(self) -> dict:
        files = [p for p in self.root.rglob(f"*{SUFFIX}")] if self.root.is_dir() else []
        return {"contract": CONTRACT, "readings": len(files), "bytes": sum(p.stat().st_size for p in files)}


__all__ = ["CONTRACT", "CentralStore", "FOLDER", "READING_CONTRACT", "StoreError", "root_of", "slug"]
