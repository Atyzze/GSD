# Build 994: a dex with verdicts, and a tree of when each thing became known

**Type: records, not science** (the plan of 2026-12-07 03:50; the operator at 04:24 and 04:28: no expiry, "once
verified, ... it remains verified", and "we keep a tree of utc time stamps for when what data/class/law/rung/start was
first confirmed and then it evolves over time, some will get verified often, and then its just more seeds to the data
pool"). Made on 993. No rule of the certificate, the engines or the probes changes; outputs of laws do not move, and the
record of a run gains fields. The schema is 966's.

## What a run now records

- **How its seed ended, in its compact evidence** (`compact-simulation-evidence-v3`): the run's end (`completed`,
  `frozen`, `ceiling`, `budget`, `mean_degree_cap`), its passes, its last multiplier, its branch where it continued a
  saved state, and its failures' codes (`retention.kept_terminal`). Before 994 the compact evidence kept each chain's
  end but not the seed's.
- **Each chain row of the study tables and the dex** carries `recorded_utc` (when its run was done), `seed_ended`,
  `certified`, `refused` (the code, as `scaleflow/certified.py` reads it) and `certified_under` (the rule, now
  `gsd-certified-3`). A run from before 994 kept no end in its compact evidence: its row says `null`, unknown, never
  certified by default.
- **Each verification** the dex records says when, by which build and under which rule (`dex._check`); every
  verification of a law is kept, so how many times it was verified, and when last, are read off the list.

## The tree of times (`operations/dex_history.py`, contract `gsd-dex-history-1`)

Read from the dex's own rows, never stored as a second copy: for each law, each size and each start, the first and last
time a run of it was recorded, its runs, its seeds, how many of them are certified and how many refused; for each law,
how many times it was verified, first and last, and by which builds and rules; and each class with the time it became
known and its laws in the order they joined. Nothing in it expires; a reading verified often just has more seeds and
more verifications. A higher size can change a law's class, and the lower size's points stay as they were recorded: the
class's history keeps both. A run from before 994 is dated by the bundle or dex it came in, and the tree says how many
are (`dated_by_source`).

`tools/dex_history.py <dex>` prints it. On dex 187 (21:41Z): 376 laws, 74,026 runs from 2026-11-26 10:21Z to
2026-12-05 09:49Z, every one dated by its source, since none carried its own time; 64 classes, in the order they became
known.

## What a write shows

Each write of the dex appends what it held (laws, readings, zones, classes, chains, verified) to the folder's record of
writes (the flag `dex_writes`, the last 200). The Map page's dex line now says, under the last dex, what grew since the
one before ("since the dex before, ...: +4 laws, +12 readings, ...") and lists the classes in the order they became
known. The press answered at once since 988 (its steps drawn while it writes); the host ran 969, where it did not.

## One law's outputs, and the sandbox

`tools/outputs_of_a_law.py --against` the record 993's tree wrote: no output moves. The rehearsal folder was started
again on 994 and ran eight minutes: the newest 40 runs it published all carry `compact-simulation-evidence-v3`, each
with its seed's end and verdict (31 completed and 3 frozen, certified; 6 at the ceiling, refused); longer chains stayed
one a law and size, and no run failed. The dex's write itself is exercised by 996's rehearsal of study 188, since that
folder runs a campaign, not a study.

## Not done here

The dex's contract stays `gsd-dex-3`: its rows gain fields, which older readers pass over. The name `gsd-dex-4` is left
for the merge of the next context, when a dex is read in, verified and healed against its record. The courses of each
run are in the study's bundle, not yet in the dex (995 adds the probes along the run, and the dex carries both then).

## The tests

`tests/unit/test_the_dex_keeps_each_run_s_verdict_and_time.py`: the compact evidence keeps the seed's end; each chain
row's verdict under its rule, and unknown before 994; a verification's build and rule; the tree's first and last times,
seeds and verifications, the classes in the order they became known; the writes' growth.

## Verification

4990 passed, 41 skipped in 2248.69s (3 lanes at once)
