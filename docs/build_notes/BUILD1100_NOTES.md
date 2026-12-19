# Build 1100: a run ends only once its floor is met; the floor's audit reads as the floor holds

**Type: a fix of what the fleet runs.** Made on 1099. It changes how a run ends at its ceiling while a smaller size of its law still runs, so it touches a frozen
source (`scaleflow/one_shot.py`) and the freeze is written again. 1106 is the build to apply; nothing running needs this one.

## The ceiling waits for the floor

The floor's rule (`scheduling/run_length_floor.RULE`): a run the certificate passes below its floor runs its next doubling, "and so does one while a smaller
size of its law from that size is still queued or running". Under the ceiling 1098 kept it; **at the ceiling it did not**: a run whose certificate passed at
its ceiling asked its floor, heard "waiting", and ended "completed" anyway (the outside review of 2026-12-18, its check 15; run again here on 1098 with law
325cfbd9 at 1,024: asked three times, waiting three times, ended "completed" at x4).

Now the ceiling gives way by one doubling while the floor says wait, and the run goes on; a seed whose smaller size never ends is ended by its budget, as the
rule says, never "completed". `tests/unit/test_a_size_runs_no_shorter_than_a_smaller_size_of_its_law.py` holds both: a run that waits twice at its ceiling ends
completed one doubling past it, its floor read three times; a run whose smaller size never ends ends at its budget.

## A floor file that cannot be read is unknown

The child reads its floor from a file the worker writes every 15 s. Where the file could not be read, 1098 answered "nothing waiting", so a run could end on
a read that failed; the worker itself writes "waiting" when it cannot read the database. Now an unreadable file reads as waiting too
(`run_length_floor.asker`).

## A campaign's own floor is kept

`study_design.lengths_agree` reads `limits.run_length_floor_from` from the design and from each campaign, but `campaign_spec` merged the design's limits
alone: a floor one campaign named passed the check and was dropped (check 17). Now a campaign's `limits` are merged after the design's. No committed design
sets limits on a campaign, so nothing that ran moves.

## The floor's audit, as the floor holds

194's S5 found 17 sizes "missed". The floor is per law and seed: a seed's longest chain against the most any seed of the law ran at a smaller size. S5 keyed by
law and chain, so a chain that stopped before the rest of its seed counted as a miss. In all 17 the seed's longest chain met the floor to the move: 12 chains
of four laws, all lattice starts, stopped a chunk or more before the rest of their seed, and 5 of three laws were ended by their own room in the seed's budget.

`run_length_floor.audit` reads a bundle's chains as the floor does, from the size the design names, and splits every seed short of its floor four ways: ended as
the floor allows (budget, frozen, the cap), never certified, ran before its floor was recorded, missed. `tools/floor_audit.py <bundle>` prints it; on 194's last
bundle, from 1,024:

    304 of 8,322 seeds of a law from N=1,024 on ended with their longest chain short of the most a smaller size of the law ran
      268 ended as the floor allows
      36 never certified
      0 ran before its floor was recorded
      0 missed

195's reader takes its floor bar from this audit (1106).

## Outputs of a law

`tools/outputs_of_a_law.py --write` on 1099, then `--against` on this tree: nothing moved. The anchor law runs with no floor, and the change acts only where a
floor says wait at the ceiling. The science freeze is written again for `scaleflow/one_shot.py` (`tools/science_freeze.py --write`).

## Verification

5630 passed, 41 skipped in 2156.66s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.53s (0:03:03)
