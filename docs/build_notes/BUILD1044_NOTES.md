# Build 1044: the dex write says where its minutes go, and the largest answers go compressed

**Type: the dex's writing and the dashboard's large answers** (the operator, 2026-12-10 23:19, of writing
`dex_191_2026-12-10T22-17-49Z`: "the progress bar initially didnt show anything for the first 5 minutes ... why does
it even take so long ... its just ~6MB of data to generate"; `docs/agent/PLAN_1042.md`, its 1044, with 191's last soak:
the overview and the landscape of the study at a p99 of 2.5 s and two refused). Made on 1043. No engine, no schema,
no frozen source, no decision rule and no output of a law moves.

## What was measured

**The write.** On 191's own data in the sandbox, everything a write does once the folder's rows are read takes
seconds: dex 191 (73,838 chains, 5,242 readings, 529 laws) read 6.3 s, merged 1.3 s, its register 0.4 s, its classes
1.1 s, the compression 3.5 s, the archive written 12.2 s, the heal 0.4 s. The step that took 7 minutes on the host is
the folder's own reading (its rungs, laws, runs, the runs' evidence from the blob store, the probes, the classes), which
only a folder of a study's size can time, and the page showed none of it: its bar moved only between the three steps,
and the parts' times were dropped at the end. Dex 187 was read from disk twice in a write (read in, then again for
its heal): 7 s here.

**The large answers.** 191's dashboard record: the API built the study's overview and landscape in about 150 ms
(median), while the web took up to 2.5 s and twice answered 503. An answer above 4 MiB was relayed through two slots,
uncompressed, the third waiting 2 s and then refused, and only answers under 4 MiB were compressed. On 191's own
reports, gzip at level 1 makes a 6.4 MiB answer 0.84 MiB (7.6 times) in 39 ms, a 4.0 MiB one 0.93 MiB (4.3 times)
in 44 ms.

## What changed

- **The first step is eleven parts, each timed** (`dex.OWN_PARTS`): where the runs ran and the runs' evidence read are
  two parts, as are the probes and the classes. The claim carries `parts_done` and `parts_of`, so the bar moves through
  the step ("step 1 of 3: ... (part 5 of 11), now ..."); the record of a write keeps every part's time (`parts`, said
  on the Dex page after "it took"), and the dex keeps them (`took`). 192's first dex will say where the minutes go.
- **A dex is read from disk once in a write** (`dex.read_part`, kept for the write's length by path, size and time).
- **A large answer goes compressed** (`streaming.copy_gzipped`): an answer above 4 MiB, from the API or a report file,
  to a browser that takes gzip, compressed as it is relayed at level 1, its slot held for a tenth of the bytes; a
  browser that takes none gets it as before.

## The tests

`tests/unit/test_the_dex_is_written_every_hour_a_seed_was_read_and_says_its_steps.py` (the bar through the step's
parts, the parts' times on the page, one read of a dex in a write);
`tests/integration/test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py` (a real write times its eleven
parts and the dex keeps them);
`tests/unit/test_the_web_streams_what_it_serves.py` (a large API answer and a large report file compressed whole to a
browser that takes gzip, plain to one that does not).

## Verification

5276 passed, 41 skipped in 1690.55s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.78s (0:03:03)
