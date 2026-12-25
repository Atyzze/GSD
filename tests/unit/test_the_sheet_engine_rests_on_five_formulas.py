from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[2] / "engines" / "engine_sheet" / "measured" / "swap_formulas.c"


@pytest.mark.skipif(shutil.which("cc") is None, reason="this machine has no C compiler")
def test_the_price_of_an_exchange_by_formula_is_what_two_whole_counts_say(tmp_path):
    built = tmp_path / "swap_formulas"
    subprocess.run(["cc", "-O2", "-o", str(built), str(SOURCE)], check=True)
    told = subprocess.run([str(built), "420", "11"], capture_output=True, text=True)
    assert told.returncode == 0 and told.stdout.count("wrong 0 ") == 5, told.stdout
    assert int(told.stdout.split(" graphs, ")[1].split()[0]) > 50_000
    broken = tmp_path / "broken.c"
    source = SOURCE.read_text(encoding="utf-8")
    broken.write_text(source.replace("- 2 * k + 2 * r", "- 2 * k"), encoding="utf-8")
    assert broken.read_text(encoding="utf-8") != source
    subprocess.run(["cc", "-O2", "-o", str(built), str(broken)], check=True)
    assert subprocess.run([str(built), "420", "11"], capture_output=True).returncode == 1, "and a formula with a term left out is found out"
