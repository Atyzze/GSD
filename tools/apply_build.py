#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT_NAME = re.compile(r"graph_scale_dynamics_build_(\d+)")
RECORD = "tests/fixtures/build_files.json"
NUMBER = "BUILD_NUMBER"
AT_MOST = 2 * 2**30


def refuse(words: str) -> SystemExit:
    return SystemExit(f"apply_build: {words}")


def members(archive: Path) -> dict[str, tuple[bytes, bool]]:
    with open(archive, "rb") as handle:
        first = handle.read(4)
    found: dict[str, tuple[bytes, bool]] = {}
    total = 0
    if first[:2] == b"PK":
        with zipfile.ZipFile(archive) as packed:
            for info in packed.infolist():
                total += info.file_size
                if total > AT_MOST:
                    raise refuse(f"{archive.name} unpacks to more than {AT_MOST:,} bytes")
                if info.is_dir():
                    continue
                mode = info.external_attr >> 16
                if mode and not stat.S_ISREG(mode):
                    raise refuse(f"{info.filename} is no plain file")
                found[info.filename] = (packed.read(info), bool(mode & 0o111))
        return found
    if first != b"\x28\xb5\x2f\xfd":
        raise refuse(f"{archive.name} is neither a .zip nor a .tar.zst")
    zstd = shutil.which("zstd")
    if not zstd:
        raise refuse(f"{archive.name} is a .tar.zst and this host has no zstd program: take the build's .zip")
    with tempfile.TemporaryFile() as raw:
        subprocess.run([zstd, "-dcq", str(archive)], stdout=raw, check=True)
        raw.seek(0)
        with tarfile.open(fileobj=raw, mode="r:") as packed:
            for member in packed:
                if member.isdir():
                    continue
                if not member.isfile():
                    raise refuse(f"{member.name} is no plain file")
                found[member.name] = (packed.extractfile(member).read(), bool(member.mode & 0o111))
    return found


def build_of(archive: Path) -> tuple[int, dict[str, tuple[bytes, bool]]]:
    held = members(archive)
    roots = {name.split("/", 1)[0] for name in held}
    named = ROOT_NAME.fullmatch(next(iter(roots))) if len(roots) == 1 else None
    if named is None:
        raise refuse(f"{archive.name} is no build: it holds {sorted(roots)[:3]}, not one folder named graph_scale_dynamics_build_<N>")
    files = {}
    for name, payload in held.items():
        inner = name.split("/", 1)[1] if "/" in name else ""
        if not inner or "\\" in name or any(part in ("", ".", "..") for part in inner.split("/")):
            raise refuse(f"{name} is a path no build holds")
        files[inner] = payload
    number = int(named.group(1))
    said = files.get(NUMBER, (b"", False))[0].decode("ascii", "replace").strip()
    if said != str(number):
        raise refuse(f"{archive.name} is named for build {number} and says it is {said or 'none'}")
    return number, files


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def standing(folder: Path) -> int | None:
    path = folder / NUMBER
    try:
        return int(path.read_text(encoding="ascii").strip())
    except (OSError, ValueError):
        return None


def recorded(folder: Path) -> dict[str, str]:
    try:
        return dict(json.loads((folder / RECORD).read_text(encoding="utf-8")).get("files") or {})
    except (OSError, ValueError):
        return {}


def plan(folder: Path, files: dict[str, tuple[bytes, bool]]) -> dict[str, list[str]]:
    was = recorded(folder)
    out: dict[str, list[str]] = {"new": [], "changed": [], "same": [], "gone": [], "yours": []}
    for name, (payload, _runs) in sorted(files.items()):
        path = folder / name
        if not path.is_file():
            out["new"].append(name)
            continue
        here = digest(path.read_bytes())
        out["same" if here == digest(payload) else "changed"].append(name)
        if here != digest(payload) and name in was and was[name] != here:
            out["yours"].append(name)
    out["gone"] = [name for name in sorted(set(was) - set(files)) if (folder / name).is_file()
                   and digest((folder / name).read_bytes()) == was[name]]
    return out


def put(path: Path, payload: bytes, runs: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f".{path.name}.part")
    part.write_bytes(payload)
    part.chmod(0o755 if runs else 0o644)
    os.replace(part, path)


def git(folder: Path, *words: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(folder), *words], capture_output=True, text=True, check=False)


def committed(folder: Path, number: int, touched: list[str]) -> str:
    if not (folder / ".git").exists() or shutil.which("git") is None:
        return "this folder is no git repository of its own: nothing committed"
    named = "\0".join(touched).encode()
    added = subprocess.run(["git", "-C", str(folder), "add", "-A", "--pathspec-from-file=-", "--pathspec-file-nul"], input=named,
                           capture_output=True, check=False)
    if added.returncode != 0:
        return f"not committed: {added.stderr.decode('utf-8', 'replace').strip()[:200]}"
    if git(folder, "diff", "--cached", "--quiet").returncode != 0:
        done = git(folder, "commit", "-q", "-m", f"Build {number}")
        if done.returncode != 0:
            return f"not committed: {(done.stderr or done.stdout).strip()[:200]}"
    tag = f"build-{number}"
    if git(folder, "rev-parse", "-q", "--verify", f"refs/tags/{tag}").returncode == 0:
        return f"committed; the tag {tag} was there already"
    made = git(folder, "tag", tag)
    return f"committed and tagged {tag}" if made.returncode == 0 else f"committed, not tagged: {made.stderr.strip()[:200]}"


def apply(folder: Path, files: dict[str, tuple[bytes, bool]], found: dict[str, list[str]]) -> list[str]:
    touched = [name for name in found["new"] + found["changed"] if name not in (NUMBER, RECORD)]
    for name in touched:
        put(folder / name, *files[name])
    for name in found["gone"]:
        (folder / name).unlink()
        for parent in (folder / name).parents:
            if parent == folder or any(parent.iterdir()):
                break
            parent.rmdir()
    for name in (RECORD, NUMBER):
        if name in files:
            put(folder / name, *files[name])
            touched.append(name)
    return touched + found["gone"]


def asked(words: str) -> bool:
    try:
        return input(f"{words} [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="puts a build of GSD (GSD<N>.zip, or an older GSD<N>.tar.zst) into a folder")
    parser.add_argument("archive", type=Path)
    parser.add_argument("folder", type=Path, nargs="?", help="the folder a study runs in, or a new one (none named: this folder where it "
                                                             "holds a build, else graph_scale_dynamics_build_<N> beside the archive)")
    parser.add_argument("--older", action="store_true", help="allow a build older than the one the folder holds")
    parser.add_argument("--yes", action="store_true", help="do not ask")
    args = parser.parse_args(argv)
    number, files = build_of(args.archive)
    here = Path.cwd()
    folder = (args.folder or (here if standing(here) is not None else args.archive.resolve().parent / f"graph_scale_dynamics_build_{number}")).resolve()
    held = standing(folder)
    if held is None and folder.is_dir() and any(folder.iterdir()):
        raise refuse(f"{folder} holds files and no build: name a new, empty folder or one that holds a build")
    if held is not None and held > number and not args.older:
        raise refuse(f"{folder} holds build {held}, newer than {number}: --older puts the older one in all the same")
    found = plan(folder, files)
    print(f"build {number} into {folder} ({'a new folder' if held is None else f'build {held} now'}): {len(found['new'])} files new, "
          f"{len(found['changed'])} changed, {len(found['gone'])} no longer in a build and removed, {len(found['same'])} the same. Nothing else "
          "in the folder is touched: its database, its var, its import and its films stay.")
    if found["yours"]:
        print(f"changed here since build {held} and overwritten: {', '.join(found['yours'][:12])}{' ...' if len(found['yours']) > 12 else ''}")
    if not args.yes and not asked(f"Apply build {number} to {folder} and commit/tag it?"):
        print("nothing done")
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    touched = apply(folder, files, found)
    wrong = [name for name, (payload, _runs) in files.items() if digest((folder / name).read_bytes()) != digest(payload)]
    if wrong:
        raise refuse(f"{len(wrong)} files do not read back as the build has them: {wrong[:5]}; run it again")
    print(f"build {number} is in {folder}; {committed(folder, number, touched)}")
    print("start or restart it there: uv run python main.py run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
