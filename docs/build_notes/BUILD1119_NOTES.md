**Type: feature: the films being made on the home page's "Now researching", each its own group with a bar and its time left, and the newest films; nothing a law puts out, no claim of a seed and no table of a study moves.**

# Build 1119: the films on the home page

The last build of the plan the operator took on 2026-12-20 at 21:45, and of the series they asked for at 14:41: "it queues that work and shows it on
the home page, and the home page should imo definitely have its 'now researching' include this worker". With it the film of a run is made from end
to end in the folder: asked on a law's page (1118), queued and made by one slot (1117), shown while it is made and after (1119).

## On the home page

- **Each film being made is its own group** in "Now researching", above the laws (`app.liveFilmsHtml`, in its own region of the panel and
  patched in place as the rest is): a green `film` mark, the law's name linking to its page, its start (by the page's names: random, 4D), size
  and seed, a bar and its time left, with its phase in words ("layout: 40 of 150, about 554 s of it left"). A film waiting says so, one being
  made at a time. **The newest films** (three) follow, each linking to its law's page, where it plays.
- **The time left is the film's own pace** (`films.left_of`): the current phase's seconds a stage so far, for the stages left in it (each phase's
  start is kept in the row from 1119, `phases`), then the later phases from the folder's own largest film made (`films.other_seconds`, which now
  keeps the layout's share of that film's seconds). Where no film was made in the folder, the later phases are said not timed yet and the bar
  is the phase's own share of the three (replay, layout, frames); once a film is made, the bar is the time spent over the time spent and left.
- **The overview's `films`** (`films.now`, read in `overview._films_now` in both of its payloads; where it fails the failure is noted (`_note_swallowed`) and kept apart, the study's view
  taking the first batch's, since films are the folder's): the films waiting or being made, the running one first, each with its time left, and
  the three newest made.

## What the operator does

Put 1119 over 195's folder when they choose (stop, unpack, start; no schema change): it holds 1116 to 1118. What they should see: no stretch of
free slots while seeds wait but the restarts (1116); on a law's page, a ▸ beside each start's "+" that asks for its film (1118); on the home page, the
film being made with its bar and time left, then the film under its law's size table (1119). A first film at 1,024 took about 8 minutes here.

## Tests

- `tests/ui/dashboard_smoke.js` (`tests/unit/test_dashboard_smoke.py`), "1119: each film being made is its own group in NOW RESEARCHING": two
  films, one being made with its bar at 60% and its time left and phase, one waiting said as queued under its start's page name; the newest film
  listed after them; the empty line kept where no seed runs; a film that ended no longer drawn.
- `tests/unit/test_a_film_is_priced_from_its_record_and_the_layout_s_arrays.py`,
  `test_a_film_being_made_says_its_phase_its_share_and_its_time_left_at_its_own_pace`: 600 s more of the layout at its own pace and the frames'
  180 s from the folder's film; the bar as time spent over time spent and left; no time where none is known, the bar then the phase's own share;
  none before a phase's first stage.
- `tests/integration/test_a_film_is_asked_queued_and_made_one_at_a_time_postgres.py`: a film asked is on the home page's list as waiting, with
  no time left; once made it is the newest film and nothing is being made.

## Verification

5743 passed, 41 skipped in 2102.67s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.88s (0:03:03)
