# Build 1093: study 194 takes dex 193 in, runs every law of it again and compares it

**Type: a study's design, criterion and reader; how a dex read in is run again; what a dex writes of a reading cut short**
(the operator, 2026-12-16 15:15: "leave import empty?? but dont we want to fix the dex and test importing/verifying it
again in study 194? why are we not using the dex? without a dex it'll just do another 10k blind draws ..."). Made on 1092.
What 193 runs does not change: no design but 194's sets the new knobs.

1092 had left the dex out of 194 to keep the study from getting stuck, and had not asked. 194 draws nothing blind, then
and now: its design lists its laws.

## What was wrong with the dex

Read from 193's dex of 2026-12-16 09:14Z and its bundle of 09:26Z (710 laws):

- **Its check stopped early.** When 193 took dex 192 in, 293 laws were held as recorded and 321 ran again. 47 of those
  reached N=16,384; 272 stopped refused, 181 of them at N=64 and 59 at 256. One start not at rest after one longer run
  refused the size for all eight. In 187 of the 272 the start from empty was fine and others could have gone on.
- **"Confirmed" did not say up to where.** 418 laws read confirmed: the largest size whose chains matched was 64 for 181 of
  them, 256 for 60, 1,024 for 49, 4,096 for 33 and 16,384 for 95.
- **Readings cut short.** Of the 132 readings at 65,536 it took over from earlier studies, 97, one a law, have a start whose
  run was shorter, in moves a node, than the shortest run certified for that start at a smaller size; at 16,384 it is 32 of
  835, at 4,096 26 of 1,074, above 65,536 5 of 9. 193's own at 65,536: 2 of 96. Law 23b6's readings from 65,536 to 1,048,576
  are among them: 240 moves a node, where it ran 1,920 at 16,384.
- **Little of it read deep**: 222 of the 710 laws at 65,536 or more in any study, 93 by 193 itself, 46 with no reading.

Nothing recorded was wrong chain by chain: no law differed from its record.

## What changed

- **194's design has a dex** (`study_194_design.json`, `dex`): every law of it runs again to 65,536 on the seeds its record
  ran it on, so a run here meets the record's; none is taken as recorded (`focus_plan.search.check: "every law"`).
- **Each start climbs on its own certified seeds** there too (group A, the list's gates). The operator's word of
  2026-12-08 10:16 stands, no tolerance in classifying for a chain not at rest: such a start has no reading, and a law with
  a start unread has no class. What ended is that it took the other seven with it.
- **The check ends in no zone** (`dex_check.keep` under `focus.by_hand`): no zone chosen, no one reading a zone, no
  reading one size up, so nothing can wait on them; nor is a law run once more on its record's longest chain, which would
  put a longer run under sizes already read. Every record holds the first, shorter run beside it, and that is compared.
  The dex goes first, the list runs on the workers it leaves free.
- **A confirmed law says up to which N** (`dex_check.matched_to`), on the Dex page's check card.
- **A reading cut short gives way** (`dex_readings.floor_from`, `register.on_the_floor`): where 194 has read the law at that
  size itself on a run at least as long, the reading read in is left out of the dexes it writes; where it has not, the
  reading is kept and marked, and the law's page names the sizes. A start run longer below than it needed, as 193's heal
  step ran some ten times longer, cuts nothing short. No chain is left out and nothing recorded is rewritten.
- **The list is 350 laws** (`study_194_laws.json`): 1092's without the 79 it had drawn from the dex, which all run again now.
- **The Dex page**: the strip is the import, the re-run, then a step a size, over both; the skip rule is judged on the 838
  laws no study had read at 65,536, 350 of the list and 488 of the dex.
- **The criterion, a third time** (before any start; 1092's kept as `_2` with its design and list): S1 on those 838 laws, its
  rule and bar unchanged; S2 to S5 as they were; **S6** no law of the dex differing from its record on a chain of one seed
  and one length; **S7** at least 3 in 4 of its laws read here at 65,536 (the builder's bar).

## What it does not do, and why

- Where the start from empty is itself not at rest, the law still stops, whatever its other starts do: 85 of the 272. The
  engine climbs on that start. 194 names them (S7); to change it is the operator's call.
- A law read in is written into 194's dexes only once it is compared, which is once it has read 65,536 or ended. A dex
  written on the way holds few of them; 193's stays the whole one until then.

## What it costs

From the worker time of 193's own ladder runs, its heal step's left out: about 450 worker hours for the dex's laws (0.49
hours a law at 65,536 on three seeds, 0.09 at 16,384, the 93 laws it ran there standing for all 710), more if many of the
laws that stopped early need their longest runs. The list: 160 as 1092 priced it, 270 if its laws cost what the laws that
reached 16,384 and above did. So 610 to 720 in all, about what 193 took (625), the dex's first.

## Outputs of a law

None move: no engine, probe or estimator source changed. `tests/fixtures/committed_readings.json` holds the new design,
criterion and laws, and the three they replace.

## Started in the sandbox

- **The whole dex 193 read in at the start**: 710 laws, every one to run again, none held; the strip and the list at 1,060
  laws, 838 of them judged. Stopped after five minutes.
- **Three of its laws that 193's check had stopped at N=64**, cut out of it into a small dex, followed to the end on two
  workers: all three climbed to 65,536, on the 3, 3 and 5 starts that came to rest at N=64, and all three were confirmed, on
  another CPU than the host's: two up to 16,384, one up to 65,536 (there the record's runs are cut short or missing, so most
  chains have none of their length to be compared with). Then the check ended, no zone was taken, nothing was bought, and
  the workers went to the list.
- **Three faults found there and mended.** The check ran each law once more at N=64 on its record's longest chain, after its
  ladder had ended, and one law ended refused by it though its ladder had run whole: 194 buys no such run. A dex written
  there kept nine cut-short readings beside the folder's own: on the mended code two more laws, run to the end, let seven
  give way. And two of the three it still marked were long runs, called short since a smaller size had run longer still: a
  run is now measured against what its start needed below, not against the longest it was given.
- `tools/study_194_reading.py` read S1 to S7 off the tables it made.

## The tests

- `tests/unit/test_a_reading_cut_short_of_a_smaller_size_gives_way_to_this_folder_s_own.py` (new): which readings are cut
  short, when one gives way, when it is kept and marked, and that a folder's own never goes.
- `tests/integration/test_study_194_starts_its_list_and_the_focus_starts_nothing_by_itself_postgres.py`: a small dex read in
  under 194's design: every law proposed though its science and host are this folder's, the dex ahead of the list, two
  laws confirmed and one of another length compared with nothing, then no zone, no purchase, and the fleet on the list.
- `tests/unit/test_study_194_lists_its_laws_and_was_committed_before_it_starts.py`: the dex's entry, the list without its
  laws, the third criterion on its hashes, S6 and S7.

## What the operator does

Stop 193 (its folder kept). In a new folder on 1093 put `dex_193_2026-12-16T09-14-54Z.tar.zst` alone into `import/`, then
`uv run python main.py run --allow-host <host> --study 194`. Send its bundle when the Dex page says most laws are read at
65,536, or sooner for a progress reading.

## Verification

5567 passed, 41 skipped in 1847.58s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.11s (0:03:03)
