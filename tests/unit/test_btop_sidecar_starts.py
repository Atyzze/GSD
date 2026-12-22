from __future__ import annotations

import stat



BTOP_HELP = """usage: btop [-h] [-v] [-/+t] [-p <id>] [-u <ms>] [--utf-force] [--debug]

optional arguments:
  -h, --help            show this help message and exit
  -v, --version         show version info and exit
  -lc, --low-color      disable truecolor, converts 24-bit colors to 256-color
  -t, --tty_on          force (ON) tty mode, max 16 colors and tty friendly graph symbols
  +t, --tty_off         force (OFF) tty mode
  -p, --preset <id>     start with preset, integer value between 0-9
  -u, --update <ms>     set the program update rate in milliseconds
  --utf-force           force start even if no UTF-8 locale was detected
  --debug               start in DEBUG mode
"""


def _stub_btop(tmp_path, help_text: str):
    path = tmp_path / "btop"
    path.write_text("#!/bin/sh\ncat <<'EOF'\n" + help_text + "EOF\n", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    return str(path)


def test_the_config_reaches_btop_through_the_environment_not_a_flag():
    from graph_scale_dynamics.operations import power_sidecar
    source = power_sidecar.start.__code__
    names = set(source.co_names) | set(source.co_consts)
    assert "XDG_CONFIG_HOME" in names, "the private config is not pointed at through the environment"


