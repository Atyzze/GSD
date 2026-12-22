from __future__ import annotations

import gzip
import json
import random
from pathlib import Path

from graph_scale_dynamics.operations import eta

HELD = json.loads(gzip.decompress((Path(__file__).resolve().parents[1] / "fixtures" / "dex_195_run_times.json.gz").read_bytes()))
SIZES, LAWS = HELD["sizes"], HELD["laws"]
DRAWS = 150


def _mean(cells) -> tuple[float, int]:
    held = [cell for cell in cells if cell]
    runs = sum(count for _seconds, count in held)
    return (sum(seconds for seconds, _count in held) / runs if runs else 0.0), runs


def _told(laws, j: int, ahead: int) -> tuple[float, float, float]:
    here = {SIZES[k]: found for k in range(j - ahead + 1) if (found := _mean(law[0][k] for law in laws))[1]}
    record = eta.of_record({str(i): {str(SIZES[k]): law[1][k][0] / law[1][k][1] for k in range(len(SIZES)) if law[1][k]} for i, law in enumerate(laws)})
    each, _guessed = eta.each_by_size(SIZES[:j + 1], here, record)
    timed_at = {n for n, (_seconds, runs) in here.items() if runs >= eta.TIMED_FROM}
    return each[SIZES[j]], _mean(law[0][j] for law in laws)[0], eta.spread(SIZES[j], timed_at, 0, len(laws))


def _inside(told: float, took: float, apart: float) -> bool:
    return told / apart <= took <= told * apart


def test_the_next_size_and_the_one_after_take_what_was_told_within_the_range_told_with_it():
    rng = random.Random(1133)
    by_case: dict[tuple[int, int], list[bool]] = {}
    for ahead in (1, 2):
        for j in range(2 + ahead, len(SIZES)):
            have = [law for law in LAWS if law[0][j] and law[1][j] and law[0][j - ahead] and law[1][j - ahead]]
            for count in (20, 40, 80):
                for _ in range(DRAWS if len(have) >= count else 0):
                    by_case.setdefault((ahead, SIZES[j]), []).append(_inside(*_told(rng.sample(have, count), j, ahead)))
    assert set(by_case) == {(1, 4096), (1, 16384), (1, 65536), (2, 16384), (2, 65536)}
    assert all(sum(found) >= 0.9 * len(found) for found in by_case.values()), {case: sum(found) / len(found) for case, found in by_case.items()}


def test_the_size_that_runs_ends_within_the_range_told_while_it_runs_and_the_range_narrows():
    rng, every = random.Random(1134), []
    for j in range(2, len(SIZES)):
        have = [law[0][j] for law in LAWS if law[0][j]]
        for count in (40, 150):
            for share in (0.1, 0.25, 0.5, 0.75, 0.9):
                through, inside = int(share * count), []
                for _ in range(DRAWS):
                    drawn = rng.sample(have, count)
                    (told, runs), (took, _left) = _mean(drawn[:through]), _mean(drawn[through:])
                    if runs >= eta.TIMED_FROM:
                        inside.append(_inside(told, took, eta.spread(SIZES[j], {SIZES[j]}, through, count)))
                assert len(inside) >= DRAWS / 2 and sum(inside) >= 0.8 * len(inside), (SIZES[j], count, share, sum(inside) / len(inside))
                every += inside
    assert sum(every) >= 0.9 * len(every)
    assert eta.spread(4096, {4096}, 370, 744) < 1.16 < eta.spread(4096, {4096}, 40, 744) < eta.spread(4096, {1024}, 0, 744) < 1.7


def test_a_range_is_wide_where_only_short_runs_or_none_have_been_timed_and_never_past_four_times():
    assert eta.spread(1024, {64, 256}, 0, 700) > 2.9 and eta.spread(64, set(), 0, 700) > 2.9
    assert eta.spread(65536, {65536}, 1, 2) == eta.WIDEST == 4.0


def test_a_size_with_no_record_and_no_run_is_taken_from_the_size_below_grown_with_n():
    each, guessed = eta.each_by_size([1024, 4096, 16384], {}, {1024: 10.0, 4096: 40.0})
    assert each[4096] == 40.0 and each[16384] == 40.0 * 4 ** eta.GROWTH and guessed == [1024, 4096, 16384]
