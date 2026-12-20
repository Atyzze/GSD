# Build 1107: every chain counts its own start's edges; study 195 committed again with two more zero bars

**Type: a record every chain keeps, read in the worker after each chunk, with study 195's design, criterion and reader written again for it.** Made on
1106. No engine source, no score and no decision changed, and no output of a law moved. This is the build to apply: study 195 starts on it.

The operator, 2026-12-19 14:23: "alright now make the builds please :)", and 14:24: "and agree with all recommendations", to the build map of that
afternoon ("Study 195: build map and final design proposal"), made on their question of 12:55: what else to record while 195 records new data, and what
would most benefit the class words. Its eight decisions were each taken as recommended (`docs/HISTORY.md`, "The operator's standing decisions"). 1107
records; 1108 reads, in shadow; 1109 waits for 195's dex and their word.

## What a chain records from 1107

| where | what | to |
| --- | --- | --- |
| each point of the course, for every start (the twin starts alone before) | `kept`: how many of the start's own edges the graph still holds; `lost_nodes`, `lost_most`: the nodes the lost edges touch and the most at one node; `new_nodes`, `new_most`: the same of the edges the start did not have; `giant_leaves`, `giant_max_degree`: the largest piece's leaves and largest degree; `accepted`: the moves accepted so far; beside the edges, largest degree, components, share, cycle rank, assortativity and diameter bounds of 1053 | N=65,536 |
| the end's point | `giant_degrees`: the largest piece's degree histogram | N=65,536 |
| `course.late`, a start | `start_lost`, `start_back`: the start's own edges the late window removed and put back | N=65,536 |
| the bundle's `chains` and the dex's chain rows | `start_counts` (the start's edges, the end's, the points read, the least ever held and when, the end's five counts, the late window's two), `largest_piece` (share, cycle rank, leaves, largest degree, degrees), `accepted_by_kind` (adds, deletes, double swaps), `artifact` (the run) | every size to 65,536 |
| the bundle's `readings` | `input_artifact`: the run each reading was made on, the `artifact` of that run's chains | every size |

Past 65,536 the course reads the edges alone, as before.

**How.** The course of a run (`observability/course.py`, 1053) is made general, no new reader beside it: `gsd-course-2`. The worker's child builds
each start's own graph again from its family, size and seed with the function the one-shot uses (`starts_of`), keeps it as sorted edge keys, and
counts against it at each chunk's end and at the end (`start_counts`). The child (`services/worker/child.py`) changed in three places: it builds
the starts, hands them to each point, and to the end. Nothing under `scaleflow/`, `engine/`, `engine_rs/`, `measurements/` or `decisions/` changed:
a chain's edge list was already in the worker's hands after every chunk.

**A graph is read again only where its chain accepted a move since the last point.** As first written here a chain that had ended was carried where
its edge count was the same. That can be wrong: a chain that ends inside a chunk after swaps alone has as many edges and another graph. Found on
reading the code again; the first trial below ran on that first form and broke no identity. The rule is now exact (a graph changes by accepted moves
alone, so the count of them decides), and a known answer holds it. A frozen start is so read once a run.

## The known answers, written before the reader was first run

`tests/unit/test_a_start_s_edges_are_counted_at_each_chunk_s_end.py`, 15 cases: a lattice no move touched (all kept, nothing new); k edges deleted;
k added; k double swaps (at most 2k lost and 2k new); an edge deleted and added again (whole); a random graph at the lattice's own degree (nearly all
lost); the empty start (nothing to lose, every edge new); a path, a ring and a star by their leaves and degrees; a chain read again only where it
accepted a move, among them the chain that ended inside a chunk on another graph of as many edges; a run paused before the counts were kept; the late
window; the counts read off the course; the starts built from family, size and seed; a real run of the child at N=256 holding the six identities on
all eight chains, its end graphs those of the same run made without the course; a run paused and resumed counting what the same run left alone counts,
an end carried from the last point being the end read.

## Study 195, committed again

| part | what changed |
| --- | --- |
| design, `study_195_design.json` | its name and `decided.when` say 1107; `decided.collect` says what each chain records beyond 1106 and on whose word. What 195 runs is as at 1106: the same 754 members, seeds, starts, sizes, budgets and rules. Its sha256 is now `238dc283e104dba00b03157e467c4762d16c09856f5d91e152b7f50f148ee964` |
| criterion, `study_195_criterion.json` | T7 and T8 added, both at zero; `reported.counts` says what the readers of 1108 will report beside them and judge nothing; committed again at 2026-12-19T17:00:00Z, before any chain of 195 ran on the host |
| reader, `tools/study_195_reading.py` | reads T7 and T8 and names the first twelve of each kind that fail; held by the science freeze, re-anchored |
| law list | unchanged |

`tests/fixtures/committed_readings.json` moves for the design, the criterion and `studies.json`: study 195 had not started, and a criterion is written
again only before its study's first start.

- **T7, every chain carries its counts.** Of the members' chains that ran, at every size to 65,536: none without its start counts or its accepted moves
  by kind; none breaking one of six identities; no law outside the list; no reading that names no one run. The identities
  (`tools/study_195_reading.IDENTITIES`): the accepted moves are the adds, deletes and double swaps; the end's edges are the start's plus the adds less
  the deletes; no more of the start's edges are lost than the deletes and twice the swaps; no more edges are new than the adds and twice the swaps;
  nothing is lost or new where no move was accepted; no more are lost than the moves and the net change allow. Judged at the first that fails.
- **T8, every stored mean is its seeds'.** Each start's stored mean and error of each probe equals, to its stored digits, what its seeds' readings give,
  a seed read at two lengths taken on its longer run. A start whose runs cannot be told apart is counted and not judged. Judged at the first that differs.

**What I take back.** The build map said T8 would have named 44 cells in 194. As built it names none there: 41,776 stored means and errors judged, 0
differ, 3,150 not judged. The 44 sit in starts with a seed read at two lengths, which a bundle of before 1107 cannot tell apart (checked on four of
them: 1c80685b70 at 1,024 triangular and 4,096 given, 25b53f40ee at 16,384 square, 262fda6921 at 64 triangular). From 1107 each reading names its
run, so in 195 such a start is judged. On the way the bar was tightened twice on 194's bundle: an exact tie in a stored error's last digit (0.15625
stored as 0.1563) and an error of 1e-16 where every seed reads 1.0 are not differences.

## The calibration table is the reader's own

`tools/behaviour_reading.py` refuses a bundle or a dex whose calibration table is not the one in force here, by the cells' hash, and refuses where no
table is in force (`table_refusal`): the words lean on the table's references, and without one they are read on nominal dimensions. Reading 194 so
had moved 73 kept cells to another word in my own first count of this afternoon, which the build map then corrected. The fleet's own reading
(`observability/conditions.py`) is not touched.

## The trial here

`main.py run --study 195 --workers 2` twice in a fresh folder of this tree, `dex_194_2026-12-18T23-20-51Z.tar.zst` alone in its `import/`
(`docs/agent/ENVIRONMENT.md`, section 9), the paired runs below beside it on the same two cores:

    first, 900 s, before the reading rule was made exact (bundle study_195_2026-12-19T16-27-42Z):
      the dex read in, 1060 laws; 181 seeds run at N=64; T1 holds so far, 59 of 59 members matching their record
      T7 holds so far: 1,448 chains, 0 without their counts or moves by kind, 0 breaking an identity, 0 laws outside the list,
        0 of 1,432 readings naming no one run
      T8 holds so far: 778 stored means and errors set against their seeds, 0 differ, 0 not judged
    second, 480 s, on the tree as released (bundle study_195_2026-12-19T16-42-30Z):
      the dex read in, 1060 laws; T1 holds so far, 19 of 19 members matching their record
      T7 holds so far: 480 chains, 0, 0, 0, and 0 of 464 readings naming no one run
      T8 holds so far: 491 stored means and errors, 0 differ, 0 not judged

Both are progress readings at N=64, where two cores get in the time. The same reader dry on 194's last bundle: T7 fails as it must, no chain there
carrying a count and no reading naming its run (92,927 chains, 90,274 readings); T8 as above. The folders and schemas are removed.

## What it costs, measured on 1106 and 1107 side by side

Eight seeds of dex 194, chosen from 194's own runs at each size (the first decile, the median and the ninth decile by engine seconds, and the one
at the 95th percentile by end edges, called densest), each run through the worker's child on an untouched 1106 tree and on this tree at the same
time, one core each, by processor seconds:

| size | seed of 194 | law | the run, s | the course, 1106 to 1107, s | more, s | of the run | graphs read of chain points | compact evidence, bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4,096 | first decile | 6cfe45aceb2d | 25.0 | 0.237 to 0.611 | 0.374 | 1.50% | 16 of 16 | 98,257 to 103,369 |
| 4,096 | densest | 4bb7f03d5671 | 23.3 | 0.185 to 0.547 | 0.362 | 1.55% | 16 of 16 | 97,843 to 102,960 |
| 4,096 | median | 4f24a38b0e59 | 100.2 | 0.167 to 0.450 | 0.284 | 0.28% | 40 of 40 | 190,591 to 201,447 |
| 4,096 | ninth decile | c7f43e3bea3c | 121.0 | 0.205 to 0.492 | 0.287 | 0.24% | 12 of 24 | 96,952 to 103,649 |
| 16,384 | first decile | f92e3dd56b58 | 44.9 | 0.133 to 0.804 | 0.671 | 1.50% | 8 of 16 | 73,939 to 78,682 |
| 16,384 | median | c73d958b5c1e | 190.2 | 0.558 to 3.045 | 2.487 | 1.31% | 23 of 24 | 141,077 to 148,241 |
| 16,384 | densest | 424cf5b2cf8c | 100.3 | 0.300 to 2.010 | 1.709 | 1.70% | 16 of 16 | 106,605 to 111,990 |
| 65,536 | first decile | 5fbb621e9bce | 349.7 | 0.951 to 10.417 | 9.466 | 2.71% | 29 of 32 | 158,889 to 166,983 |

So 0.28 to 0.37 s more a seed at 4,096, 0.67 to 2.5 s at 16,384 and 9.5 s at 65,536, 0.24% to 2.7% of the seed's own process seconds, and its
compact evidence 5.1% to 6.9% larger. At 65,536, 3.7 of the 9.5 s is building the seven starts again and 1.5 s the late window. **The end graphs of
all 64 chains are the same to the bit on both builds** (each chain's sha256), and on every chain the course's last `accepted` is the record's
accepted moves. Not measured: a seed at 65,536 beyond the first decile, the two cores being wanted for the gate; and the host, where a seed's
seconds are its own.

## What this build does not hold, and where it goes

- **The end graphs of the kept lattice starts that moved at 4,096 (decision 6) are not kept by the worker.** Keeping them needs a rule in what a
  running worker writes to the graph archive (`operations/graph_keep.py`, armed a law at a time today), and I did not want to hurry a change to what
  the fleet writes under the study that verifies the dex. Nothing is lost by it: any chain runs again to the bit from a dex (`tools/graph_archive.py
  fill`; study 194 ran dex 193's 710 laws again and none differed), so those graphs are made again here from 195's dex when it comes. Kept on the
  host while a study runs: a build of its own (`docs/ROADMAP.md`, "Planned builds, in order", 3).
- **A seed list in the design is not built.** The folder takes a record's seeds at import by its own rule, and T1 fails on the first seed that does
  not meet its record; a list from another reader could disagree with the folder's (roadmap, 4).
- **Each seed's probe values on the dex's chain rows (decision 5) come at 1108.** 1107 gives the key: a reading names its run, a chain row its
  artifact. The bundle holds every seed's reading already, and the folder's database every measurement, so nothing is lost meanwhile.
- **The readers** of the counts (frozen, flickering, rebuilt; the barrier's own test; dark by its reason; a line on pieces or on a giant; the largest
  piece as a path, a ring or a branched tree) are 1108, each in shadow (`docs/agent/NEXT_BUILD.md`).
- **The landscape's statistics**, which the page before named for 1107, keep their line in the roadmap (6).

## Tests

- New: the 15 known answers above; `tests/unit/test_study_195_judges_every_chain_s_counts_and_every_stored_mean.py` (6: each identity broken and
  whole, T7 and T8 on rows made for them); `tests/unit/test_a_reader_refuses_a_bundle_where_the_calibration_table_is_not_its_own.py` (4: its own
  table, another's, none in force, another contract).
- Changed: `tests/unit/test_the_course_of_a_run_is_read_at_each_chunk_s_end.py` (every start at every chunk, the two new metrics);
  `tests/unit/test_study_195_runs_the_dex_s_members_alone_and_was_committed_before_it_starts.py` (T1 to T8, the reader's bars the criterion's).
- The measurement register names the new values (`start_counts`, `largest_piece` under the course of a run, `gsd-course-2`; `accepted_by_kind`
  under the run's digest; `artifact` and `input_artifact` among the keys of a run), with the cost measured above.

## Outputs of a law

`python3 tools/outputs_of_a_law.py --against` the record written on the untouched 1106 tree (2 engines, 8 seeds): 0 outputs changed.

## Verification

5683 passed, 41 skipped in 2250.62s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.11s (0:03:03)
