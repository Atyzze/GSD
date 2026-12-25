from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.domain import science_identity as S
from graph_scale_dynamics.operations import moved_folders as M
from graph_scale_dynamics.services.worker import engine_registry as R

ROOT = Path(__file__).resolve().parents[2]
BEFORE = {"base_asm": "24d59d13c8da8a17", "vector": "d60cb73479d01286"}


def _put(root: Path, *names: str) -> None:
    for name in names:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(name, encoding="utf-8")


def test_every_engine_is_under_engines_and_none_beside_it():
    assert all((ROOT / M.INTO / name).is_dir() and not (ROOT / name).exists() for name in M.MOVED)
    assert all(pattern.startswith(("engines/", "graph_scale_dynamics/engine/")) and R._source_files(engine) for engine in (*R.ENGINES.values(), *R.WATCHES.values()) for pattern in engine.sources)


def test_the_move_changed_no_engine_s_sources_and_the_science_is_filed_under_the_names_it_had():
    assert {name: R.engine_sources_digest(name) for name in BEFORE} == BEFORE, "an engine's own sources may change, and then this says so: write the new one here"
    rust = [path for path in S.frozen_paths() if path.endswith(".rs")]
    assert rust and all(path.startswith("engines/engine_rs/src/") and S.filed_as(path) == path.removeprefix("engines/") for path in rust)
    assert S.filed_as("graph_scale_dynamics/engine/engine.py") == "graph_scale_dynamics/engine/engine.py"


def test_a_build_laid_over_an_older_one_leaves_no_old_engine_folder(tmp_path):
    _put(tmp_path, "engine_c/engine.c", "engines/engine_c/engine.c", "engine_rs/src/lib.rs", "engine_rs/target/release/lib.so", "engines/engine_rs/src/lib.rs", "engine_vector/mine.txt", "engine_vector/engine.c", "engines/engine_vector/engine.c", "engine_watch/watch.c")
    said = M.cleared(tmp_path)
    assert not (tmp_path / "engine_c").exists() and not (tmp_path / "engine_rs").exists() and (tmp_path / "engines" / "engine_c" / "engine.c").is_file()
    assert [path.name for path in (tmp_path / "engine_vector").iterdir()] == ["mine.txt"], "a file of the operator's stays"
    assert (tmp_path / "engine_watch" / "watch.c").is_file(), "nothing is taken where the new place lacks it"
    assert len(said) == 3 and any("engine_vector/mine.txt" in one for one in said) and len(M.cleared(tmp_path)) == 1
