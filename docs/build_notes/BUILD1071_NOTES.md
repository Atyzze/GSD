# Build 1071: three seeds or no reading, six on central and pushed laws, and 193 committed again

**Type: 193's design and criterion committed again, the first kept; the push's seeds by the design; healing's summary
keeps what tells size from tolerance; no engine, no frozen source, no score** (`docs/agent/PLAN_1068.md`, its row
1071; the operator, 2026-12-12 10:24, word 4; 12:19, the plan adjusted; 12:27, one blind campaign). Made on 1070. No
frozen source moves.

## Why

The operator, 2026-12-12 10:24: "No reading on fewer than three seeds: the classify step's read at 16,384 goes from
one seed to three. Six seeds on every class's central law, so 193's decision 4 goes back to the advised option, and
its design is committed again before it starts." And 12:27: "lets make the blind draw just 1 campaign instead of 4,
and set it to 10k laws, it feels cleaner". 192's dex of 10:31Z holds 5,336 readings: 1,514 on one seed and 11 on two,
about 300 at each size from 64 to 16,384, and 3,811 on three. In 193 a dex law on one seed is run again on three (its
read-in reads to 16,384), and every other source runs three or six.

## What changed

- **193's design committed again** (`resources/readings/study_193_design.json`, `study_193_criterion.json`; the first
  kept as `study_193_design_1.json` and `study_193_criterion_1.json`): one blind campaign of 10,000 laws on one new
  search seed; the classify step's read at 16,384 on three seeds; six seeds on every class's central law from 1,024
  and on a pushed law from 4,096; R2's law pushed by the design to 65,536; E7 scored in observation
  (`docs/agent/STUDY_193_DESIGN.md`, "Committed again at 1071").
- **The committed readings' manifest moves** (`tests/fixtures/committed_readings.json`, as a release asks it named):
  the lines of `study_193_design.json`, `study_193_criterion.json` and `studies.json` take their second commitment's
  sha256, and two lines are added for the first, kept as `study_193_design_1.json` and `study_193_criterion_1.json`
  byte for byte, so the first stays checkable against exactly what it was. 193 has never run outside the sandbox.
- **Three seeds to classify by default** (`operations/dex_groups.py`, `SECOND_SEEDS` from one to three).
- **The push's seeds by the design** (`operations/push_ladder.py`, `seeds_at`, `central_laws`): six where the design's
  `focus_plan.search.six` asks (a class's central law from `central_from`, any pushed law from `pushed_from`), three
  elsewhere and in every design that does not ask; a rung short of its seeds is topped up, those already run in any
  campaign counted, six in all and never six more.
- **R2's law pushed by the design** (`push_ladder.design_pushes`, `focus_plan.search.push_first`): once the law is in
  the seeded campaign, it is put on the push list by "the study's design" to its `to`, once.
- **Healing on six, keeping what tells size from tolerance** (`resources/register/measurement_register.json`, the
  requirement's seeds three to six; `research/own_space_healing.word_of`, `research/own_space_screen.summary_of`,
  `KEPT`): beside each word and its worst standardized gap, the damage put, the worst probe's name, its absolute gap
  and pooled spread, the largest component's share whole and damaged, the edges removed and added. The readings held
  are the same; only their summary keeps more, so no reading is outdated.
- **E7 scored and not judged** (`tools/study_193_reading.py`, `gsd-study-193-reading-3`): R7 is D1 and D2; E7 is
  said beside them.

## The tests

- `tests/unit/test_193_reads_nothing_on_fewer_than_three_seeds_and_six_on_its_central_and_pushed_laws.py`: six on a
  central law from 1,024 and on a pushed law from 4,096, three elsewhere and in a design that asks none; R2's law
  pushed once it is read in, and once; healing's kept values; E7 scored and judging nothing.
- `tests/unit/test_study_193_is_192_s_draw_again_at_a_run_length_that_does_not_fall.py`: the second commitment
  against 192's design and the first commitment kept.

## The rehearsal

193's second design was started here on 1071 for 40 minutes (schema `st1071`, two workers) with the operator's dex
of 10:31Z alone in its import folder, then its bundle written (`tools/study_twice.py --step bundle`) and read by its
reader against that dex and 192's bundle of 08:54Z:

- **One blind campaign**: "laws free of N, drawn blind, law budget 10,000, search seed 6151794752359877760".
- **R2's law pushed by the design** within a minute of the start ("the study's design", to 65,536).
- **Six seeds on the pushed law from 4,096**: at 4,096 the push ran seeds 15 to 17 beside the dex campaign's 12 to 14,
  six in all; at 16,384 it queued six, then let three go when the dex campaign queued its own three, six in all again.
- **Found and mended**: the push's trim let go three longer chains (x128) the engine had bought for the law at 16,384,
  counting them as seeds beyond the rung's: the trim now leaves a longer chain out of the rung's seeds
  (`tests/integration/test_a_push_keeps_the_seeds_a_law_already_ran_postgres.py`, a longer chain never trimmed).
- **The reader on the rehearsal's bundle**: R1 holds (0 of 55 sizes from 1,024 under a smaller size's moves, 24
  chains ended by their budget or frozen left out); R4 holds on 8 steps; R6 holds; R2, R3, R5 and R7 not yet, R7 with
  E7 "scored and not judged". Every bar reads; none fails.
- **What the dex wrote**: 46 readings, 35 on three seeds and 11 on one, those 11 of two laws (23b6e2e4, e8e296d9)
  carried from dex 192's record, where they stand on one seed with no chain beside their own three-seed readings.
  What 193 runs reads on three seeds or more; whether its dex should also leave out a reading carried in on fewer is
  the operator's to say (it would change what the dex writes, not what 193 runs).

The folder and the schema were removed; the bundle is kept in the build's logs.

## What the operator does

**Start 193** on 1071, in a folder of its own, with the dex of 10:31Z (or a newer one) alone in its import folder:
`uv run python main.py run --allow-host <host> --study 193` in that folder (corrected at 1073: these notes first
gave the rehearsal's own command, with a `--var` the operator never needs). 192 then stops, its folder kept. 1071 changes nothing 192
runs unless applied to it: there it would ask six seeds of nothing, since 192's design asks none, and heal on six.

## On GitHub

`build-1071`, as #110: on `main` if #109 (1070) is merged by then, else on `build-1070`; the released tree with
`import/README.md` beside it.

## Verification

5447 passed, 41 skipped in 1551.46s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.49s (0:03:03)
