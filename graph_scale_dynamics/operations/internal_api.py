from __future__ import annotations

from pathlib import Path



def read_internal_token(path: str | Path) -> str:
    token = Path(path).read_text(encoding="utf-8").strip()
    if not token:
        raise RuntimeError("internal API capability file is empty")
    return token

