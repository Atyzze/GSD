# Build 1065: what does not repeat, and the slot thrash

**Type: two fixes to what the fleet does and what a study's tables say, a reader, and three causes named by runs;
no engine, no schema, no frozen source** (`docs/agent/PLAN_1061.md`, its row 1065, "What does not repeat, and the slot thrash"). Made on 1064.
No score, no decision, no certificate and no run changes. What changes on the fleet: a blind run no longer gives its
slot for a zone's run the claim would pass over. What changes in a study's tables: a chain's seconds are every chunk
it ran.

## What does not repeat

The plan asked why two readings of one law at one size differ in the dex. `tools/repeat_reading.py` (new,
`gsd-repeat-reading-1`) links each reading to its chains by folder and campaign, counting a chain in every folder the
dex saw it in (`again`), and says for every cell read more than once why its readings differ. On the dex of
2026-12-11T23:53:06Z: 2,205 law-and-size cells are read more than once and 1,007 of them read otherwise (250 laws):

| why the two readings differ | cells |
|---|---|
| another number of seeds (most: campaign 264 read one seed where campaign 8 read three) | 896 |
| other seeds or starts | 85 |
| a reading with no chain in the dex, so the dex cannot tell | 18 |
| the same seeds, run to another length | 8 |
| the same moves, read otherwise: what does not reproduce | **0** |

No reading in 192's dex fails to repeat: every pair that differs ran other chains. Each campaign's reading is its own
run. Comparing them as repeats is the mistake; comparing the chains is the test, and the tool makes it.

## The eight runs at 1,024 that did not reproduce (1057)

1057's screen ran 189 runs of 192's central laws again and 8 did not reproduce the dex to the bit, all on a bcc or fcc
start, each reading more moves than recorded. The dex of 23:53Z shows why for 6203e95e532e: its run `367f6528…`,
recorded by study 191 on the 9th, carries 7,864,320 moves on seven chains and **5,898,240 on fcc**, three quarters of
the way through its last chunk (x128 then x256, 30 sweeps declared), yet says the chain completed. Run again here on
rust (38.6 s), the run reads 7,864,320 on every chain, fcc included, in the same two chunks; stopped inside its second
chunk and resumed from what it saved (as a preempted worker does), it reads 7,864,320 on every chain again. The record
is short, not the replay: no path of today's code leaves a chain three quarters through a chunk and calls it complete.
Across the dex, 176 of 11,961 runs of three chains or more have chains off the moves of the rest, 367 chains: 161
in seeds their budget ended (a chain cut at its own room, as designed), 25 at exactly a half or three quarters of the
rest, and 181 other fractions of it. The
screen is right to leave such seeds out; a record of 191's that a run of today cannot repeat stays a prior record, as
every reading before 192 is.

## A chain's seconds

The same dex has 4,456 of 95,670 chains that ran with no time recorded, most of them in campaigns 7 and 8 at small
sizes (C8 at 64: 746, C7 at 64: 413, C7 at 256: 305). In the bundle of 23:40Z, 29,706 such chains, ended every way
a seed ends (14,681 completed, 7,587 at the ceiling, 5,579 at the mean-degree cap). The cause is in the engine's
record, not the fleet: the engine times a chain for the chunk it runs, and a chain carried through a chunk (it hit the
cap in an earlier one, or the run's empty chain had ended it) records 0 s for that chunk. The compact evidence keeps
the last chunk's record, so the study's tables read 0 s for a chain that ran for minutes. The run itself sums each
chain's seconds over every chunk (`rung_terminal.timing.chain_seconds`) and the analyzer keeps the sum in the seed's
reading (`chain_mixing.chain_seconds` in `measurements.metrics_json`).

- `reporting/study_tables.py`: a chain's seconds are the summed seconds from the seed's reading where it has one, the
  last chunk's where it does not. The engine, which is frozen, is not touched; the compact evidence is not changed.
- The register's "the run's cost" says so. The cost readings of 1061 to 1064 (the floor's 47.9 h on 87.4 h of chain
  time) were made on the old seconds and read low where chains ended early; the next bundle's seconds are the ones to
  price 193 on.

## The slot thrash

In the bundle of 23:40Z, 42,326 attempts were stopped as `preempted_fleet_mode` (49.4 wall-hours, 777 jobs, a median
2.8 s after they began, 20,256 of them at 16,384), all of them runs of the blind campaigns 1 to 4, between 13:00Z and
21:00Z, rising to 6,077 in the 18:00 hour. Of the 42,315 that another attempt began within 30 s of, 40,681 were
followed by a run of campaigns 1 to 4 again: the freed slot went back to the blind draw it was taken from.

The cause, reproduced by a test: when a zone leads, the fleet owes a slot to every queued run of its zone campaigns
(`scheduling/pressed.py::makes_room`), but the focus puts the runs of a zone's laws it has left behind
(`operations/focus.py::_behind`, priority raised by `BEHIND`), and a worker claims a run set behind only after the
blind draw (`work_groups`: earlier laws' leftovers, the last tier). So a blind run gave its slot, the freed worker took
the blind draw again, and within three seconds the next blind run was told to give its slot for the same run. Owed
runs could also be ones no worker can claim at all (a closed campaign, a campaign with no workers, a law in an end
state).

- `scheduling/pressed.py::waiting`: a run is owed a slot only where a freed worker would take it first: its campaign
  active and with workers, its law not in an end state, its next attempt due, and for a zone's run not set behind.
  What the press says (`SAID`) has the sentence.
- The bundle cannot show priorities, so the test reproduces the mechanism and the fleet confirms it: after 1065,
  `preempted_fleet_mode` attempts on blind runs while a zone leads should fall to the few a zone's own runs need.

## The tests

- `tests/unit/test_a_repeat_reading_says_why_two_readings_differ.py`: other seeds are two runs, not a repeat; the same
  seeds run longer is another run length; a chain seen again counts in each folder; readings that agree are not
  counted and an untimed chain is.
- `tests/integration/test_a_chain_s_seconds_are_every_chunk_it_ran_postgres.py`: a chain that hit the cap in an
  earlier chunk keeps the seconds it ran; a run with no reading keeps its last chunk's seconds.
- `tests/integration/test_study_188_s_fleet_runs_every_queued_run_while_a_zone_leads_postgres.py`, a new test: a
  zone's run set behind takes no slot, and the freed worker takes the blind draw, as the room was owed. It fails on
  1064.

## What the operator does

Apply it; nothing else. On the next bundle: the `preempted_fleet_mode` count on campaigns 1 to 4 while a zone leads,
and the chains with no time.

## Verification

5413 passed, 41 skipped in 1816.62s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.85s (0:03:03)
