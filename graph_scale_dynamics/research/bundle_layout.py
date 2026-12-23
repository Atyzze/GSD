from __future__ import annotations

import shutil
import subprocess
import tarfile
from pathlib import Path

MAX_UNPACKED_BYTES = 64 * 2**30


def extract(archive: Path, target: Path, *, max_bytes: int = MAX_UNPACKED_BYTES) -> Path:
    archive, target = Path(archive), Path(target)
    target.mkdir(parents=True, exist_ok=True)
    proc = None
    if archive.name.endswith(".zst"):
        proc = subprocess.Popen([shutil.which("zstd") or "zstd", "-dc", str(archive)], stdout=subprocess.PIPE)
        tar = tarfile.open(fileobj=proc.stdout, mode="r|")
    else:
        tar = tarfile.open(archive, mode="r:*")
    total, clean = 0, False
    try:
        for member in tar:
            total += max(0, int(member.size))
            if total > max_bytes:
                raise ValueError(f"{archive.name} unpacks to more than {max_bytes:,} bytes; refused")
            tar.extract(member, target, filter="data")
        clean = True
    finally:
        tar.close()
        if proc is not None:
            proc.stdout.close()
            if not clean:
                proc.kill()
            if proc.wait() != 0 and clean:
                raise RuntimeError(f"zstd could not decompress {archive}")
    return target

