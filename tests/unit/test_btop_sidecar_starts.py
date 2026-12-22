from __future__ import annotations


def test_the_config_reaches_btop_through_the_environment_not_a_flag():
    from graph_scale_dynamics.operations import power_sidecar
    source = power_sidecar.start.__code__
    names = set(source.co_names) | set(source.co_consts)
    assert "XDG_CONFIG_HOME" in names, "the private config is not pointed at through the environment"
