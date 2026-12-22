from __future__ import annotations

import threading
from pathlib import Path

from graph_scale_dynamics.operations import power_sidecar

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


def test_a_power_reading_that_draws_watts_reads_as_a_status():
    said = power_sidecar.describe_reading({"published": True, "btop_pid": 1848404, "watts": 59.0,
                                           "exec_inside_scratch_namespace": False,
                                           "btop_capabilities": ["cap_dac_read_search", "cap_perfmon"]})
    assert said.startswith("reads 59.0 W, as it should: btop pid=1848404 started outside the scratch namespace")
    assert said.endswith("capabilities cap_dac_read_search, cap_perfmon")
