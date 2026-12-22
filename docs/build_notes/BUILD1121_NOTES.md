**Type: fix and feature: the law page keeps every start's column, counts its seeds, and a film is a download kept in the folder's video/; nothing a law puts out moves.**

# Build 1121: the empty column, the seed counters and the film as a download

The operator, 2026-12-21 13:13, with a picture of law C9 334e~03cad673~cdca's page on 1120: "where did the empty start colum go?? also we should
see seed counters per start/rung, and the current typical 3 per rung should instead sum up all individual seeds of that rung and the video should be
offered as a download instead, store the file in /video with the law id, Nrung and start type and seed id in the file name, thus the button to
generate a video once its already generated instead becomes a download button for that video, though first with a confirmation box to ask whether or
not we want to generate a new video for a different seed or download the existing one for the existing seed".

## Where the empty column went

- **Not the data**: law 334ee9a54f99 has its chain from empty at every size in 195's bundle of 11:26 (35 chains of each start), the cost reading
  lists it (`start_costs.reading`, the order empty first), and the page draws a column for each start the reading lists.
- **The style rule**: the picture's line "hidden in the plots: empty" says the empty start was unticked in the chains' key. Unticking a start puts
  `starts-off-<start>` on the page, and the rule under it (`system.css`, from 987) hid every element of that start, `[data-start="empty"]`: the
  plots, and also the size table's heading, cells and trend, which carry the same attribute. The line said "in the plots"; the rule did more.
- **The change**: the rule skips `.size-table` (`:not(.size-table *)`), so an unticked start leaves the plots and keeps its column. Checked in a
  real browser (`tests/ui/door_check.js`): with the random start unticked its nine cells of the table stay `table-cell`; on 1120's rule all nine
  were `none`.

## The seeds

- **A counter in each start's cell**: "6.0 s · 3 seeds" (`size-seeds`, `data-seeds`), where to 1120 the count stood in small grey brackets after
  the time, "(3)". One seed is "1 seed".
- **The seeds column counts every seed of its size**: each seed whose chains were kept there, once, whatever starts it ran: those of every start and
  those of chosen starts (the presses of the "+") (`start_costs.rungs`, `gsd-start-costs-4`). It reads the same seeds as the starts' cells, so no
  cell counts more than its row. To 1120 it counted the seeds of every start the probes had read, in the push's campaign where a push climbs; its
  mouse-over now gives both kinds and how many of every start the probes have read. A page with no cost reading (no seed kept yet) counts as before.

## The film as a download

- **Kept in the folder's `video/`**, beside `var/` (`films.video_of`), as `<law id>_N<n>_<start>_seed<seed>.mp4` (`films.video_name`: the law's whole
  id, the start as the page names it, `random` for the random start and `4D` for the tesseract), written whole under a name of its own and renamed into
  place by the slot that made it (`films.make`, `video=`). The row keeps where (`film.video`), or why not (`film.video_error`); the blob store keeps
  the film as before. Every slot, as it starts, puts each made film missing from `video/` there (`films.keep_every_film`, `executor._films_kept`):
  the films made on 1120 land there when 195's folder starts on 1121. `video/` is ignored by git and skipped by the size ratchet; `main.py reset`
  leaves it.
- **No film plays on the page**: under the size table each made film has "⤓ download the film", its stages' JSON and where `video/` keeps it. The
  API sends it as an attachment named as `video/` keeps it (`focus_route.film`, `Content-Disposition`), and the web passes that name on
  (`streaming.PASSED_HEADERS`, beside the ETag; to 1120 the web passed the ETag alone).
- **The button**: ▸ while no film is made at that start and size (as on 1118, disabled while one is queued or being made). Once one is made it is
  ⤓, open to a viewer; pressed, it opens a box that asks "the film of square at N=256 is made: download it, or make a new one of another seed?",
  with a download of each film made there, a new film on a seed chosen among those with none yet, the longest run first (an admin's press,
  `{do: 'film', ..., seed}`), and cancel. The box stays open across the page's redraws until it is closed or a film is asked.
- **The offers** (`films.offers`, `gsd-films-2`): a cell a start and size with the films made (`made`), those queued or being made (`making`), the
  seeds with no film yet (`seeds`), and the price of a film on the first of them; where every seed has its film, the cell says so.
- The home page says a made film is a download on its law's page.

## What it does not change

No engine, probe, score, decision, schema or frozen source; no reader of 195. `tools/outputs_of_a_law.py --against` a record the untouched 1120 tree
wrote on this sandbox: 0 outputs changed. Against the record of 11:43 (on 1119), 1,194 outputs differ in their last digits on 1120's tree and 1121's
alike: spreads and statistics of the chains (certificates, the equilibration's drift, the census's seed spreads), no edge, move or probe value; the
sandbox's machine is not the one of 11:43, and those sums round otherwise on it.

## What the operator does

Put 1121 over 195's folder (stop, unpack, start; no schema change). The film made on 1120 (square at 256, seed 15) appears as
`video/334ee9a54f99bd5f360c3da8dd0103cad67305aa066ddac825afe868c98ecdca_N256_square_seed15.mp4`, with the other one once it is made. On the law
page the empty column is back whatever is ticked in the plots, and the square cell at 256 shows ⤓.

The question of 1120 stands: whether a law parked for making no work counts as ended in 195's reader (`docs/ROADMAP.md`, "Questions for the
operator").

## Tests

- Added `tests/unit/test_a_size_counts_every_seed_it_kept_once_whatever_starts_it_ran.py`: three seeds of every start and three of chosen starts at 64
  are six seeds, each start's cell counting its own; a seed two campaigns hold is one.
- Added `tests/unit/test_a_film_downloads_through_the_web_under_the_name_it_is_kept_by.py`: the file name, and the web passing the name on, for an
  answer held whole and one streamed.
- Added to `tests/integration/test_a_film_is_asked_queued_and_made_one_at_a_time_postgres.py`,
  `test_a_made_film_is_kept_in_the_folder_s_video_and_its_cell_then_offers_it_or_a_new_one_of_another_seed`: the film written to `video/` is the
  blob's, the cell then offers it and the next seed, a film of that seed asked leaves none, and a film missing from `video/` is put back by a slot
  that starts.
- `tests/ui/candidate_smoke.js`: the counters, the seeds column and its heading, the ▸ and ⤓ buttons, the box (its download, its seeds, a new film of
  the seed chosen, cancel), the films listed as downloads with no `<video>`. `tests/ui/door_check.js`: an unticked start keeps its column.
- The 1118 film test is renamed for what it does now (`..._serves_it_from_the_blob_store`), and checks the download's name.

## Verification

5751 passed, 41 skipped in 2132.71s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.49s (0:03:03)
