from __future__ import annotations

import tomllib
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_every_c_source_of_the_package_is_packed_with_it():
    packed = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["setuptools"]["package-data"]
    sources = sorted((ROOT / "graph_scale_dynamics").rglob("*.c"))
    left_out = [path.relative_to(ROOT).as_posix() for path in sources
                if not any(fnmatch(path.name, pattern) for pattern in packed.get(".".join(path.parent.relative_to(ROOT).parts), []))]
    assert sources and left_out == [], "an installed copy would lack these"
