# Build 1027: a dex read in later gets its workers; one dex at a time; the Top 100 its own; the heal at every write

**Type: 191's first problems fixed, at the operator's words of 2026-12-09 14:40 and 15:19** ("We should probably make it
impossible to upload a second dex when we are already processing/verifying 1?"; the Top 100 "just ... empty", its
tickbox moving, "default ticked off"; at 15:19 with 191's first bundle, "progress seems to be stuck, the 2nd dex verify
work doesnt seem to start"), and decision 3 of 09:28 (the heal at every write). Made on 1026. **It stops 191's merge
on 1026, so by decision 8 this build goes onto 191's folder on the operator's word.**

## 191's first bundle (2026-12-09T14:16:24Z) and its folder's dex (14:06:04Z)

On 1026 from 11:44:51Z. Dex 190 uploaded on the Dex page at 12:14:03Z, 29 minutes in, and read in a second later as
every law; **all 106 of its laws were confirmed by recorded counters**, run here again on seeds 6 to 8: today's engine
repeats 190's record of build 1006 run by run. Its check took 61 minutes and 8.0 hours of workers' time (1026 said
about 13 minutes: its price counted the record's chain seconds alone, 3.6 hours; a run here took 2.2 times them, 2.1 at
16,384 and up to 7.9 at 256). Its zones: two searched and mapped by 13:45:14Z, none left to choose. **Dex 187
uploaded at 13:48:14Z, read in 6 seconds later as unverified prior; its first 144 runs (48 laws at N=64 on seeds 0 to
2, as its record ran them) were queued at 13:48:33Z and none was taken by the bundle**, 1,341 runs of the blind draw
started meanwhile. `tools/study_191_reading.py` (26 s): **M1 holds** (1 and 6 seconds); **M2 fails**, on dex 190's
mode as named before the start and with 0 of 187's 376 laws judged; M3 and M4 not yet; **M5 holds** so far (157 laws
in the folder's dex, the two dexes' other 328 held back with a reason, no run without a verdict, 21 classes, none of
190's 19 numbered otherwise); **M6 holds** (no idle minute; 2.0% of 25.2 core-hours given up).

**Why 187 never ran.** The fleet's mode lets the dex campaign run only while `modes.zone_work` says the zone has work:
the first dex being checked, a law in focus or aside, a zone taken, or zones read again. A dex read in after the zones
were searched is none of these, so the mode was the N-push with the blind draw beside it and the dex campaign in
neither. The rehearsal of 1026 uploaded 187 during 190's check, where the first condition held.

## What changed

- **A dex read in later keeps the dex campaign in the fleet's mode** (`dex_check.unjudged`, `modes.zone_work`): while
  any dex read in has laws without a verdict (let go and cannot-run laws apart), the zone has work, so 187's laws run
  ahead of the blind draw (decision 2), "376 laws of dex_187_... read in, read again here before the blind draw".
- **One dex at a time** (`dex_check.in_hand`, `dex.absorb`, `focus_route.upload`, the Dex page): while a dex is being
  verified, classed or sampled, the page says so with its progress, a dex chosen then is not sent, the API takes none
  (409, nothing left in the folder), and a dex put into the folder by hand waits there, said so on its row; the
  controller reads one dex a pass. Study bundles and the hand-fed answers are not held.
- **The Top 100 reads the blind draw's own rows** (`study_scope.merge_landscapes`, `blind_top_candidates`): the study's
  hundred was cut before the page left out the other campaigns, and dex 190's 106 confirmed laws filled it. "leave out
  classed laws" is a line of its own under the title, unticked, and changes the list alone.
- **A dex is priced by the record's seconds times a run here against them** (`dex_groups.wall_ratios`,
  `focus_route.run_ratios_of`, the Dex page): the median over the dex's laws run here at each size, once five have run;
  at the ratios 190's runs show, 187 reads about 158 core-hours, 9.9 hours on 16 workers, where 1026 said 71 and 4.4.
- **The heal at every write** (`heal.at_write`, `dex.healed_at_write`, decision 3): each write of the folder's dex
  reads a record taken as unverified prior seed by seed against the runs here, as `tools/dex.py heal` does, writes the
  log under `heals` with a line in its changes, and holds back a law with a seed that differs, here and in the record,
  until it is read again.
- **Duplicates folded**: none met in the parts touched; the Dex page's own sync phases for a dex read in later (verify
  under way, class and zone shown as not begun) are 1029's.

## Started here

A folder on 191's design on this tree, two workers, from 14:38:47Z. Dex 190 uploaded through the API at 14:40:08Z and
read in 5 seconds later as every law; dex 187 uploaded 50 seconds after it was refused, 409, "dex_190_... is being
verified: 0 of 106 of its laws judged", nothing left in the folder. The fleet stopped, 190's check marked ended by hand
(its 106 laws confirmed, no zone left) to stand where 191 stood at 13:48 on the host, and started again: 187 uploaded,
read in, and the mode was the zone search with the dex campaign first, "376 laws of dex_187_... read in, read again
here before the blind draw", where 1026 gave the blind draw alone; the dex campaign's runs went on being taken. No
error or traceback in the logs; the schema dropped and the folder removed.

## The tests

- `tests/unit/test_a_dex_read_in_after_the_zones_keeps_its_workers.py`: 191's state of 14:16 (190 judged, 187 not, no
  zone left) keeps the dex campaign in the mode and first; with every law judged the blind draw has the fleet again.
- `tests/unit/test_a_dex_is_uploaded_into_the_import_folder.py`: a dex uploaded while another is in hand gets 409 and
  leaves nothing; `tests/integration/test_two_dexes_read_into_one_folder_each_keep_their_own_read_in_postgres.py`: the
  second dex waits in the folder until the first's check has ended, then is read in.
- `tests/integration/test_study_191_starts_blind_and_reads_a_dex_uploaded_while_it_runs_postgres.py`: no ratio before
  the dex's laws run, none from fewer than five laws, the median once enough have.
- `tests/unit/test_home_is_the_blind_map_read_start_by_start.py`, `tests/unit/test_home_s_ladder_reads_the_blind_draw.py`:
  the blind draw's own top rows; the box under the title, unticked.
- `tests/unit/test_a_healed_record_is_merged_with_another_dex.py`,
  `tests/integration/test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres.py`: the heal's log and words
  at a write; a law whose seed differs held back from the written dex.
- `tests/ui/dashboard_smoke.js`: the guard said and a dex not sent; the Top 100's own rows and fixed title; the price by
  ratio, and a size with none said.

## Verification

5167 passed, 41 skipped in 1837.80s (3 lanes at once)
