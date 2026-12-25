from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import hand_fed, imports, law_code, study_design as SD
from graph_scale_dynamics.services.api import law_file
from graph_scale_dynamics.services.api.law_dynamics import law_dynamics_of
from graph_scale_dynamics.services.api.overview import law_label

ROOT = Path(__file__).resolve().parents[2]
FINDS = ROOT / "import" / "finds"
FILES = sorted(FINDS.glob("*.json"))
BABE = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe"


def test_the_first_find_is_there():
    assert BABE in {json.loads(path.read_text(encoding="utf-8"))["law"] for path in FILES}


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_a_find_is_the_file_its_law_s_page_saves(path):
    text = path.read_text(encoding="utf-8")
    found = json.loads(text)
    law, spec = found["law"], found["spec"]
    assert text.split("\n")[1] == f'  "law": "{law}",' and path.name == f"{law_code.short(law)}.json"
    assert dsl.fingerprint(spec) == law and dsl.normalize(spec) == spec
    study = {"campaign": {"spec": {"study_design": {"study": found["made_with"]["study"]}}}}
    payload = {"candidate": {"candidate_id": law, "law": law_label(spec), "spec": spec}, "law_dynamics": law_dynamics_of(spec),
               "reproduction": {**found["made_with"], **study}}
    page = law_file.makeup(payload)
    assert list(page) == list(found) and {**page, "said": found["said"]} == found
    assert text == law_file.written(found), "one thing a line, as the page writes it"
    assert law in (FINDS / "README.md").read_text(encoding="utf-8"), "its page tells what it is"


def test_the_folder_reads_a_find_only_once_it_is_copied_up(tmp_path):
    folder = tmp_path / "import"
    shutil.copytree(ROOT / "import" / "finds", folder / "finds")
    shutil.copy(ROOT / "import" / "README.md", folder)
    assert imports.listing(folder)["bundles"] == [] and imports.stamps_of(folder) == {}
    with pytest.raises(ValueError, match="holds no file of a283415b"):
        SD.laws_put_in(SD.design_for(ROOT, "204"), folder)
    find = next(path for path in (folder / "finds").glob("*.json") if json.loads(path.read_text(encoding="utf-8"))["law"] == BABE)
    shutil.copy(find, folder)
    [row] = imports.listing(folder)["bundles"]
    assert row["name"] == find.name and row["laws"] == 1 and row["part"] == hand_fed.WORDS
    assert SD.laws_put_in(SD.design_for(ROOT, "204"), folder)["laws"][0]["candidate_id"] == BABE
