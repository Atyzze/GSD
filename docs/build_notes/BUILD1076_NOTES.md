# Build 1076: 193's first bundle read; the dex's gates committed again and read; `/api/focus` carries what the boxes show

**Type: a reading, a reader of a committed criterion, and the Dex page's payload; no engine, no frozen source, no
score, no decision, nothing 193 runs or records** (`docs/agent/PLAN_1074.md`, its row 1076; the operator, 2026-12-13
10:47 and 11:08 (Amsterdam), on the dex's gates). Made on `main` at 1075 (#113 and #114 merged).

## 193's first bundle, a progress reading

`study_193_2026-12-13T09-39-20Z` (built on 1073) and its folder's dex `dex_193_2026-12-13T09-36-32Z`. The blind
campaign is at 1,897 of its 10,000 laws after twelve hours, so the predictions are reported and not judged
(`docs/OPERATIONS.md`, "Reading what the operator sends").

**In one sentence**: the floor holds for most sizes but not all (R1 fails), the rings' large-N reading in 192 was its
run length (R2 holds), the blind draw rises as 192's did (R7 holds), R3 holds on few cells, and the fleet gives 13% of
its hours to runs that give up their slot (R6 fails).

`python3 tools/study_193_reading.py <bundle> --before dex_192_2026-12-12T20-50-24Z.tar.zst`:

- **R1 fails**: 463 of 10,491 sizes of a law and start from 1,024 ran a chain fewer moves a node than a smaller size
  of it (5,860 chains ended by their budget or frozen left out, as the floor allows); in 192, 7,665 of 25,521. Of the
  1,333 chains under the floor: 868 never passed their certificate and ended at their ceiling (the floor acts where a
  run passes, `scheduling/run_length_floor.py`, so it never asked; R1 as committed counts them); 287 passed before the
  longer run at the smaller size was made, by another campaign (the zone edges on dex laws, the push); 112 passed in
  the push campaign while its ladder ran every size at once; 66 passed after the longer run had ended, in the same
  campaign: the floor's own misses. 353 of the 463 sizes ran exactly a quarter of the floor, 74 a half.
- **R2 holds**: law 23b6e2e4 at N=65,536, 48 chains at 7,680 moves a node: 1.1 extra edges a chain, mean degree
  2.0000. 192's 56.1 at 240 moves a node was the budget.
- **R3 holds**: 4 of 4 of dex 192's frozen cells run again at twice their moves end within two of their seeds' errors;
  23 of 25 that all moved one way end further that way.
- **R4 not yet** (192's bundle is not in hand); **R5 not yet** (the lead not read at N=1,048,576).
- **R6 fails**: 20.70 of 159.0 core-hours (13.0%, the bar 5%) in runs that gave their slot up; no pushed run waited
  over ten minutes while a later tier began; 194 runs waited over two hours while a later tier began, 48 of them not
  begun at the bundle's last run.
- **R7 holds**: D1 294 of 303 rise (97%), D2 27 of 239 (11%); E7, scored only: the early gate's chosen setting would
  have held 0 of 1,238 laws and missed 0.

193's criterion says what follows a failed R1: the floor is mended before anything is read on it. Mending it changes
what 193 runs, so it waits for the operator (below).

## The dex's gates committed again, then read

The operator, 2026-12-13 10:47, on whether a law that only keeps a lattice may be held: "let the data speak for
itself"; 11:08: the twin key keeps the early gate's let-through ("keep to 10% let through, once enough data points to
confirm lock it in at 1%"), G2 "at 0, not even 1%", "why guess percentages when we can just let the data speak for
itself?". The first commitment's 20%, 1% and 85% were set by eye below dex 192's own figures.

- **The second commitment** (`study_193_dex_gates_criterion.json`, `gsd-dex-gates-criterion-2`, committed
  2026-12-13T10:15:25Z and pushed on `build-1076` at 10:15:43Z, before the bundle or its dex was opened; the first kept
  as `study_193_dex_gates_criterion_1.json` under its hash, both pinned in `tests/fixtures/committed_readings.json`,
  where the first's line takes its new name and the second's is added): the twin key at the early gate's own setting
  (50 laws, all alike) and let-through; G1 a count with no bar; G2 none of the laws it stops grows, held or let through;
  G3 no classed law that penalises induced squares fails to keep the triangular lattice; G4 (new: the keeper question
  answered by the data) no lattice start kept at 1,024 reads otherwise at 4,096 or 16,384. No least number of laws:
  each reading gives its counts, and G2 to G4 fail at their first exception, named.
- **The reader** (`research/early_gate.py`): `gate_rows` splits the laws a key holds from those its let-through runs
  on (`held_rows` is its first part); `held_grew` counts both; `twin_patterns` counts each pair of twin words at 1,024:
  its laws, those quiet at 4,096, its growers and where the first came; `kept_stays_kept` reads a dex's conditions;
  `dex_verdicts` reads the new kinds beside the old. `tools/early_gate.py` prints them.
- **Read on 193** (965 of the bundle's laws and 28 of its dex's, dex 192's 614 left out): G1 counted, 0 of 965 held;
  G2 holds on 0 laws stopped; G3 holds, 7 of 7; G4 holds, 2 of 2 kept at 4,096, none read at 16,384 yet.
- **Why the twin key held nothing**: by pair of twin words at 1,024, dark|dark 458 laws, 24 grew by 4,096, the first
  the third law; empty|dark 178, 2 grew, the first the ninth; empty|empty 134, none grew. On dex 192's laws, 107 of the
  116 it held were dark pairs and none of their 227 laws grew. "All alike" keeps any pattern with a grower from acting.
  At 50 laws and 98%, or 20 laws and 97%, it would hold 77 or 102 laws, none of the 84 or 114 it stops growing, and
  spare 4% or 5% of the hours at 4,096 and above (51% on dex 192's laws).

## `/api/focus` carries what the boxes show

`operations/focus_folds.py` (`gsd-focus-folds-1`): `/api/focus` leaves out a fold's rows and keeps its count under
`folded`; `/api/focus/fold?name=` gives the rows when the fold opens (`focus_route.fold_of`, routed through
`readings_route.py`). Fourteen folds: the done list, the queue, the mapped zones, the seeded records, the dex's laws as
they read again, the zones dealt with, the laws read otherwise, the outcomes, the unread, the made, the unsettled, the
grouping's classes, the zones of one law and the pushes ended. A zone of one law keeps its number, status, laws and
class, and a class its number, name and whether it is parked, which the zones' head and the counts use; no zone
carries its sentence and words, which the page does not draw. `map.js` reads an open fold's rows with each new
payload and lets them go when it closes; a payload with its rows in it draws as before.

- **Measured on 193's `focus.json`**: the page's parts read from it (`focus.reading_of`, `dex_groups.reading`,
  `push.listing`) are 1,736,073 bytes whole and 180,445 slim. The parts the live folder adds (the dex, the imports,
  the sync, the strip) are not in a bundle and are not measured here.
- **Drawn in Chromium from both payloads**, the two folds open, every box is the same but for the clock and the closed
  folds; the laws read otherwise now wait closed with their count, where they opened by themselves.

## What it does not do, and why

- **192 closed**: its last bundle is not in hand (only its final dex); it moves to the build after it comes. R4 waits
  for it too.
- **R1's floor**: the operator's (below).

## Outputs of a law

None move: nothing under `engine/`, `engine_rs/`, `measurements/`, `decisions/` or `scaleflow/` changed.

## The tests

- `tests/unit/test_the_dex_s_gates_committed_again_count_and_fail_at_their_first_exception.py`: the second commitment
  names the first, both pinned; held and let-through split; G2 counts a law let on that grew and fails at one, holds on
  its counts when it stopped nothing; G1 a count; G3 fails at one exception, named; G4 reads each size above and fails
  at one start that turned; each twin pattern's growers and its first.
- `tests/unit/test_the_dex_s_gates_are_read_apart_from_the_early_gate_the_dex_writes.py`: the first commitment's bars
  read from its own file; the tool says G1 to G4 and the twin patterns.
- `tests/unit/test_the_focus_payload_carries_its_boxes_and_a_fold_s_rows_come_when_it_opens.py`: every fold's rows
  leave and its count stays; what a zone of one law and a class keep; a fold gives back every row; a payload ten times
  the bound slims under it; an empty list is not folded; the route serves the slim payload, a fold, and refuses a fold
  it does not know.
- `tests/ui/dashboard_smoke.js`, the check named 1076: a closed fold says how many rows it holds and is not read; an
  open one is read once for each payload and drawn; closed again it lets its rows go.

## What the operator does

Apply 1074 to 1076 to 193's folder in one restart: nothing 193 runs changes. Say whether R1's floor is mended in 193
(the advised: the 66 and 112 mended at 1077, the 868 that never pass named in R1's reading and left to the floor's
rule) or left as committed for 194; and send 192's last bundle if it is kept, for its close and R4.

## Verification

5489 passed, 41 skipped in 1911.59s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.04s (0:03:03)
