from __future__ import annotations


from graph_scale_dynamics.operations import power_sidecar


def test_a_power_reading_that_draws_watts_reads_as_a_status():
    said = power_sidecar.describe_reading({"published": True, "btop_pid": 1848404, "watts": 59.0,
                                           "exec_inside_scratch_namespace": False,
                                           "btop_capabilities": ["cap_dac_read_search", "cap_perfmon"]})
    assert said.startswith("reads 59.0 W, as it should: btop pid=1848404 started outside the scratch namespace")
    assert said.endswith("capabilities cap_dac_read_search, cap_perfmon")
