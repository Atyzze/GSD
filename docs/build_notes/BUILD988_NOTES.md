# Build 988: the dex as the root

**Type: the dex and its writing** (the operator, 2026-12-06 17:10, 17:22 and 17:25: the dex is the root, an
imported reading a suggestion until verified, "whatever garbage data goes in through the import, does not make it to
the export", a fixed hourly export, "write the dex now" with a progress bar, a new seed of a held law one more seed
of it; and 18:44, the bundling stage that runs minutes with no bar moving). Made on 987. No frozen source is touched,
the schema is 966's, no output of a law moves, and `tests/fixtures/committed_readings.json` does not move.

## What it changes on a host

- **What a folder writes out is what it ran or verified.** A dex, or several, in `import/` are pools of suggestions:
  the folder reads them as before (the Dex page, the register, the focus and the zones see every one), but the dex
  it writes into `export/` carries a law read in only once this folder verified it: its zone's reading run here
  within the probes' tolerances or to the bit, a run again agreeing to the bit, or the dex's check confirming it.
  A law read here apart from the record is written as read here, the record's reading held back. What is held back
  is counted and named in the dex (`held_back`, with its words in `changes`) and on the Dex page beside the last
  dex: "N laws read in held back until verified here". `operations/dex_export.py`.
- **The dex is written every hour a seed was read since the last**, beside when something changes (at most every
  10 minutes). A new seed of a law the dex holds is one more seed of it, so it is reason enough: while a study runs
  this is the fixed hourly export; a folder that reads nothing writes no identical copy.
- **"write the dex now" runs apart from the page.** The press answers at once; the page draws the write's step of
  three (this folder read and what is read in merged, the archive, the register and the old copies), how long it has
  run, the button held until it ends, and the last write keeps what each step took. A second press joins the write
  under way; a failed write is said on the page.
- **The bundling stage names what it does** (18:44). It is ten steps: the parts, the readings, the explorer, the gate
  trees, the anchors, the costs, the finds, the tables, the map, the archive. The Reports page draws the step under
  way, how long it has run and the slowest step so far; a finished bundle's row shows "+ bundle" with each step's
  time on hover, and the index keeps `steps`. The compression is not what takes the minutes (level 10 on 129 MB is
  seconds): the members are. The next bundle on the host says which step is slow, and that one is shortened then.

## What it does not do yet

A reading read in is verified by the register's own runs, one reading a zone (as since 918): the folder runs its law
on its own seeds and sets that beside the record, start by start. A press to verify one law of a pool on more seeds
is the law page's (987's controls); a verdict for each start apart is 989's, with the zone made solid.

## The tests

`tests/unit/test_what_is_read_in_is_written_out_only_once_verified_here.py`,
`tests/unit/test_the_dex_is_written_every_hour_a_seed_was_read_and_says_its_steps.py`,
`tests/unit/test_a_bundle_says_which_step_it_is_on_and_what_each_took.py`; the seeded study's integration test now
asserts that the two laws it was seeded with and never verified are held back and named, and that the folder still
reads both.

## Verification

4939 passed, 41 skipped in 2608.82s (3 lanes at once)
