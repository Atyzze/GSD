from __future__ import annotations

import hashlib
import json
import lzma
import os
import struct
import time
import uuid
from pathlib import Path

import numpy as np

from graph_scale_dynamics.artifact_store.chain_record import sorted_pairs

CONTRACT = "gsd-graph-archive-1"
GRAPH_CONTRACT = "gsd-archived-graph-1"
ENTRY_CONTRACT = "gsd-graph-archive-entry-1"
MAGIC = b"GSDG\x01"
BODY = "upper-rows-u32-planes-xz"
GRAPHS, LAWS, RUNS, INDEX = "graphs", "laws", "runs", "index"
SUFFIX = ".gsdg"
SMALL_BODY, SMALL_LEVEL, LARGE_LEVEL = 8 * 1024 * 1024, 6, 3
LARGEST_N = 2 ** 32 - 1


class ArchiveError(ValueError):
    pass


def sha_of(pairs: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(pairs, dtype="<i8").tobytes()).hexdigest()


def _rows(n: int, pairs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    u, v = pairs[:, 0], pairs[:, 1]
    counts = np.bincount(u, minlength=n).astype(np.int64) if len(u) else np.zeros(n, dtype=np.int64)
    gaps = np.empty(len(u), dtype=np.int64)
    if len(u):
        first = np.ones(len(u), dtype=bool)
        first[1:] = u[1:] != u[:-1]
        gaps[first] = v[first] - u[first]
        within = np.flatnonzero(~first)
        gaps[within] = v[within] - v[within - 1]
    return counts, gaps


def _planes(values: np.ndarray) -> bytes:
    return np.ascontiguousarray(values.astype("<u4").view(np.uint8).reshape(-1, 4).T).tobytes()


def _unplanes(body: bytes, count: int) -> np.ndarray:
    planes = np.frombuffer(body, dtype=np.uint8)
    if planes.size != 4 * count:
        raise ArchiveError(f"the graph's body holds {planes.size} bytes, not the {4 * count} its header names")
    return np.ascontiguousarray(planes.reshape(4, count).T).view("<u4").reshape(-1).astype(np.int64)


def encode_pairs(n: int, pairs: np.ndarray, sha: str | None = None) -> bytes:
    n = int(n)
    if n < 0 or n > LARGEST_N:
        raise ArchiveError(f"N={n} is past what the archive's rows hold")
    if len(pairs) and (int(pairs.min()) < 0 or int(pairs.max()) >= n or bool((pairs[:, 0] >= pairs[:, 1]).any())):
        raise ArchiveError("an edge names a node outside 0..N-1, a loop, or is not sorted below to above")
    counts, gaps = _rows(n, pairs)
    body = _planes(np.concatenate([counts, gaps]))
    level = SMALL_LEVEL if len(body) <= SMALL_BODY else LARGE_LEVEL
    header = {"contract": GRAPH_CONTRACT, "n": n, "edges": int(len(pairs)), "sha256": sha or sha_of(pairs),
              "directed": False, "body": BODY, "level": level}
    said = json.dumps(header, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return MAGIC + struct.pack("<I", len(said)) + said + lzma.compress(body, preset=level)


def header_of(blob: bytes) -> tuple[dict, int]:
    if blob[:len(MAGIC)] != MAGIC:
        raise ArchiveError("not an archived graph")
    (size,) = struct.unpack("<I", blob[len(MAGIC):len(MAGIC) + 4])
    start = len(MAGIC) + 4
    header = json.loads(blob[start:start + size].decode("utf-8"))
    if header.get("contract") != GRAPH_CONTRACT or header.get("body") != BODY:
        raise ArchiveError(f"an archived graph of another kind: {header.get('contract')!r}, {header.get('body')!r}")
    return header, start + size


def decode(blob: bytes, *, verify: bool = True) -> tuple[int, np.ndarray, dict]:
    header, at = header_of(blob)
    n, m = int(header["n"]), int(header["edges"])
    unpacker = lzma.LZMADecompressor()
    try:
        body = unpacker.decompress(blob[at:], max_length=4 * (n + m) + 1)
    except lzma.LZMAError as exc:
        raise ArchiveError(f"the graph's body does not decompress: {exc}") from exc
    if not unpacker.eof:
        raise ArchiveError("the graph's body ends before its stream does, or holds more than its header names")
    values = _unplanes(body, n + m)
    counts, gaps = values[:n], values[n:]
    if int(counts.sum()) != m:
        raise ArchiveError(f"the graph's rows hold {int(counts.sum())} edges, not the {m} its header names")
    u = np.repeat(np.arange(n, dtype=np.int64), counts)
    total = np.cumsum(gaps)
    starts = np.concatenate([[0], np.cumsum(counts)[:-1]])[counts > 0]
    base = np.repeat(total[starts] - gaps[starts], counts[counts > 0])
    pairs = np.stack([u, u + total - base], axis=1) if m else np.zeros((0, 2), dtype=np.int64)
    if verify and sha_of(pairs) != header["sha256"]:
        raise ArchiveError(f"the graph read back is not the one its name says ({header['sha256'][:12]})")
    return n, pairs, header


def canonical(body) -> bytes:
    return json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False, default=str).encode("utf-8")


def _write_once(path: Path, blob: bytes) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return False
    held = path.parent / f".{path.name}.{uuid.uuid4().hex}.part"
    with open(held, "wb") as out:
        out.write(blob)
        out.flush()
        os.fsync(out.fileno())
    try:
        os.link(held, path)
    except FileExistsError:
        return False
    finally:
        held.unlink(missing_ok=True)
    return True


class GraphArchive:
    def __init__(self, root) -> None:
        self.root = Path(root)

    def graph_path(self, n: int, sha: str) -> Path:
        return self.root / GRAPHS / str(int(n)) / sha[:2] / f"{sha}{SUFFIX}"

    def put_graph(self, n: int, edges) -> dict:
        pairs = sorted_pairs(edges)
        sha = sha_of(pairs)
        path = self.graph_path(n, sha)
        if path.is_file():
            return {"sha256": sha, "edges": int(len(pairs)), "bytes": path.stat().st_size, "new": False}
        blob = encode_pairs(int(n), pairs, sha)
        new = _write_once(path, blob)
        return {"sha256": sha, "edges": int(len(pairs)), "bytes": len(blob) if new else path.stat().st_size,
                "new": new}

    def named(self, n: int, name: str) -> str:
        if len(name) == 64:
            return name
        found = [path.stem for path in (self.root / GRAPHS / str(int(n)) / name[:2]).glob(f"{name}*{SUFFIX}")]
        if len(found) != 1:
            raise ArchiveError(f"{len(found)} graphs at N={int(n):,} are named {name}")
        return found[0]

    def graph(self, n: int, sha: str, *, verify: bool = True) -> np.ndarray:
        sha = self.named(n, sha)
        path = self.graph_path(n, sha)
        if not path.is_file():
            raise ArchiveError(f"no graph {sha[:12]} at N={int(n):,} in the archive")
        held, pairs, _ = decode(path.read_bytes(), verify=verify)
        if held != int(n):
            raise ArchiveError(f"the graph {sha[:12]} is at N={held:,}, not N={int(n):,}")
        return pairs

    def spec_path(self, kind: str, key: str) -> Path:
        return self.root / kind / key[:2] / f"{key}.json"

    def put_spec(self, kind: str, body: dict, key: str | None = None) -> str:
        blob = canonical(body)
        key = key or hashlib.sha256(blob).hexdigest()
        path = self.spec_path(kind, key)
        if not path.is_file():
            _write_once(path, blob)
        elif path.read_bytes() != blob:
            raise ArchiveError(f"the archive's {kind} {key[:12]} holds something else under the same name")
        return key

    def spec(self, kind: str, key: str) -> dict:
        path = self.spec_path(kind, key)
        if not path.is_file():
            raise ArchiveError(f"no {kind} {key[:12]} in the archive")
        return json.loads(path.read_bytes())

    def entry_path(self, name: str) -> Path:
        return self.root / INDEX / name[:2] / f"{name}.json"

    def add(self, entry: dict) -> bool:
        if entry.get("contract") != ENTRY_CONTRACT or not entry.get("name"):
            raise ArchiveError("an entry the archive does not take")
        for chain in entry.get("chains") or []:
            if chain.get("sha256") and not self.graph_path(entry["n"], chain["sha256"]).is_file():
                raise ArchiveError(f"the entry names a graph the archive does not hold: {chain['sha256'][:12]}")
        return _write_once(self.entry_path(str(entry["name"])), canonical(entry))

    def entries(self) -> list[dict]:
        found = []
        for path in sorted((self.root / INDEX).glob("*/*.json")):
            try:
                entry = json.loads(path.read_bytes())
            except ValueError:
                continue
            if entry.get("contract") == ENTRY_CONTRACT:
                found.append(entry)
        return sorted(found, key=lambda e: (str(e.get("kept_utc") or ""), str(e["name"])))

    def held(self) -> dict:
        graphs = list((self.root / GRAPHS).glob(f"*/*/*{SUFFIX}"))
        return {"contract": CONTRACT, "root": str(self.root), "entries": len(list((self.root / INDEX).glob("*/*.json"))),
                "graphs": len(graphs), "bytes": sum(path.stat().st_size for path in graphs)}

    def check(self, *, verify: bool = True) -> list[str]:
        problems = []
        for path in sorted((self.root / GRAPHS).glob(f"*/*/*{SUFFIX}")):
            try:
                n, _, header = decode(path.read_bytes(), verify=verify)
            except (ArchiveError, ValueError, OSError) as exc:
                problems.append(f"{path.relative_to(self.root)}: {exc}")
                continue
            if path.stem != header["sha256"] or path.parent.parent.name != str(n):
                problems.append(f"{path.relative_to(self.root)}: filed under a name that is not its own")
        for entry in self.entries():
            for chain in entry.get("chains") or []:
                if chain.get("sha256") and not self.graph_path(entry["n"], chain["sha256"]).is_file():
                    problems.append(f"entry {entry['name'][:16]}: no graph {chain['sha256'][:12]} ({chain.get('start')})")
            for kind, key in ((LAWS, entry.get("law_spec")), (RUNS, entry.get("run"))):
                if key and not self.spec_path(kind, key).is_file():
                    problems.append(f"entry {entry['name'][:16]}: no {kind} {str(key)[:12]}")
        return problems


def utc_stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


__all__ = ["ArchiveError", "BODY", "CONTRACT", "ENTRY_CONTRACT", "GRAPHS", "GRAPH_CONTRACT", "GraphArchive", "INDEX",
           "LAWS", "MAGIC", "RUNS", "SUFFIX", "canonical", "decode", "encode_pairs", "header_of", "sha_of",
           "utc_stamp"]
