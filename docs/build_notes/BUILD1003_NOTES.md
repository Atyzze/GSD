# Build 1003: the dispute protocol, and the heal of dex 187 read in a folder of its own

**Type: a change to what a dex holds of a reading read in, a tool that reads a record against its run again, and a
design that draws no law** (the plan from 1002, `docs/agent/PLAN_1002.md`, T9; the operator's notes of 2026-12-07
16:57: "it needs self healing capabilities in case of a dispute, a clear protocol on how to select which data to keep
and which to rerun/invalidate as incorrect/outside of established previous tolerance windows"; and 11:49: "only oce
that is confirmed ... will we after importing testing our old dex again", so the heal runs in a folder of its own,
never 189's). Made on 1002. No engine, no schema, no rule of a run changes; what a folder writes of a law read in
from a dex grows by one decision.

## What changed

**One rule for a reading read in** (`dex.DECISION_RULE`, `dex.with_decisions`). At every write of a folder's dex each
law read in from a dex carries in its trail (`trail.read_again`, 1002's `gsd-law-trail-1`) the decision its run here
came to: **kept** where its runs here are the record's to the bit (the dex check's `confirmed`) or where the folder took
the dex as recorded and did not run it again (`carried`), **healed** where the record carried no verdict and a run here
read it again (`read`: the reading here replaces the record's), **invalidated** where a run here at the record's own
length differs from it (`denied`), **run again** where the record holds no chain to compare (`unmatched`), and
**owed** until its law has read here; with the record's name, the chains agreeing and differing, the sizes and whether
the record was prior. Tolerance windows are a class's (1008): a class has no boundaries yet, so no decision reads one.

**The heal reading** (`operations/heal.py`, `gsd-heal-reading-1`; `tools/dex.py heal <record> <healed>`). Each seed
of the record (a law, a size, a seed) read against the runs of the same seed here, its chains matched by start:
**verified**, **healed**, **differs**, **refused** or **unread**, in the words of 187h's criterion, committed before
the run. A seed here is judged by its last run (a size refused at its first length is continued once from its own
saved state, 991), and compared at the record's own length wherever a run here has that length: in dex 189, 630 of
16,968 chains of a seed are held twice, the first run and its continuation (246 certified then refused, 233 refused
then certified, 151 certified at both lengths, the seed continued for another chain's sake). It counts H1 (no run
here at the record's own length with a counter apart, a seed refused here included) and H2 (no zero-temperature
seed certified at its first length here and longer than the record), names the laws whose eight words at N=4,096 (the
criterion's class) read otherwise here than in the record, on the same basis on both sides, and prices the rest: each size's unread seeds at the record's own seconds, made on
the host that ran it, scaled by the work (`work_units`) the seeds read here took against the record's work of them,
so this machine's speed does not enter the price.

**A design that draws no law** (`focus.draws_none`, `study_design.start`): a design with no campaigns, a law budget of
0 and a dex entry begins its focus from the dex's entry, and the study's first campaign is the focus's at N (the
sandbox start of 1002 stopped at `main.py`'s run for want of one). The heal of dex 187, **study 187h**
(`study_187h_design.json`, its criterion `study_187h_criterion.json`, H1 and H2), is the first: dex 187 in the import
folder before the start, read in as unverified prior (997), every law run again on the record's own seeds under
today's rules. The design and the criterion named a tool that was not made (`tools/heal_reading.py`); both now name
`tools/dex.py heal`, before any run, so `tests/fixtures/committed_readings.json` moves for `study_187h_design.json`,
`study_187h_criterion.json` (its `design_sha256` with it) and `studies.json`.

## The heal of dex 187, a dry run

Study 187h started on this tree in a folder of its own (`.study_heal`, a schema of its own, two workers, an hour),
dex 187 in its import folder, read in as unverified prior (376 laws), and stopped clean at its wall; the folder's dex
(`dex_187h_2026-12-07T19-51-08Z`, written in 12 s) holds the 75 laws whose check had come in. `tools/dex.py heal` on
dex 187 against it (13 s): 29 of the record's 376 laws read here, 258 of its 7,495 seeds, every one of zero
temperature (the dex check's order).

| N | read here | verified | healed | differs | refused | unread |
|---|---|---|---|---|---|---|
| 64 | 87 | 22 | 59: 26 ended sooner, 27 refused at their first length and certified on their continuation, 6 certified and continued with their rung | 0 | 6 | 1,223 |
| 256 | 72 | 22 | 29, all ended sooner | 0 | 21 | 1,244 |
| 1,024 | 51 | 24 | 27: 24 sooner, 3 longer | 0 | 0 | 1,265 |
| 4,096 | 48 | 26 | 22, all ended sooner | 0 | 0 | 1,274 |
| 16,384 to 1,048,576 | 0 | | | | | 2,231 |

**H1 holds**: of the 166 seeds with a run here at the record's own length, no chain differs in any counter, the
refused ones included. **H2 holds**: no zero-temperature seed certified at its first length here ran longer than the
record: of the 36 healed longer, 8 (6 at 64, 2 at 1,024) were certified at their first length and ran on all the
same with the rest of their rung, and 28 were refused at their first length and certified on their continuation. The 27 refused are not at rest
(`NOT_AT_REST`, 6 at 64 and 21 at 256) even run on from their own saved state: the record's readings of them are not
taken and nothing replaces them. As 997's T8 had it on its sample, today's rules end most runs where 969's did or
sooner: the work here against the record's is 2.45 at 64 and 1.93 at 256 (the continued runs), 0.77 at 1,024 and
0.57 at 4,096.

**Classes**: at N=4,096, the criterion's class, 15 laws read here beside the record's reading of them, 14 with the
same eight words and 1 with another (200411c14202: tesseract dark in the record, another here). None read 16,384 here,
so no class settled at both sizes is compared yet. The tool's first reading set the record's words, settled at
16,384, against the words read here at 4,096 alone, and counted 8 changes of 15 where the record had left tesseract
unsettled at 16,384: it now compares like with like (`heal.class_changes`, `words_at`).

**The heal priced for the host**: the unread seeds at the record's own seconds, made on the host, scaled by the work
here where any was read: about 157 core-hours, 9.8 hours on 16 workers, 141 of them at 16,384 and above, where nothing
was read here and the record's seconds stand. If those sizes end as much sooner as 4,096 did (0.57 of the work),
about 96 core-hours, 6 hours. Every number here is a progress reading (the criterion's `passes`): the record read
whole is the heal's end, on the host when the operator says.

**Found on the way.** The dex check read the fields a run again must reproduce from `dex.RUN_AGAIN`, and 1003's
decision word took that name (`dex.RERUN` now); a module's top now sets each name once unless it builds the name up
from itself (`tests/unit/test_no_module_sets_a_name_twice.py`). The zone search's campaign and the push's took the
design's first campaign as their anchor, and a design that draws no law has none: both are now made from the design
alone (187h would have stopped at its first zone or press on the host). A study of a record has an id with a letter
(187h): the register of studies and the list of designs order ids by their number, 187h after 187
(`study_design.study_order`), where the register had been sorted as integers and a design's id taken for the newest. In dex 189 the time at N=64 (1.67
core-hours of chains) is larger than at 256 to 4,096 together (1.21): laws that fill the graph to the cap at 64 run
1.7 million moves a chain, 29 s each, and of the 542 chains refused at 64, 528 are at the ceiling (for 1005's fleet
order and 190's design).

## The tests

`tests/unit/test_a_record_read_again_is_verified_healed_refused_or_unread.py`: each verdict of a seed; a size counted,
what differs named, the rest priced by work and not by this machine's seconds; a seed continued past its first length
judged by its last run and compared at the record's; only the healed folder's own runs read as run here; a class that
changes named on the same basis on both sides; each law read in holding its decision.
`tests/unit/test_no_module_sets_a_name_twice.py`: no module's top sets a name it already holds. `tests/unit/test_study_187h_reads_dex_187_again_and_draws_no_law.py`: the heal draws no law, its criterion
on its design. `tests/integration/test_the_heal_of_dex_187_draws_no_law_and_reads_the_record_again_postgres.py`: the
design started in a folder, the focus's two campaigns alone, the zone search's and the push's campaigns made from it,
a verdictless dex read in as prior with every law to run again, each owing its run here in its trail.

## Verification

5043 passed, 41 skipped in 2098.68s (3 lanes at once)
