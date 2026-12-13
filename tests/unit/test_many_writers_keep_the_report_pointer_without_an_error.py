from __future__ import annotations

import threading
from pathlib import Path

from graph_scale_dynamics.operations import power_sidecar
from graph_scale_dynamics.operations.report_home import PointerKeeper, read_pointer, write_pointer

WRITERS = 8
ROUNDS = 100


def _race(base: Path, write) -> list[str]:
    errors: list[str] = []

    def one(i: int) -> None:
        try:
            write(base, str(100 + i % 3))
        except OSError as exc:
            errors.append(type(exc).__name__)

    for round_ in range(ROUNDS):
        threads = [threading.Thread(target=one, args=(round_ * WRITERS + k,)) for k in range(WRITERS)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    return errors


def test_writers_at_once_raise_nothing_and_leave_no_temporary_file(tmp_path: Path):
    errors = _race(tmp_path, write_pointer)
    assert errors == []
    assert read_pointer(tmp_path) in {"100", "101", "102"}
    assert sorted(path.name for path in tmp_path.iterdir()) == ["current_campaign"]


def test_the_keeper_writes_once_for_a_campaign_and_again_when_it_moves(tmp_path: Path):
    keeper = PointerKeeper()
    assert keeper.keep(tmp_path, "7") is True
    assert keeper.keep(tmp_path, "7") is False
    assert keeper.keep(tmp_path, "9") is True
    assert read_pointer(tmp_path) == "9"


def test_the_keeper_under_many_threads_raises_nothing(tmp_path: Path):
    keeper = PointerKeeper()
    errors = _race(tmp_path, keeper.keep)
    assert errors == []
    assert read_pointer(tmp_path) in {"100", "101", "102"}
    assert sorted(path.name for path in tmp_path.iterdir()) == ["current_campaign"]


def test_a_power_reading_that_draws_watts_reads_as_a_status():
    said = power_sidecar.describe_reading({"published": True, "btop_pid": 1848404, "watts": 59.0,
                                           "exec_inside_scratch_namespace": False,
                                           "btop_capabilities": ["cap_dac_read_search", "cap_perfmon"]})
    assert said.startswith("reads 59.0 W, as it should: btop pid=1848404 started outside the scratch namespace")
    assert said.endswith("capabilities cap_dac_read_search, cap_perfmon")
