# Build 960: the operator's points of 2026-12-05, a push row one set of seeds, a law's graph counted to a million

**Type: the operator's points: the push table and the law page read as one, the census of a law's readings to
1,048,576, study 186 closed and the plan turned to a cleaning round before 187**. Made on 959. One frozen source moves,
`scaleflow/one_shot.py` (re-anchored: `tools/science_freeze.py --write`, 78 frozen sources), and only for sizes above
262,144: no output of a law moves at the sizes the record holds (`tools/outputs_of_a_law.py --against` 959's record,
on a worktree of 959 with its calibration table: 0 changed). The schema is the same, no decision rule moves,
`tests/fixtures/committed_readings.json` is not moved, and the dex's science (`reporting/science_contract`) is the
same: the census module, which the starts' fingerprint hashes, is untouched. The analyzer's identity hashes every
frozen source, so a host on 960 runs the analyzer's benchmark once again, as after any re-anchor.

**Asked** (2026-12-05 09:33, with two pictures of 186's pages and its bundle of 08:26Z): why the push row at
N=16,384 words its time otherwise, and memory in the same lowest-to-highest style ("we want consistency everywhere as
much as possible"); why triangles and squares a node stop at 262,144; what the bundle shows and whether the new starts
add anything; and a clean 187 after a deep review, about classing and zoning with the dex, the run without a dex after.

## The row at 16,384: why it said "about 3 min"

Two faults, one under the other. **The words**: the page wrote a span from a size's fastest seed to its slowest, but
when both ends printed alike (`placeSpan`: "3 min" and "3 min") it wrote "about 3 min" instead, so only a row whose
seeds fell inside one minute looked otherwise; the same helper made the countdowns ("about 4 min left"), and a row with
no window fell back to "about" an average. **The counts**: each column of a row read other runs. The time read every
whole seed of the law at that size in any campaign (`push.seed_windows` over `push.run_rows`); the bundle's chains
hold this law (the central law of zone 10) at 16,384 from campaigns 5 (three seeds), 10 (two) and 11 (one), each
seed's chains 60 to 108 s. The seeds column read the push campaign alone where it climbs (`push.runs(prefer=)`): 2.
The push itself counts 3 there, its two and the seed campaign 11 ran under the same execution
(`kept_runs.elsewhere`). The memory was one number, the largest peak of any attempt that exited cleanly
(`push.sizes`, `MAX(peak_rss_bytes)`), and a "run" row's seconds the mean of those attempts, a seed half run
included. The bundle carries no jobs or attempts, so which two seeds' times fell inside one minute is not read here;
the words are why only that row read "about".

**What 960 does.** One rule picks the seeds (`push.counted`, its words `push.COUNTED_WORDS`): where the push climbs,
its own campaign's seeds and those it keeps from another campaign under the same execution (matched by `job_id`, now
in `run_rows`); elsewhere every seed of the law, one run a seed, the furthest on. `law_place.reading` and
`push_ladder.forecast` give those rows to `seed_windows`; `push.runs(kept=)` counts the same ones and marks each kept
seed, so the seeds column says which campaign ran it. A window now carries `memory` (`push.memory_windows`,
`push.MEMORY_WORDS`): a seed's peak is the largest its attempts held (`run_rows`' new `peak`); at a size it ran, from
the smallest seed to the largest; above, priced as the time is, from every size it ran, each step held between N and
N squared (`MEMORY_LEAST`, `MEMORY_MOST`); a size that ran with no peak recorded has none and is not priced over.
`push.cost(windows=)` reads every row from its window (`seconds` the typical, `peak_bytes` the largest,
`typical_bytes`, `runs` its seeds, `core_hours_spent` their sum), so the table has no second count beside it;
without windows it reads `push.sizes` as before. The page writes time and memory alike on every row, run or
priced, lowest to highest (`placeSpan`, `placeBytesSpan`), one more decimal where the two ends would print alike
("2.5 to 3.5 min"), a size of one seed as "8.9 to 8.9 h"; the memory's growth column reads its window as the time's
does. The countdowns lose their single-number fallback. The line under the table named a price the column did not show
(34.2 GiB against 31.1 in the picture): the reach (`depth_reach.price`) asks for the largest peak grown by the last step
and a tenth more kept in hand, and the line and the push buttons now say so.

**Left for 962**: one price of a seed's memory for the table and the reach (it decides a push: with the operator's
word), and the other pages that show a seed's time or memory (the Dex page's working table, the system pages' peaks).

## Triangles and squares a node above 262,144

The census that counts them (`measurements/structure_census.py`: the clique census, k-core and the square count)
carries a default ceiling of 262,144 from when it was written. The calibration's own census asks it for 1,048,576
since 531 (`calibration/structure.py`, `LIMITS_BEFORE_531`); a law's readings never did. Measured on the sandbox at a
million nodes, the whole census with the counts took 51 s and the process peaked at 3.1 GiB on a random graph of mean
degree 19 (7 s without them), and 8 s on a bcc lattice (2 s without); at 2,122,416 nodes of bcc, 17 s and 3.3 GiB. The
calibration's `resources/memory/census_memory.json` has the full census, the gap included, at most 4.8 GiB and 290 s
at 1,048,576. Next to a seed's 9 hours there, it is nothing.

**960 counts them to 1,048,576 in every chain's census** (`one_shot.COUNTED_TO`, passed as the census's
`clique_max_n` and `square_max_n`), not by editing the census module: the module is hashed whole into the starts'
fingerprint (`calibration/start_reading.sources`), which is one of the parts of the dex's science
(`reporting/science_contract.parts`) and of the lock printed in `docs/agent/HANDOFF.md`. Editing it would make dex 186
another science for 187. **What moves**: only readings above 262,144. At 1,048,576 each chain's census gains its
triangles, k4 and k5 (inside the clique count's budget), largest clique (inside its search budget), degeneracy and
squares. Their readers there: the law page's plots A3 and A4 and its census table; `scaleflow/flow.rung_summary`'s
means; `observability/space_score`'s local check between the two top rungs (a chain whose counts a node move between
262,144 and 1,048,576 can now read as no space there) and `observability/starts_reading`'s structure fate at that
size. No decision rule reads them above 4,096 (`decisions/steady_chain` reads squares at 1,024 and 4,096; the
structure gate reads the gap and the diameter). **What stays**: squares past the module's work budget (200,000,000
wedges, about mean degree 20 at a million nodes, so a law's random start may still lack them there, and the page says
so); 4,194,304, where the count, plain Python sets, would need about four times the million's memory on top of the
probes, so it is measured on the host first (963); the gap at 65,536. Seeds read at 1,048,576 before 960 keep their gap,
and the page says "not counted on this reading: read under an earlier ceiling". The page takes the ceilings from the
server (`law_place.census_limits`, the reading's `census`), its own default the same numbers
(`tests/unit/test_a_law_s_graph_is_counted_as_far_as_the_calibration_counts.py`), no ceiling written into its text.

## 186 on its bundle of 2026-12-05 08:26Z

Read by `tools/study_compare.py` against the same files as 959 (dex 186 of 00:16Z, 185's bundle of the 3rd, dex 185
of the 4th at 07:55Z): **the same as 959 judged**. P1 holds (37,332 of 37,332 chains to the bit; 14,736 more the same
under an execution recorded otherwise; 536 run here alone); P2 fails on the same 149 starts (2,371 of 2,520); P3 on the
same 8 laws (307 of 315); P4 holds on nearly twice the decisions (11,132 of 11,151 the same, 5 under 942's price, 14
still deciding, 0 apart); P5 fails on the same one zone (18 of 19 centres, 73 edges, none further than a step).

Between 00:47Z and 08:26Z no zone, edge or class was added (29 zones, 113 edges, 128 classes in both); decisions went
from 7,768 to 14,588 and chains from 228,964 to 341,180. The time went to the push and the blind draw: 1,148 new laws
(2,640 in all, 319, 316, 235 and 279 by batch), none of them past 4,096 yet; finds 478 to 483. The five new finds are
blind: one makes a ring from empty and from random to 65,536 (batch 2, d 1.03 at mean degree 2.0, score 19), four keep
an fcc or bcc lattice still (d 2.9, score 1; one done at 65,536, three at 16,384 on a longer chain). None grows a space.

## The ladder and the ring beside the read-in (campaign 12)

The read-in's 335 laws (334 run) from four starts each, empty, random, ladder and ring, 64 to 4,096 on seeds 0 to 2
(`operations/beside.py`, steering nothing); 310 laws read at 4,096 by 08:26Z. Each start's state is the conditions
module's own (`conditions.of_start`), from the bundle's `rung_readings` (the means over seeds), `readings` (each seed)
and `chains` (ended at the cap, final mean degree). The ladder and the ring are not lattices in its rule, so they are
read as empty and random are: full, empty, a line, another, or dark (no probe reads a dimension).

| start | dark | a line | empty | full | another | one state on all three seeds |
|---|---|---|---|---|---|---|
| ladder | 229 | 60 | 17 | 3 | 1 | 294 of 310 |
| ring | 193 | 56 | 59 | 0 | 2 | 306 of 310 |

The ring's line is the ring kept: 52 of the 56 hold mean degree 2.0 within 0.05, though each moved edges; 16 of
the ladder's 60 hold its degree 3. Against the read-in's classes (`law_class`): the 310 laws fall in 114 classes, 75 of
one law; of the 39 with more than one, 33 read the same pair from the new starts in every law, and 6 are split,
setting 8 laws apart, 4 of them reading otherwise on different seeds. So about four laws gain a distinction that
holds. The same campaign's empty and random give the read-in's word for 306 and 294 of the 310 laws, its chains ending
on the read-in's edge count and accepted moves in 80% and 77% of those compared: a small check that the words come again. Their cost by the
chains' own time: 4.8 chain-hours (ladder 1.45, ring 1.10, empty 0.98, random 1.23). **They add almost nothing a class
does not already say**: they stay out of the class key, and 964 does not run them beside 187's read-in.

## The road to 187, as the operator asked

Agreed with them: 186 is closed (the runs under way end, the push stops before the central law's 4,194,304 rung, the
recompute stays unpressed: its 79 chain-hours serve the paper's large-N claims better on the contender build); a deep
review and cleaning before 187, so 187 runs on the build the paper describes and starts in the new folder the schema's
cleanups need; 187 about classing and zoning with the dex given, its committed design already asking whether a zone's
edge found on seeds 0 to 2 is found again on seeds 3 to 5; the run without a dex after it, as its own study. "Cannot
be improved any more" is not a thing a review shows: the known faults in classing and zoning are fixed first (961: a
law's conditions from its longest chain), then 187 measures the mechanism. The plan, 961 to 966:
`docs/agent/NEXT_BUILD.md`.

## For the operator

- **Merge 928 to 960**, in that order.
- **Close 186**: let the two seeds at 1,048,576 and the control's seed at 4,194,304 end, press stop pushing before
  the central law's 4,194,304 rung, leave the recompute, and send its last bundle to 961. Keep
  dex_186_2026-12-05T00-16-12Z: it is 187's record.
- **960 on 186's folder** is safe: its pages read the new counts at once; its 1,048,576 seeds read before it keep
  their gap and say so.
- **Two questions** (`docs/ROADMAP.md`, "Questions for the operator"): the order of 961 to 964, and one price of a
  seed's memory for the table and the push.

## Tests

`tests/unit/test_a_push_row_reads_one_set_of_seeds.py` (16,384 as the push saw it in 186: its two seeds and the one it
keeps counted, three of another campaign not; memory spans run and priced; the table's rows their windows),
`tests/unit/test_a_law_s_graph_is_counted_as_far_as_the_calibration_counts.py` (every chain's census asked for the
ceiling on a law run here; the page's ceilings the server's), `tests/ui/candidate_smoke.js` (every row lowest to
highest, no "about", the reach's tenth, a count's ceiling and a size read under an earlier one).

## Verification

4703 passed, 41 skipped in 1431.41s (3 lanes at once)
