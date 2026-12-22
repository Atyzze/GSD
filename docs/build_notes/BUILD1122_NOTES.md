**Type: feature and simplification: films on every free slot with their time left, the law page read again within a second and never needlessly, seeds added up over the starts, every campaign in the explorer; nothing a law puts out moves.**

# Build 1122: films first, a page that follows within a second

The operator approved the roadmap to 1131 on 2026-12-21 at 16:27, with additions, and sent more while this build was made (16:55, 16:57 and 17:28).
Their words are in `docs/HISTORY.md`, "The operator's standing decisions". The build goes over study 195's folder: no schema change.

## The law page

- **The seeds column is its row's starts added up** (`start_costs.rungs`, `gsd-start-costs-5`): five seeds of empty, five of random and three of each
  lattice are 28. 1121 counted each seed once whatever starts it ran, which is not what was asked. The mouse-over names each start's count.
- **The progress column is gone** and the table takes the whole width. A seed under way has its bar in the cell of each start it runs, a seed of every
  start in all of them; the time left stands under the count; what a seed of every start costs is on the size's mouse-over.
- **The page follows a pressed seed by itself.** Every second it asks for the law's stamp (`GET /api/focus/law-now`, `operations/law_now.py`): one
  short query over the law's jobs, probes, summaries, decisions and films. It reads the law again only when the stamp moved. The Home page need not be open.
- **It was slow because each request searched the text of every job of the folder** (`push.probe_prices`, for a law whose sizes were all probed
  already). On 195's own rows rebuilt here (13,674 jobs, specs at their real length) one reading of the law took 3.9 to 4.6 s on 1121 and takes 0.14 to
  0.24 s now; asked again unchanged, 3 ms. The host's own record had 1.7 s at the median and 8.3 s at worst over 1,282 readings.
- A law at rest is read once for every page open on it (`law_now.kept`: one minute at most, never while a seed of it runs).

## Every page, once a second

- `domain/cadence.PAGE_SECONDS` is 1 s for what a page reads; `TICK_SECONDS` stays 4 s, because the engine reads its stop request on it.
- A box rests four times what its last answer took (`REST_SHARE` in `system.js`), and a campaign's snapshot four times what the snapshots of the
  campaigns at work took together, 16 s at most (`freshness.rest_seconds`). So a slow host is asked less often. Without this rule, eleven campaigns
  built in 2 s each showed "old" in the test, the server doing nothing but snapshots.
- "Old" is said after 12 s at the least.

## Films

- **Every free slot makes films** (`films.claim`), in the order asked, while each fits in memory beside what runs. A film's memory is held against every
  other claim (`memory.lease_memory_observations`), so seeds and films cannot promise the same room twice. A film too large for the moment lets
  smaller ones pass for ten minutes, then they wait for it. One that fits not even with nothing running is refused with both numbers.
- **The blind draw starts nothing while a film waits** (`worker.claim_simulation_for_owner`). Draws already running end first. The order is: seeds pressed
  for, films, the pushes and zones, the blind draw. Where a seed is pressed for and no slot is free, the newest film goes back to the queue.
- **Time left on every film** (`films.timed`, `gsd-films-3`): one being made by its own pace and what its later phases took here at that size; one
  waiting by the films before it over the slots; "all ready in" for the queue. Only films of the newest build that made any are used, since a
  build that draws faster is not timed by the one before.
- **What films took and weighed is kept to compare** (`films.history`): by build and size, the films made, seconds in all and by phase, bytes, frames
  and the most memory a slot held. Home shows this build's line.
- **Played in a window on the page**: "play here" stands above "download" in the box and in the list. The window can be dragged and resized.
- **The file name** is the law's short id: `f5b0~45b5e5ff~8f3c_N256_fcc_seed15.mp4` (`film.file_name`, now the one place a film is named). Films already
  in `video/` under 1121's long names are renamed when a slot starts.
- **The bottom plot**: the mean degree is drawn to its own highest value (1121 fixed the top at 2.2, so a graph of degree 14 was off the plot), the
  labels stand above the frame, and nothing overlaps: a test measures every text's box in the picture.
- **The share of moves accepted** is a third line, on a logarithmic scale, and a number beside the junctions. It counts the moves since the stage
  before, so a graph that looks still says whether it is: "none", or 1.3%.
- **A chain still changing where its run stopped is carried on** (`film.carried_on`): the same engine and the same random numbers, until no edge is
  left, until a doubling of the sweeps changes the edges by no more than noise (twice the square root of their number), or to eight times the
  run's length. The plot marks where the recorded run ended and shades what follows; the film is still refused unless the stage at the record's
  last move is the record's end. The tail is a picture, never a reading.
- **Backgrounds are black**, 0 in every channel, in the films and on every page of the dark theme, the header included, which was see-through.

**What the tail shows of the operator's own example** (C200 f5b0~45b5e5ff~8f3c from fcc at N=256, seed 15): it does not dissolve to nothing. The run ended at
1,920 sweeps with 186 edges, falling fast. Carried on, by 3,840 sweeps two clumps are left in a gas of single edges, and both hold to 61,440 sweeps, node
for node the same shape: 13 nodes, one in the middle of an icosahedron (12 nodes of degree 5, 30 edges, 20 triangles), and 15 nodes, one in the middle of a closed shell
of 14 (twelve of degree 5, two of degree 6, 36 edges, 24 triangles). In every shell the neighbours of each node form one ring, so each is a
triangulated sphere. They are the two smallest of the shells that pack tetrahedra most tightly around a node (Frank and Kasper's 12 and 14). The
1.7% of moves still accepted are the gas of single edges coming and going. From the square start the same law empties by 7,680 sweeps, from empty by
15,360. Of 36 chains drawn at random from those that ended thin at 256, 2 were still changing at their end, one of them this law from cubic.
This is one seed looked at, not a finding of the study.

## Speed of a film

| part | 1121 | 1122 |
|---|---|---|
| one frame (18 frames at N=64, 256 and 1,024, random long edges) | 246 to 269 ms | 144 to 172 ms, no pixel different |
| one stage laid out at N=4,096, one thread | 34 s | 9 s, the dots the same to 1 part in 10^12 |
| memory of the layout, a pair of nodes | 89 bytes | 40 bytes |

The frame draws its fixed parts once. The layout finds the two directions it needs instead of all of them, and works in pieces that fit the processor's
cache. The encoder runs on 2 threads; it took 95 and 1 GB on the host. With 40 bytes a pair, a film at 16,384 needs about 10 GiB where it needed 22.

## The explorer

It opens on every campaign (their word of 16:55); one campaign is a choice. Rows appear as each campaign's index arrives, and it waits for the list of campaigns, without
which it showed "0 candidates" when opened by its address.

## What it does not change

No engine, probe, score, decision, schema or frozen source; no reader of 195. A film runs no job and writes no chain, reading or attempt.
`tools/science_freeze.py`: 80 frozen sources, 0 drifted. `tools/outputs_of_a_law.py --against` what the untouched 1121 tree wrote on this machine: 0 outputs changed.

## Taken off the clean-up list, and put on it

`docs/roadmap/cleaning/the_running_list.md` is new: what to fold or drop, treated as part of the roadmap, each build taking items off it. Gone in
this build: the lock and the count that kept films to one (`AT_ONCE`, `LOCK_KEY`, `counted`), the work counted beside the mode (`work_beside_the_mode`,
`pressed.beside`), the second name for a film's file (`films.video_name`, `films.SHOWN`), the page's second clock for the place box and the
functions of the progress column.

## What the operator does

Put 1122 over 195's folder: stop, unpack, start with the same command. The films in `video/` take their short names, and those waiting start on every free slot.

## Tests

- Added `tests/integration/test_a_law_s_page_is_read_again_only_when_its_stamp_moved_postgres.py`.
- Added to `tests/integration/test_a_film_is_asked_queued_and_made_by_every_free_slot_postgres.py` (renamed from `..._made_one_at_a_time_...`): several slots
  and memory, a film that can never fit, the blind draw waiting, the newest film giving way, a resting slot's order of work, the long names renamed.
- Added to `tests/unit/test_a_film_of_a_chain_is_its_record_run_again.py`: the tail's three ends, the share accepted, a frame the same whatever was drawn before it,
  no text over another.
- `tests/unit/test_a_size_s_seeds_are_those_of_its_starts_added_up.py` (renamed): the sum over the starts.
- `tests/ui/quiet_tabs_check.js`: a page told to wait 20 s waited 20 s, and the check, which counted for 21, failed one time in ten once a page asks each second: it counts
  for 19. `test_nothing_outlives_its_folder.py` takes another suite's fleet on the host for what it is.
- `tests/ui/live_law_check.js`: ten minutes on the page: the stamp each second, the law read twice, its root and scroll kept.

## Verification

5766 passed, 41 skipped in 2686.88s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.62s (0:03:03)
