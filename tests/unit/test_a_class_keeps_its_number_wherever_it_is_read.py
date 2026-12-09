from __future__ import annotations

import gzip
import json

from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import names

LINE = ["a line", "unsettled", "a line", "a line", "a line", "a line", "a line", "a line"]
KEPT = ["empty", "kept", "kept", "kept", "kept", "kept", "kept", "kept"]


def _register(numbers: dict) -> bytes:
    held = names.empty()
    held[names.NUMBERED] = {names.class_key(words): number for number, words in numbers.items()}
    return json.dumps(held).encode("utf-8")


def _bundle(numbers: dict | None) -> dict:
    found = {D.STUDY: json.dumps({"study_id": "190", "science": {"sha256": "x"}}).encode("utf-8"),
             D.LAWS: gzip.compress(b"")}
    if numbers is not None:
        found[D.BUNDLE_REGISTER] = _register(numbers)
    return found


def test_a_bundle_carries_the_folder_s_numbers_and_a_reading_takes_them():
    part = D.part_of_bundle(_bundle({4: LINE, 9: KEPT}), "study_190_a")
    held = part[names.KEY]
    assert names.class_number(held, LINE) == 4 and names.class_number(held, KEPT) == 9
    assert names.KEY not in D.part_of_bundle(_bundle(None), "older"), "a bundle with no register numbers as before"


def test_two_bundles_of_one_folder_read_together_keep_every_class_s_number():
    first = D.part_of_bundle(_bundle({4: LINE}), "study_190_a")
    later = D.part_of_bundle(_bundle({4: LINE, 9: KEPT}), "study_190_b")
    together = D.registers_of([first, later])[names.KEY]
    assert names.class_number(together, LINE) == 4 and names.class_number(together, KEPT) == 9
    apart = [D.registers_of([part])[names.KEY] for part in (first, later)]
    assert {names.class_number(held, LINE) for held in apart} == {4}
    assert D.registers_of([{"name": "no register"}]) == {}


def test_the_bundle_names_its_register_among_its_tables():
    from graph_scale_dynamics.reporting import study_tables as T
    assert T.REGISTER == "class_register.json" and D.BUNDLE_REGISTER == "tables/" + T.REGISTER
    assert D.BUNDLE_REGISTER in D.BUNDLE_FILES
