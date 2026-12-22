from __future__ import annotations

import pytest

from graph_scale_dynamics.observability import host_resources as H
from graph_scale_dynamics.operations import power_sidecar
from tests.unit.test_a_wattage_that_stopped_being_drawn_is_not_a_reading import _publish


@pytest.fixture
def closed_counter(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(H, "_read_number_diagnostic", lambda path: (None, "permission denied"))
    monkeypatch.setattr(H, "_powercap_energy_zones", lambda root: [])
    monkeypatch.setattr(H, "hwmon_power", lambda root=None: (None, None, None))
    monkeypatch.setattr(power_sidecar, "ensure_publisher", lambda root: None)
    monkeypatch.delenv("GSD_DISABLE_POWER_TELEMETRY", raising=False)
    return tmp_path


def test_the_published_wattage_is_what_the_page_and_the_recorder_both_say(closed_counter):
    from graph_scale_dynamics.services.api import host as page
    from graph_scale_dynamics.services.telemetry import main as recorder
    _publish(closed_counter)
    read = recorder.system_resources()
    page._HOST_SNAPSHOT.update(at=0.0, value=None)
    shown = page.host_snapshot(now=1e9)
    page._HOST_SNAPSHOT.update(at=0.0, value=None)
    assert read["cpu_power_watts"] == shown["cpu_power_watts"] == 88.0
    assert read["cpu_power_source"] == shown["cpu_power_source"] == "btop sidecar"


def test_a_withdrawn_wattage_is_none_for_both_and_says_why(closed_counter):
    import time
    _publish(closed_counter, watts_at=time.time() - 300.0, frames_without_watts=600, cpu_line_without_watts="CPU  13%   62 C")
    read = H.system_resources()
    assert read["cpu_power_watts"] is None and "btop last drew a wattage" in str(read["cpu_power_detail"])
    said = read["cpu_power_sidecar"]
    assert said["source"] == "publisher" and said["watts"] is None and said["temperature_celsius"] == 62.0
    assert said["watts_withdrawn_age_seconds"] == pytest.approx(300.0, abs=2.0)
    assert said["no_watts_because"].startswith("btop last drew a wattage")


def test_the_parser_reads_temperature_and_watts_independently():
    parse = power_sidecar.parse_telemetry
    line = "CPU  " + "■" * 8 + "  42%"
    assert parse(line + "   57°C   138 W  C0  12%") == (57.0, 138.0)
    assert parse(line + "   57°C  C0 12%") == (57.0, None)
    assert parse(line + "   138 W  C0 12%") == (None, 138.0)
    assert parse("nothing here") == (None, None)
    assert parse("CPU  42%   57°C   0 W")[1] is None
