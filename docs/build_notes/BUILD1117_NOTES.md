**Type: feature: the film of a run as queued work, made by one slot of the fleet at a time beside the study's work; nothing a law puts out, no claim of a seed and no table of a study moves.**

# Build 1117: the film as queued work

The second build of the plan the operator took on 2026-12-20 at 21:45 ("agree with all recommendations, start building please"): a film is asked,
priced, queued and made by the fleet, one at a time (their answer to the question asked at 1114). The button that asks for one is 1118's, the home
page's view of it 1119's.

## What a film is here

- **Asked** (`operations/films.py`, `gsd-films-1`, `films.ask`) for one law, size, start and seed of the folder's own runs: the record is the folder's
  chain row (`operations/rows.chain_runs`), the seed with the longest run unless one is named. Refused before anything runs where the folder holds no
  such run, where the record cannot be filmed (`research/film.refusal`, the two checks `film.film` already made: moves not whole sweeps, ended at the
  cap), and where its price does not fit the host's room, with the room it would need and the largest size of the ladder that fits.
- **Priced** (`films.price`): memory, the larger of the seed's own peak (its attempts' PSS, else USS, else RSS) and the layout's arrays, plus every
  stage's edges held at once. The layout's 89 bytes a pair of nodes is measured, not set: `tracemalloc` on `film.layouts` here, two stages a size,
  read 304, 89.6, 89.3 and 89.1 bytes a pair at 256, 512, 1,024 and 2,048 nodes (the 256 holding a fixed 20 MB); it is the arrays the code holds
  (eleven of N by N), the same on any machine. So a film needs about 1.4 GiB at 4,096, 22 GiB at 16,384 and 356 GiB at 65,536. The room is the
  host's ceiling as admission reads it (`memory.admission_headroom`'s `ceiling_bytes`: total memory less its floor); on the host's 92 GiB that
  is about 16,384 for the layout alone. Time: the record's own seconds for the chains a replay runs (the chain from empty, the random start's and
  the asked one), and for the layout and frames the folder's own largest film so far, scaled by the cube of the size; before a film is made in a
  folder no time is said (two stages took 8.8 s at 1,024 and 49 s at 2,048 here, with the baseline lane beside them).
- **Queued** in the tree's record of auxiliary work, `auxiliary_attempts` (`work_kind` `film`), which nothing wrote before: `submitted`, `running`,
  then `done`, `refused` or `failed`. No schema change (`jobs.kind` allows only `simulate` and `analyze`, and the schema has no in-place upgrade),
  and telemetry already lists a submitted or running row as active work, which 1119 reads. One row a law, start, size and seed: asked again, a
  film waiting, running or made is not queued twice; one refused or failed may be asked again.
- **Claimed** by a simulation slot of the executor before it looks for a seed (`executor._film_once`), at most one at a time (`films.AT_ONCE`),
  the count held under a transaction-scoped advisory lock so that two slots cannot both pass it. A running film whose slot's process is gone, or
  that has said nothing for an hour, goes back to the queue (`films.recover`).
- **Made** in that slot's own process (`films.make`): `film.film` on the fleet's engine (`services/worker/engine_rs`), saying its phase (replay,
  layout, frames) and stage every 2 s in the row (`films.tell`) and in the slot's heartbeat as role `film`; at the fleet's stop it is given back
  whole and nothing of it kept; the film and its JSON are committed to the blob store (`BlobStore.commit_file`), their digests and the film's file
  name (the law page's name) in the row, with each phase's seconds. No graph is written.
- `research/film.py`: `film.film` takes a `progress` hook (called at each stage of the replay and the layout and every eight frames; it may raise
  to stop the film), returns each phase's seconds, and the refusal checks are `film.refusal`; `film.frames_of` counts a film's frames. The tool of
  1115 (`tools/film.py`) runs as before.

## What it does not do yet

- No page asks for a film: the button beside each start's "+" is 1118, the films being made on the home page 1119.
- A film asked once the fleet has no other work waits for its next start: an executor runs while a campaign is active or probes are owed
  (`fleet_has_work`), and a film is taken only by a simulation slot.
- The stall record counts a slot making a film among the free ones (it reads runs and analyses in flight); with one film at a time it moves the
  count by one, under its threshold of four.
- Films at 65,536 are refused by the room; 16,384 fits the host's memory and would take long (a compiled layout is a later build, on the
  operator's word).

## What the operator does

Nothing changes on the host until a film is asked, which 1118's button does; 1117 can wait to be applied with 1118 and 1119. Applied over 195's
folder (stop, unpack, start), it changes no claim of a seed and nothing 195 reads.

## Tests

- Added `tests/unit/test_a_film_is_priced_from_its_record_and_the_layout_s_arrays.py`: the bytes a film needs (layout, stages' edges, the seed's own
  peak), the largest size of the ladder that fits and the refusal's words, the time scaled from the folder's own largest film and none before
  one, the film's refusals before any run, its progress hook stopping a replay, a row read back as the page will show it.
- Added `tests/integration/test_a_film_is_asked_queued_and_made_one_at_a_time_postgres.py`: on a folder of study 177's design with a seed's chain
  rows (its record made by the Python engine), a film of a start the folder never ran is refused, one asked is queued once, a second slot claims
  nothing while one runs, the executor's slot makes it on the Rust engine to its record's end (film and JSON in the blob store, the slot's
  heartbeat as role `film`), and the folder's jobs, seed chains, probes and attempts are counted the same before and after; the next film is then
  timed from it. Then: a film over the room is refused with the room's words; a stopped film goes back to the queue and keeps nothing; a film
  whose slot is gone goes back; a record whose end the replay does not reach is refused, and may be asked again.

## Verification

563 passed in 686.24s (fast lane, 91 test files); the capacity lane, alone after it: 6 passed in 184.17s (0:03:04)
