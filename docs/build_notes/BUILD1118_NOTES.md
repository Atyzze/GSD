**Type: feature: the film's button on the law page, the law's films listed and played there; nothing a law puts out, no claim of a seed and no table of a study moves.**

# Build 1118: the film's button

The third build of the plan the operator took on 2026-12-20 at 21:45. What they asked for at 14:41: "an additional button next to the additional seed
for this start button, we want to be able to generate this video for that specific law/rung/config/start and then it queues that work".

## On the law page

- **A button beside each start's "+"** in the size table (▸, `data-film-more`), at every size the folder ran that start: it posts
  `{do: 'film', law, n, start}` to `/api/focus`, which asks `films.ask` (1117) for the seed with the longest run there. Its mouse-over says what
  it would make ("a film of bcc at N=4,096 on seed 8, its longest run here: the seed run again from its first move to its last in 150 stages,
  about 1.4 GiB, made by one slot at a time beside the study"), or why it cannot (the record, or the room with the largest N that fits), or that
  the film is queued, being made or made; it is pressed only where a film can be asked. A refusal from the server stays beside the button, as
  the "+"'s does.
- **The law's films under the table** (`#lawFilms`): each with its name, start, size and seed and its state; while it is made, its phase
  (replay, layout, frames) with a bar; once made, the film itself in a `<video>` that the page's redraws keep (`data-keep`, keyed by the film,
  so a film playing goes on playing as the page refreshes), with links to the file, named as the law page names the law, and to its stages'
  JSON, and how long it took.
- **The payload** (`law_place.reading`, `films`): `films.offers(repo, law)`, read in two queries (the folder's chain rows of the law and their
  seeds' peak memory), one entry a start and size, with the state of its film if one was asked; and `films.films_of(repo, law)`.
- **The route** `GET /api/focus/film?attempt=<id>&part=film|json` (`focus_route.film`, `films.served`): a made film of this folder by its digest
  in the blob store (`BlobStore.path_of`, new), as `video/mp4` or its JSON; a film not made, an unknown film or another part is refused, and no
  path a request names is read.
- `focus.act` takes `do: 'film'` and hands it to `films.pressed` (`law`, `n`, `start`, `seed` optional and a whole number; a refusal is raised as the press's error), keeping `operations/focus.py` under the size ratchet's 100 KB (it stood at 102,118 bytes of 102,400).
- `films.room_bytes` reads the host's ceiling as admission does (memory less its floor) without the leases' query, so the law page's
  payload stays one read of the host.

## What the operator does

Apply 1116 to 1118 over 195's folder when they choose (stop, unpack, start; no schema change). On a law's page, the ▸ beside a start's "+" asks for
its film; the film is made by one slot (195's fleet is one slot lighter while it runs) and appears under the size table, playing there once made.
The home page shows films being made from 1119.

## Tests

- `tests/ui/candidate_smoke.js` (`tests/unit/test_candidate_smoke.py`): a film button stands beside the "+" of each start and size the folder
  ran and nowhere else; its mouse-over says what it would make, why it cannot (the room's words with the largest N), that it is being made, or
  that it is made, and only the first is pressed; a press asks for the film of that law, size and start; the films are listed under the table,
  a made one played from `/api/focus/film` in a `<video>` kept across a redraw, one being made with its phase and its bar at half.
- `tests/integration/test_a_film_is_asked_queued_and_made_one_at_a_time_postgres.py`,
  `test_the_law_page_asks_for_a_film_offers_one_a_cell_and_plays_it_from_the_blob_store`: `focus.act` refuses a film of a start the folder never
  ran and a seed that is not a whole number, asks one once; the offers are one a start and size with the longest seed and follow the film's
  state; the route refuses a film not made, serves a made one as an mp4 from the blob store and its JSON, and refuses another part.

## Verification

5742 passed, 41 skipped in 2402.78s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.28s (0:03:04)
