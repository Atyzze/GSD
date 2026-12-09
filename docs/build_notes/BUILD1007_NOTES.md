# Build 1007: the handover, with 189's overnight reading; a study is a number

**Type: the handover** (the operator, 2026-12-08 07:10: "perhaps this context has grown big enough and with the new
build having started from scratch, a hand over built now is in order, it comes with an analysis and guidance from our
latest study data"; 07:17, on the heal written as 187h: "a study is supposed to be just a number yes, suddenly having
a letter in there is not desired"). Made on 1006. No engine, no schema, no rule of the fleet changes: the documents
for a cold context, a study id held to a number, and one more line in 189's reader.

## What changed

**189 read overnight** (`docs/agent/STUDY_189_READING.md`; the bundle of 2026-12-08T06:00:18Z, 17.4 hours on 998,
65,726 seeds). The fleet never stalled: no seed went more than two minutes without another ending, and the two
minutes were the bundle's own pause, where P7 reads 422 queued and none running. Half its 89.7 engine-hours (41.3)
went to mapping the neighbourhoods of frozen laws, 14 of the 16 the focus mapped, which 1004 parks. No law grows 2, 3
or 4 dimensions from nothing: 855 of 866 finds score on a start they kept, seven make lines. 835 laws in 27 classes,
every law's words the same as at 15:53, every class's number not (C1 then is C4 now): 998 classed nothing, so
its dex's class register is empty and a bundle carries none. The dex of 05:41:57Z first arrived as text (the upload
asked for an encoding); sent again inside an archive of its own, it came whole, 812 laws in 26 classes numbered as
the bundle's reading numbers them.

**The handover.** `docs/agent/PLAN_1007.md`, the plan from 1008 (a class that keeps its number and the Dex page the
register; Top with the Explorer; the merge, on the operator's word; predicting before running), replaces
`docs/agent/PLAN_1002.md` from 1008, its 1007 to 1009 carried as 1009 to 1011. `docs/agent/HANDOFF.md`'s five minutes,
what is live and what waits are written for a cold context; the 1006 account and the old list of questions moved
unchanged to `docs/agent/HANDOFF_STORY.md`. `docs/agent/NEXT_BUILD.md` names 1008 and puts the newest readers first;
`docs/WHERE_WE_ARE.md`, `docs/HISTORY.md` and `docs/LESSONS.md` say the 8th.

**A study is a number.** `study_design.study_order` refuses an id that is not digits, `designed_studies` lists the
numbered designs alone, `design_for` finds none for another id, and a folder's first start refuses such a `--study`
("a study is a number"); a folder started with no design keeps the record's own kinds. The heal of dex 187 is study
191: `study_187h_design.json` and `study_187h_criterion.json` are `study_191_design.json` and
`study_191_criterion.json`, the id inside each 191 and the criterion's design hash the renumbered design's; its
question, words, H1 and H2 and committed time as they were. `studies.json` lists it after 190.
`tests/fixtures/committed_readings.json` moved: the two files under their new names and hashes, and `studies.json`'s
new hash.

**The seeds' end times** (`fleet_order.quiet_stretches`): where a bundle holds no runs table, `tools/study_189_reading.py`
reports the longest stretch with no seed ending and how many reach five minutes (`seeds_ending`): 2.0 minutes on the
bundle of 06:00:18Z, 1.3 on 15:53:20Z's, none of five.

## The tests

`tests/unit/test_study_191_reads_dex_187_again_and_draws_no_law.py` (renamed from 187h's): the heal's design and
criterion under 191, and a study a number in the register, the design files, `design_for`, `study_order` and a first
start. `tests/unit/test_the_fleet_s_order_is_said_once_and_read_from_its_runs.py`: the stretches with no seed
ending. The studies' own tests find each study by its number, not its place in the register.

## Verification

5069 passed, 41 skipped in 1931.56s (3 lanes at once)
