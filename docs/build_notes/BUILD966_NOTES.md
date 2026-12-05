# Build 966: the housekeeping

**Type: housekeeping; a schema change (two tables dropped), so it starts only in a new folder.** Made on 965, at the
operator's word (2026-12-05 17:32, asked whether 187 should start before or after it: "I feel like house keeping
should be done first I think no?"). No frozen source is touched (78 frozen, 0 drifted), no output of a law moves
(`tools/outputs_of_a_law.py --against` 960's record: 0 changed), and nothing a study runs, decides or records moves.

## Done

- **Two tables no code names are dropped** (`schema.sql`): `read_model_facts` and `read_model_state`, with their
  keys, their index and the seed row of the second. No module, tool or test reads or writes either (a search of each
  name over the package, `tools/`, `main.py` and the tests; the docs name them only in the plans before 886). A new
  test holds the rule (`tests/unit/test_the_schema_holds_no_table_nothing_reads.py`): every table of the schema is
  named by some code, or kept in the test with its reason. One is kept so: `resource_calibration_runs`, which nothing
  writes or reads but whose key the governor's events still point at. The schema's pinned checksum moves from
  37fb7f5fe56e (965) to bb6eef34a867.
- **Two tools left the tree**: `tools/map_first_ten.py` (856; its reading is kept and read by its test) and
  `tools/engine_diet.py` (875 to 877's engine comparison): no test, no caller, no page of the operator's. Their
  sections are in `docs/agent/TOOLS_ARCHIVED.md` with the build whose archive holds the files (965).
- **The roadmap's list of made builds, 885 to 960, moved** to `docs/agent/ROADMAP_MADE.md`, unchanged (14.6 KB);
  `docs/ROADMAP.md` keeps the cleaning round's and what is planned (75 KB to 61 KB).
- The Dex page's list keeps no wording for the depth list it no longer draws.

## Read and left, each with what it would take

- **The depth worker's state is not leftover.** Read through: `focus.depth_next` is the push's own step
  (`push_ladder.step`), `depth_now` the law pushed now, the contenders the laws ranked for the push list, whose
  campaign `push.home_of` reads. What is old is the name, and one empty campaign (D) whose readings `focus.depth_of`
  still asks for, for every contender at each step of the focus. Renaming it to the push and dropping the empty
  campaign is a refactor of the focus (its state's keys, its two workers' shares, some twenty tests named for the
  depth seeker), not a removal: its own build, with the operator's word on whether it comes before 187 (which would
  then check it) or after.
- **The old tables beside the rows of 947** (`candidate_specs`, `campaign_candidates`, `rung_summaries` and the
  rest): frozen sources read them (the decision engine first), so they stay until a build moves the science for its
  own reason; `landscape_band`'s path for a point with no law score and report 22's buckets are read by the same.
- **The tools**: of 124, the two above were free. The rest, read one by one at 964 and here: the studies' readers
  are one chain (187's reads 185's, down to 181's) and 172's and 173's are run on every bundle
  (`docs/agent/NEXT_BUILD.md`, "Reading a study's bundle"); `tools/d_s_error_check.py` judges a committed criterion
  of the instrument; `tools/held_by_a_gate.py` writes the list "run them on" reads; the others carry known answers
  or have tests the gate runs. Folding the studies' readers into one module is possible and saves little.
- **"Batches" on the pages**: the overhaul's rows call a campaign a batch (`batches`, `batch_laws`) and the pages say
  campaign, except the blind draw's "batch 1 of 4". One word should win; which is the operator's to say (the pages
  hold some 220 places of text and the smoke harness 470).
- **The other long pages** (`docs/HISTORY.md` 260 KB, `docs/ARCHITECTURE.md` 240 KB, `docs/TOOLS.md` 118 KB,
  `docs/LESSONS.md` 92 KB): each is the one home of facts other pages point to by section, so an era moves out only
  section by section with its pointers; the read-first set, which is what a new context reads, is under its limit.
- **The gate's time** (27 minutes, the PostgreSQL lane the longest): not cut here. The gate's log keeps a lane's
  output only when the lane fails, so a run with pytest's durations left no list; a build that cuts the gate first
  runs each lane by itself with `--durations` (`tools/test_suite.py --lane`).

## Tests

`tests/unit/test_the_schema_holds_no_table_nothing_reads.py` (every table named by some code or kept with its reason;
the read model's two gone).

## Verification

4721 passed, 41 skipped in 1537.44s (3 lanes at once)
