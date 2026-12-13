# Build 1074: the dex's gates committed before 193 is read, and the report pointer's race mended

**Type: a criterion and its reader, two keys measured only, and two mends to the API's log; no engine, no frozen
source, no score, no decision, nothing 193 runs or records** (the operator, 2026-12-12 22:09 and 22:30; the plan
proposed at 1073 in the operator's document, its decision 7 as advised). Made on 1073 as merged (#112).

## Why

The operator, 22:09, sending the final dex of 192 (`dex_192_2026-12-12T20-50-24Z`): the blind draw "doesnt feel like a
priority", the dex needs its laws and classes "cleaning up / reduced and maximally absorbed/turned into new gates for
the blind draw". And 22:30, with 193 started at about 21:25Z with that dex alone in its import folder: "do you have
enough work for the night to build?", and two lines of the API's log "left unattended for a long time".

Read on the final dex (its seven tables, by hand and by `tools/early_gate.py`): 614 laws in 407 zones, 363 of them
alone; 352 classed, 351 of them at zero temperature; no law grows more than a line from empty or random; every one of
the 229 laws whose class was read at 16,384 was read there on one seed. For the 229 laws read at 1,024, 4,096 and
16,384, a twin start's word at 1,024 is its word at 16,384 in 90% (random) to 93% (empty) of cases. So two rules: the
twins settle by 1,024, and a law whose energy penalises induced squares keeps the triangular lattice.

## What changed

- **The dex's keys, beside the early gate** (`research/early_gate.py`, `gsd-dex-gates-1`): the twins at 1024, the
  pattern the twin starts' words at 1,024 and the judgement those two words at 4,096, acting only on a pattern that
  foretells quiet twins (empty or dark); each held law that grew counted (`held_grew`); and on paper, a law that
  penalises induced squares as a triangular keeper (`paper_rule`). Measured only. The early gate the dex writes
  (`of_dex`, E7) keeps its keys, settings and bytes: the dex's keys are read by the tool alone.
- **`tools/early_gate.py`** prints the dex's keys and their verdicts beside the early gate's, reads the paper rule from
  a dex, and leaves out the laws of a dex named by `--leave-out`.
- **193's dex gates committed** (`resources/readings/study_193_dex_gates_criterion.json`, `gsd-dex-gates-criterion-1`,
  a new line of `tests/fixtures/committed_readings.json`), before any bundle or dex of 193 was read: on laws dex 192
  does not hold, G1 the twin key at 50 laws and 98% would hold at least 20% of them, G2 at most 1% of those it holds
  grew, G3 at least 85% of the classed laws that penalise induced squares keep triangular. Measured on dex 192: 116 of
  341 laws held (34%), 55% of the hours at 4,096 and above spared, none grew; 120 of 122 keep triangular.
- **The report pointer** (`operations/report_home.py`): a writer writes its own temporary file, and the API keeps the
  pointer through one `PointerKeeper`, under a lock. Shown on 1073's code first: 8 threads writing at once, 788 of 1,600
  writes failed with the FileNotFoundError the operator's log shows, the pointer valid every time.
- **The power line** (`operations/power_sidecar.describe_reading`): a sidecar that draws watts says "reads 59.0 W, as it
  should" before how btop was started; nothing else of it moves.
- **The handoff's list of rules** moves whole to `docs/agent/HANDOFF_STORY.md`, its newest kept in the handoff.

## The tests

- `tests/unit/test_the_dex_s_gates_are_read_apart_from_the_early_gate_the_dex_writes.py`: the twin key judges the
  twins alone and holds no pattern that foretells growth; a held law that grew is counted; the dex's early gate keeps
  its settings; the paper rule reads the term's sign; the committed bars say not yet, then judge; the tool runs, its
  `main` included, and leaves out the laws named.
- `tests/unit/test_many_writers_keep_the_report_pointer_without_an_error.py`: writers at once raise nothing and leave
  no temporary file; the keeper writes once a campaign; the power line reads as a status.

## Before it

The full lane on 1073 as merged, here, before 1074's first change (the plan's decision 6): 5459 passed, 41 skipped
in 1471.44s (3 lanes at once), 1073's own count.

## What the operator does

Nothing tonight: 193 runs as it is. 1074 changes nothing 193 runs or records; apply it with 1075 in one restart once
193's first bundle is made. That bundle and its folder's dex are read by `python3 tools/early_gate.py <bundle folder>
<dex> --leave-out dex_192_2026-12-12T20-50-24Z.tar.zst` beside 193's own reader.

## Verification

5470 passed, 41 skipped in 1487.45s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.14s (0:03:03)
