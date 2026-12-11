# Build 1046: the early gate deferring, replayed: it buys almost nothing in 191

**Type: a replay, measured only** (`docs/agent/PLAN_1042.md`, its 1046; `docs/agent/PLAN_1035.md`, its 1036: "a law
whose pattern is settled is queued last at 4,096 instead of held ... a replay says how much sooner the unpredicted
laws are read, and nothing is left unread"). Made on 1045. No engine, no schema, no frozen source, no decision rule
and no output of a law moves; the fleet's order is not changed.

## What was measured

`early_gate.deferred` takes the laws the gate would hold at the words of N=1,024 (50 laws a pattern, 98% alike: the
setting that spared most on 190 at 1033, one miss in about thirty) and, instead of never running them, queues them
last; the hours at 4,096 and above are one queue in the study's own order. On 191's final bundle
`study_191_2026-12-10T20-25-03Z` (`tools/early_gate.py`): 104 of 2,595 laws queued last, 2% of its 201 core-hours at
4,096 and above; the 2,491 laws let on read a median 0.9% of the hours sooner (1.0% on average); by a quarter, half and
three quarters of the hours, 18%, 36% and 62% of them read in the study's order against 18%, 36% and 63% deferring.
Every law is read, the nine the gate would have missed among them. On dex 191 (282 laws read at both sizes): 17
queued last, the rest a median 0% sooner.

So in 191 the patterns that settle are few and cheap: deferring would change almost nothing, and the question put to
the operator at 1035 ("whether the early gate may defer laws in a study after 192") has its answer from the data: not
worth a change to the fleet's order now. The replay is carried at every dex write, so 192's dex says the same of 192.

## What changed

- `research/early_gate.py`: `held_rows` (the rows the gate would hold, as `replay` holds them), `deferred` (the queue
  with the held rows last: how much sooner the rest read, the share read by a quarter, a half and three quarters of
  the hours, every law read), carried in `reading` and its short form, said in its sentence.
- `tools/early_gate.py` prints it.

## The tests

`tests/unit/test_the_early_gate_says_what_it_would_have_held_and_missed.py` (deferring reads every law, the laws let
on sooner, the same rows a replay holds; the reading says it).

## Verification

5281 passed, 41 skipped in 1638.48s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.78s (0:03:03)
