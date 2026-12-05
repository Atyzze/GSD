# Build 962: the cleaning's first half: two presses and a count dropped, the push and the controls named, the law page on the one reading

**Type: cleaning, the code** (the second build of the round before 187). Made on 961. No frozen source is touched (78
frozen, 0 drifted), the schema is the same, and no output of a law moves (`tools/outputs_of_a_law.py --against`
960's record: 0 changed). 501 lines removed and 127 added (the code 325 and 52, the tests 134 and 65).

**The operator's decisions** (2026-12-05 12:17, "yes, continue"; 12:01: "ideally everything is as simple/consistent
as possible"): of the six, this build makes four: the ladder and ring campaign dropped, the recompute press dropped,
the standing controls' ladder to 1,048,576, and the push named on the Dex page as the operator asked ("why is it even
a different section??"). The other two, one price of a seed's memory for the table and the push, and the pages
saying class and zone, go to 963 with the rest of the code's half (below): the round takes one build more than the
plan of 961, so 187 starts at 965.

## Dropped

Each with its reader search (`grep` of the module and its names over the code, the tests, the pages and the docs).

- **The new starts beside a read-in** (`operations/beside.py`, 956): read by `dex.own_part` (its campaigns' rows in the
  dex), `focus_route` (the answer's `beside`, the action `do: beside`), the Dex page's line and button
  (`besideLine`), one unit test, one database test and the smoke harness's checks; all gone. The dex reads the
  study's own campaigns only. The starts `ladder` and `ring` stay in the registry, for a design that names them.
- **The one recompute** (`operations/recompute.py`, 957): read by `focus_route` (`recompute`, `do: recompute`), the
  Dex page (`recomputeLine`), one database test and the smoke harness; all gone. It was never pressed.
- **The count of the proposer's exposures in the landscape** (`landscape_worker`'s query, its payload's and meta's
  `exposure`, `study_scope.merge_landscapes`, `overview`'s `dimension_landscape` in both payloads): no page has read it
  since 958. The table `proposal_exposures` stays: the proposer writes it and three research readers read it
  (`landscape_audit`, `report_pipeline`, `snapshot_peers`).
- **The Top page's three dead boxes** in `app.js`'s live hosts (`topPushed`, `topLaw`, `topClasses`, out since 956).

## The push and the standing controls named where they run

The Dex page's working list grouped every run as confirming, classing, scouting, or "pushing and leftovers"; the push
and the standing controls fell in the last. Now the push (and a depth campaign) is **pushing: the push list's laws
to the N limit**, the standing controls **standing controls: known answers read at every size**, and a campaign
outside every group shows as "other campaigns" only when it runs (`map.js`, `zone_live.CONTROLS`). The standing
controls belong to no study, so `zone_live.roles_of` left them out and Home's study list
(`dashboard_workers.batches`) did too: both take them in by name now, so Home's Now researching shows their runs
beside the read-in's, the zones', the push's and the blind draw's (12:01: Home showed no campaign 9).

## The law page on the one reading

`readings_route.structure` and `curves` read a law at its campaign's own sizes through `dex_groups.rows_of` (961's
rule): the page's chains, score and starts' reading are the chains its class is read from. The sizes only another
campaign holds are still joined by `law_elsewhere`. The per-campaign report (`every_chain_report.law_scores`) reads
its campaign's own runs, as the decider does: it reports what that campaign ran.

## The standing controls to 1,048,576

`standing_controls.LADDER_TOP` and `top_of`: the controls run to the study's own top or N=1,048,576, the lower. The
committed criterion (`controls_criterion_2.json`) is unchanged; its rungs are cut as a study's top already cut them
(`capped`), and the campaign's description says why.

## Left for 963 and 964

**963, the code's second half**: one push list (what the push holds, runs and waits on, read by Home, the Dex page
and the law page); one definition of a seed's time and memory (the push table's `push.counted` and
`push.seed_windows`) for the Dex page's working table, the system pages' peaks and the Top page, and one price of a
seed's memory for the table and the reach (`depth_reach.price` against `push.memory_windows`; it decides a push: the
operator said yes at 12:17); the pages saying class and zone; "batches" on the pages; the seed looked up by its
identity; the tools of finished pilots and studies archived. Of `tools/`'s 124, 88 were last named in a build's
notes before 900 or in none, but most of those carry the instrument's known answers (`score_known_answers`,
`certificate_known_answers`, `table_known_answers` and the like), so the archive is chosen by what a tool reads (a
finished study's bundle or a pilot's screen), not by age. **964**: the schema's views that drop rows, the docs and the
gate's time (961's plan for 963).

## Tests

`tests/unit/test_the_push_and_the_controls_are_named_where_they_run.py` (the push's and the controls' roles, no
section of leftovers, the controls known by name on Home); `test_the_controls_stop_at_the_study_s_top.py` (the
controls stop at 1,048,576 however far the study goes); `test_a_law_is_read_from_each_seed_s_longest_run.py` (the
law page reads the one reading); `test_home_reads_every_batch.py` (no exposures merged). The tests of the two presses
are gone with them.

## Verification

4713 passed, 41 skipped in 1675.54s (3 lanes at once)
