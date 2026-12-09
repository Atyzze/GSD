# Build 1017: each start its own room in the seed's budget

**Type: the engine's budget, at the operator's words of 2026-12-08 10:42, 16:59 and 17:11** ("all starts should be
considered its own unique pattern and its other starts are merely neighbors to help inform"; each start "its own full
chain that can pass the gates on its own history"). Made on 1016, the first build of `docs/agent/PLAN_1016.md`. Five
frozen sources change (`engine/chains.py`, `engine/engine.py`, `scaleflow/one_shot.py`, `scaleflow/equilibration.py`,
`scaleflow/certified.py`), re-anchored; no engine crate, no schema. No output of a law moves
(`tools/outputs_of_a_law.py --against` 1016's: 0 outputs changed, both engines).

## What changed

- **Each start its own room.** A seed's chains shared one room (`work_budget` less what every chain spent), so
  whichever chain was running when it was spent stopped the seed and the chains after it went unrun. Now, from the
  second chunk on, each running chain is given its own room for the chunk (`one_shot.rooms_of_the_chunk`,
  `gsd-room-of-each-start-1`): what the budget has left, shared among the running chains in proportion to each one's
  own work in the last whole chunk (its price), the remainder to the last so the rooms add up to the budget to the
  unit. `engine/chains.run_chains` stops a chain whose own work reaches its room (`work_rooms`, beside `work_budget`,
  which still stops a seed at a save point and in its first chunk): **that chain ends alone** (`block["ended"]`, reason
  `work_budget`, its move, units and room, as a chain at the mean-degree cap ends alone) and the chains after it run
  their chunk in their own rooms.
- **What a chunk may do is decided as before**: a chunk runs only where the seed's work and the chunk's prediction fit
  the budget, so a budget that never binds runs every chain as one room did, to the bit (the test below). The first
  chunk has no price of its own and runs on the seed's budget as before.
- **A chain ended at its room is refused alone**: left out of the certificate (`equilibration.ENDED_AT_ITS_ROOM`),
  never run again, the twins meeting only where both still decide; `certified.chain`, `chain_alone` and the new
  `at_its_room` refuse it (`BUDGET`) whatever its seed's verdict, so no reading of it is made. The analysis names it
  (`ended_at_its_room`), the seed's work record keeps each cut (`rung_terminal.work.cut_alone`), the chunk's row its
  names (`cut_alone`), and a start's row in the job's record says `ended_at_its_room` beside `ended_at_cap`.
- **The chain from empty cut alone** refuses the seed's own reading, which is its (`budget`); the other chains run on
  to their own verdicts, read by `certified.chain_alone` (1018 reads them).
- **A chunk that cuts every chain it ran** ends the seed `budget` on its last whole chunk, as a chunk cut inside did
  since 840 (`cut_inside_a_chunk` now also lists the `chains`).
- **The rooms ride the seed's saved state** (`rooms` in the resume record), so a seed taken up again runs the room it
  was given, on either engine.
- **The compact record keeps the chains each failure names** (`retention.kept_terminal`), and the starts cut alone.
  Since 1010 the bundle's chains table was to say which start held a seed back (`held_back`, `held_by`), but the
  compact record it reads kept each failure's code alone, so on a real bundle both were always empty; they fill from
  this build's records on. The table's `ended_at_cap` is now the cap's alone (`chain_list.ended_at_cap`).

## The twin split's share of refusals, measured first

190's bundle of 08:04:07Z and 191's dry-run dex are not in this archive, and a bundle of a build before 1017 cannot
name a failure's chains (above), so the number was read on a rehearsal here and a reader was made for the host's next
bundle (`tools/twin_split_reading.py`). The rehearsal: study 190's design on this tree, 15 minutes on two workers in a
schema of its own, 394 seeds, every one at N=64, each seed's last two checks read from its full record:

| seeds | certified | at the cap | refused by the twin split alone, last check | the split among others | without the split |
|---|---|---|---|---|---|
| 392 read | 306 | 33 | 3 | 18 | 32 |

The twin split was the only failure of 3 of the 86 refused seeds (3.5%; 3 of the 53 refused at the ceiling, 5.7%),
and of none at both of its last two checks: with the split informing instead of gating, none of the 392 would have
certified at the point it stopped. The failures named at the 53 ceilings: too few effective samples (29, and 20
with none yet), no certificate yet (24), the twins apart in energy (20) or structure (10), drift (19), a structural
trend (7), not at rest (8 and 9 without its evidence). **The number does not decide it at N=64**: the split rarely
refuses alone there. Whether it does at 1,024 to 16,384 is read on the host's first bundle of 1017 or later
(`tools/twin_split_reading.py <bundle>`); until then the split gates as before.

## One start's cut leaving the others certified

`tests/unit/test_each_start_runs_in_its_own_room.py` runs real chains on both engines (the anchor law, the design of
four starts, N=64 and 256) with one start's room set below its price: the square start ends alone inside the chunk at
its room, the other four run their chunk whole, the seed completes and is certified, and the square start is refused
alone (`BUDGET`) while every other start is certified on its own. The rehearsal above cut no chain (no room bound at
N=64 in 15 minutes); the fleet ran it with no error.

## Duplicates folded

- **A chain's ending read as the cap** in four places (`bool(block.get("ended"))`: the job's start rows, the
  bundle's chains table, the chains' course, the certificate's left-out chains): one home,
  `domain/chain_list.ended_at` and `ended_at_cap`, which `engine/chains.every_twin_ended` reads too.
- **A chain's words** are `equilibration.chain_words` in the certificate and the room's refusal alike.

## The tests

- `tests/unit/test_each_start_runs_in_its_own_room.py`: the room arithmetic (what is left shared by each start's last
  chunk, to the unit; an ended start takes none and its spending stays counted; a last chunk of no work shares
  alike); a budget that never binds runs to the bit as one room did; one start's cut leaves the others certified; a
  start cut alone runs no move after; the chain from empty cut refuses the seed's own reading and the rest run on; a
  twin cut leaves the other to decide with no meeting; a chunk that cuts every start ends the seed on its last whole
  chunk; both engines cut at the same move and work; a seed saved before a chunk resumes with the room it was given.
- `tests/unit/test_the_twin_split_s_share_of_refusals_is_read.py`: each refused seed read by what held it back at its
  last check; one line a size; a bundle with no chains table, or whose records name no chain, says so; the compact
  record keeps each failure's chains and the cut starts, and the chains table names them.
- The tests of the budget in work (`test_a_seed_ends_at_its_budget_in_work.py`, 22) pass unchanged, the cut inside a
  chunk among them.

## Verification

5109 passed, 41 skipped in 1561.51s (3 lanes at once)
