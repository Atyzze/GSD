# Build 1109: what the folder stores reaches the dex's rows; the local clock on what a person reads; the bars by name; what holds the claims recorded; the Dex page without the upload

**Type: what the bundle and the dex carry, how times are shown, how the reader speaks, a record of the fleet's dips and a shorter Dex page; nothing a run records, claims or decides changes.**
Made on 1108. Study 195 runs on 1108 since 2026-12-19 19:32 the operator's time; this build may go over its folder whenever they
choose (stop it, unpack 1109 over it, start it again with the same command; no schema change). Nothing is lost by waiting: everything
1109 exports is stored in the folder by 1108.

The operator, 2026-12-19 20:14: "Agree with all recommendations, continue building", to the roadmap of 19:42 (`docs/HISTORY.md`, "The
operator's standing decisions"). It answered their questions of 19:42: whether each seed's values were not to reach the dex ("was it not
the plan to add each seed its values to the dex?"), why the rest was not built, that the end graphs were settled long ago as not stored,
that a bar be said by its name, and that what is shown and exported follow the local clock.

## Each seed's values on the chain rows of the bundle and the dex

The build map gave 1107 four things to carry into the tables that 1107 left out. All four were computed and stored in the folder for every
seed on 1107 and 1108 (the seed's metrics in `measurements.metrics_json`, the course in its compact evidence), so 1109 carries them from
there, for every run 195 has made and makes:

| field | what | from |
| --- | --- | --- |
| `probes` | the seed's own reading of that start: each of the four probes' `value` and `se` where it read, its `refusal` code where it did not; `reach`, the half-volume radius; `small_world`; `analysis_version` | the seed's newest measurement, the empty start from its top level, the others from `chain_probes`, as the readings view reads them |
| `census` | the end graph's structure census without its settings and timings: edges, degree histogram, pieces and their sizes, assortativity, the largest piece's size, cycle rank, diameter bounds and spectral gap, the k-core profile, cliques, squares | the same measurement's `census` |
| `start_counts.late_from_move`, `late_added`, `late_removed` | the late window's totals beside its `late_lost` and `late_back` | the course's `late` |

One query takes from each measurement only those parts (`study_tables.seed_values`, the newest measurement of each run as the tables
already choose it). The dex's writer keeps what it took under the measurement it came from: its cache's per-measurement part, which held
the seconds alone, is made general (`operations/dex_kept.py`, `VALUES` beside `SECONDS`), so a measurement is parsed once and a seed
measured after a write is read at the next. A seed not yet measured carries nothing.

**A chain run again to the bit now gives the record's row what it lacks.** Found in this build's trial: the trial's dex held none of 195's
own runs. The dex keeps one row a chain, and a run that reproduces a row to the bit (the same law, size, seed, start, moves, science and
digest) is only noted under that row's `again`. Every member of 195 reproduces its record, so everything 1107 and 1109 record would have
stayed out of 195's dex. The merge already carried a `run` the kept row lacked; it now carries, as two groups each from one run, the counts
(`accepted_by_kind`, `start_counts`, `largest_piece`) and the values (`artifact`, `probes`, `census`) the kept row lacks, and names the run
they came from (`filled_from`). Nothing the kept row holds is replaced, and a run that differs is a row of its own. On 1108 a dex written by
195's folder holds none of 1107's counts for this reason; a dex written on 1109 from the same folder holds them all.

## The dex writer's cache was emptied at every write

Found on the host's dex of 195 (`dex_195_2026-12-19T19-52-54Z`), its `took.kept`: 0 measurements read from the cache and 7,775
dropped. The writer keeps what it parsed under the jobs it wrote, and kept only the jobs named by the dex's chain rows, which carry no
job id: every write dropped everything and parsed every measurement again. It now keeps the jobs of the rows it read
(`dex.written_jobs`), held by a test that writes twice and reads once.

## The fleet's dips: what the bundle says, and what 1109 records

The operator, 2026-12-19 20:56: the fan slows for 10 to 20 s, again and again, the CPU near 15%; "it doesnt have to be a problem perse,
but it isnt efficient and calls for investigation to resolve". From their bundle `study_195_2026-12-19T19-46-26Z` (on 1108), by the
fleet reader's new section, which counts from the telemetry's occupancy, runs and analyses together:

    14 stretches of 5 s or more with 4 or more of the 16 slots free while seeds stood queued, 388 s in 1.08 hours;
    over the whole span 7.6% of the slot time free
    the longest: 81 s from 20:43:09 (1 in flight, CPU 6%), the bundle's own report draining the fleet;
                 57 s from 19:55:26 (1 in flight, CPU 7%); 45 s from 20:21:20 (4, 15%); 40 s from 19:44:25 (5, 11%)

About 2,000 seeds stood queued through every stretch, and every one of them could be claimed by the size rule (no smaller size of its
law still open; counted from the runs' own times at the start and the middle of each stretch). No memory hold ran. The bundle's compute
report counts 2,366 claims deferred by the launch ramp (`transient_launch_ramp`: 1,818 at N=256, 540 at 1,024, 8 at 4,096), the last at
20:21:55; stretches came after it too. So the bundle does not say what held the claims, and nothing is changed on a guess.

`observability/fleet_stalls.py` records it from 1109: at each telemetry poll where 4 or more slots stand free while a seed is queued, a
line in `var/fleet_stalls.jsonl` with the database's busy backends (process, state, wait, seconds in transaction and query, the query's
head, who blocks it), the scheduler's split, the memory hold, each slot's last heartbeat and the claims deferred for memory in the minute
before. The bundle carries its newest 600 lines in `evidence/performance.json`; `tools/fleet_reading.py` sums them. It reads in shadow.
The fix is the build after the first bundle that carries the record is read (`docs/ROADMAP.md`).

## The Dex page: no upload, no import step, less text

The operator, 2026-12-19 20:56, with a picture of the page. Gone: the upload of a dex or a study bundle, end to end (the page's button,
`/api/focus/upload`, `imports.receive`, the web front's streamed body, the browser's `postFile`), the buttons "open the folder" and
"copy the path" with the action behind the first, the import step's bar (the strip shows the re-run alone, the full width), and the
in-hand line of the import box, which the register's row "import" already says. The import box now says "put a dex or a study bundle
into" the folder; how it is read moved to the heading's and the line's titles. A row's price reads "about 565 core-hours to N=65,536",
how it was priced in its title; a row taken says its laws and how many zones, the zones in its title. A bundle's or a report's file name
is decoded before it is served, so a name on the local clock (`+0100`, sent by the page as `%2B`) downloads; the folder check stands
after the decoding.

## The local clock on what a person reads

| what | before | from 1109 |
| --- | --- | --- |
| every line of the supervisor's log and the console, the API's own lines, the dex writer's | `2026-12-19T18:32:40.697Z [supervisor] ...` | `2026-12-19T19:32:40.697+01:00 [supervisor] ...` |
| the names of bundles, dexes, provenance files, calibration collections, claims and partial readings | `study_195_2026-12-19T18-32-40Z` | `study_195_2026-12-19T19-32-40+0100` |
| every time stored in the database and inside a data file | UTC | UTC, unchanged |

`graph_scale_dynamics/domain/clock.py` makes both forms and reads both back to UTC. The offset is in every name, so the hour that repeats
when the clocks go back gives two names that read back to their own moments. The dex keeps and prunes its files by the UTC moment its name
gives, whichever form (`dex.stamp_of`); the fleet reader reads both kinds of log line (`tools/fleet_reading.stamped_lines`). A page's titles
inside a bundle still print its build time in UTC; the pages draw times in the browser's zone as before (2026-12-11).

## The bars by name

`tools/study_195_reading.py` prints each bar's name beside its letter, and its JSON gives each bar its `name`:

    T7, every chain carries its counts, and they add up, holds so far: 944 chains of the members ran here, ...

The reader is held by the science freeze, which is anchored again; what it judges did not change.

## The roadmap

Taken out on 2026-12-19: the end graphs of the build map's decision 6, against the standing decision of 2026-11-11 that no end graph is
stored, and a seed list in 195's design, which can no longer be written before 195's first start. The order agreed at 20:14: 1110 the
readers 1108 was meant to hold, each in shadow; 1111 the richer words to the classes, on 195's dex and the operator's word; then directed
graphs, the waits without a bar, the paper, the host's hours around a run (`docs/ROADMAP.md`).

## The trial here

`main.py run --study 195 --workers 2 --wall 600` in a fresh folder of this tree, `dex_194_2026-12-18T23-20-51Z.tar.zst` alone in its
`import/` (`docs/agent/ENVIRONMENT.md`, section 9):

    the log: 2026-12-19T20:33:18.872+01:00 [supervisor] study 195 draws from 13 terms, ...
    its bundle: study_195_2026-12-19T20-45-20+0100.tar.zst
      T1, no member differs from its record: holds so far, 38 of 38 members match their record
      T7, every chain carries its counts, and they add up: holds so far, 944 chains, 0 without counts, 0 breaking an identity,
        0 of 928 readings naming no one run
      T8, every stored mean is its seeds' mean: holds so far, 624 stored means and errors, 0 differ, 0 not judged
      the chains: 928 of 944 carry their seed's probe values and census (the other 16 are the chains of two runs with no reading in the bundle yet: not measured at the wall);
        set seed by seed against the readings table, 928 equal on every value, error and reach, 0 differ
      refusal codes carried: NO_SCALING_WINDOW 2,096, WINDOW_TOO_SHORT 342, COMPONENT_BELOW_MEASURABLE_SIZE 300, NO_DIFFUSIVE_WINDOW 17
    its dex: dex_195_2026-12-19T20-46-11+0100.tar.zst, written before the fill: 61,976 chain rows, none of 195's own (944 under `again`)
    again after the fill: dex_195_2026-12-19T20-51-12+0100.tar.zst, 944 rows filled from 195's runs, 928 with probe values and census

All of it at N=64, where two cores get in the time. The folder and schema are removed.

## What the new fields cost

On the trial's dex, the 944 filled rows packed by column and compressed as the dex packs them: 88 bytes a row for all the new fields
together (the census 31.9, 1107's counts 25.2, the probe values 20.4, the run and its source 9.2); the dex file went from 5,719,535 to
5,884,500 bytes. These are rows at N=64; a larger graph has a longer degree histogram and more piece sizes, so the census grows with N, and
195's first dex gives the figure at every size. The bundle's chain table grows by the same fields.

## Tests

- New: `tests/unit/test_what_the_operator_reads_is_on_the_local_clock_and_what_is_stored_is_utc.py` (9: both stamps on the local clock
  in winter and summer, the hour the clocks go back, old and new names and log lines read back to UTC, a moment without its zone refused,
  the console's line, a dex's name, pruning by the UTC hour across both name forms, the fleet reader);
  `tests/unit/test_each_seed_s_probe_values_and_census_reach_its_chain_row.py` (6);
  `tests/integration/test_each_seed_s_values_reach_its_chain_row_from_the_folder_postgres.py` (the real query, the newest measurement,
  a seed not yet measured, the dex's cache kept and read once, a seed measured later read at the next write);
  `tests/unit/test_a_chain_run_again_to_the_bit_gives_the_record_s_row_what_it_lacks.py` (3).
- Changed: the console's stamp in `test_the_console_is_on_disk.py`; the cache's counts in its two tests; the start counts' fields.
- New: `tests/unit/test_slots_standing_free_while_seeds_wait_are_recorded_with_what_held_them.py` (4: what a stall is, a record with
  what each part was doing, the file kept to its newest lines and summed, the fleet reader counting analyses as in flight);
  `tests/integration/test_a_stall_is_recorded_from_the_folder_s_own_database_postgres.py` (every query against PostgreSQL: the seeds
  waiting, the deferrals by reason and size and no other event, a slot's heartbeat, the busy backends).
- Gone: `tests/unit/test_a_dex_is_uploaded_into_the_import_folder.py` with the upload; the folder-opening test; the upload's lines in two
  integration tests. Changed: the import box's and the strip's smoke checks, which now refuse an upload, the two buttons and a second
  in-hand line; the strip's two tests (the re-run, then the listed laws); the bundle download test (a name with `+`, and `%2e%2e` refused).
- The measurement register names `probes` and `census` (two rules, each naming the entries it reads) and `filled_from` among the keys of a run.

## Outputs of a law

`python3 tools/outputs_of_a_law.py --against` the record written on the untouched 1106 tree (2 engines, 8 seeds): 0 outputs changed.

## Verification

5712 passed, 41 skipped in 2028.57s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.01s (0:03:04)
