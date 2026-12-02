# Build 930: pages that update in place, and the law page reads the dex

**Type: a page build, on the operator's words of 2026-12-02 09:24 and the plan of 10:08.** Made on 929. It changes
how the pages ask and draw, and adds a reading of the folder's own dex for one law; it moves no frozen source and no
reading, class, score, gate or decision of any law. **It may be applied to study 184's folder while it runs**: nothing
it changes decides work.

## What the operator saw, and why

* **The law page reset the scroll every few seconds.** `followLaw` drew the whole page again whenever any reading
  of the folder ended (every fifteen seconds at most, and a running study ends readings all the time), clearing the
  root first; it then set the scroll back at once, before the chains, trends, flow and graphs had come back from
  their own reads, so the page was short and the scroll fell to where it ended. The place box cleared itself every
  four seconds while its law ran. Nothing in it was about the law the page shows.
* **Panels jumped**: every panel of Home, Dex and Top was replaced by its HTML on each answer, folds and hover lost.
* **A size "in the dex" on the Top page opened nothing**: the Top page drew it as a number, and the law page read
  only this folder's database, so a law run elsewhere showed no reading at all. On 184's dex zone 9's central law
  (02c582c1) holds 23 readings, every one imported; the zone's 1,048,576 is a member's, 7d3517ab, run by study 182.

## What changed

* **One four-second tick** (`GSD_SYSTEM.every`): each box joins with its key, its hash spreading the boxes over the
  four seconds; a box is skipped while the tab is hidden or its last call still runs. The header, the Dex and Top
  pages and the law page are boxes.
* **Revisions**: every JSON answer of the API carries an `ETag`, the hash of its body; a read that sends it back is
  answered 304 with no body (`services/api/revisions.py`), through the web process, which passes both headers on.
  `GSD_SYSTEM.getFresh` and the law page's `jTag` keep the last answer of each path. A page left open on an
  unchanged law now sends a few hundred bytes every four seconds and draws nothing.
* **A keyed patcher in place of `innerHTML`** (`GSD_SYSTEM.patchChildren`, `patchHtml`, `liveHost`): the panels of
  Home, Dex, Top, Campaigns and System are patched: nodes kept, children matched by key or place, only what changed
  touched; an open fold, a field the viewer is typing in, a tooltip under the pointer stay; a node marked
  `data-drawn` is kept while its mark holds and replaced whole when it changes.
* **The law page in sections**: drawn once into its root, then into a root off the page with every read awaited, and
  patched in. The root is never rebuilt and the scroll never set. The chains, trends, flow, score and graphs carry
  their answer's revision, so a plot is drawn again only when its data changed; the place box is patched, never
  cleared; the size chosen under "one size in detail" and the open tab stay chosen.
* **The law page reads the dex**: a fifth tab, *in the dex*, every reading the folder's newest dex records of the
  law, by the folder or bundle that ran it and its campaign, this folder's first (`operations/dex_law.py`,
  `/api/focus/dex-law`); a law this folder never ran opens on it instead of an error. `tools/dex.py law <dex> <law>`
  prints the same.
* **The Top page's sizes open their reading**: "in the dex to N" and "here to N" link the law that reached that
  size (`register.reached_of`: the central law where it did, then the centre, else the first by id), opened on its
  row under *in the dex* (`&dex=<N>`).

## What moves

* Every API answer gains an `ETag` header; a read with `If-None-Match` may be answered 304. The register's zones gain
  `reached`, the Top page's rows `recorded_by` and `here_by`.
* The header asks on the shared tick, and not while the tab is hidden.
* No frozen source, schema, engine, reading, class, score, gate or decision.

## What it does not do

* **The event stream does not name the laws and campaigns that changed**: the payload is the schema's trigger, and
  with every box asking by revision on the four seconds the pages no longer wait on the stream. Left for later.
* The Explorer and the Reports pages still draw by `innerHTML`.
* A law never run here follows no reading: its page is drawn once from the dex.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a law page left open ten minutes on a running folder never rebuilds its root and keeps its scroll; 150 asks, 2 patches for 2 changes; a plot whose data did not change is the same element | `tests/unit/test_the_law_page_is_patched_in_place_and_keeps_its_scroll.py` (`tests/ui/live_law_check.js`, in Chromium on a fake clock) |
| the patcher keeps a fold, a moved row, a focused field and a typed one, redraws a plot whose mark changed | the same |
| the dashboard starts with its panels patched and its boxes on the tick, on Home, Dex and Top | the same |
| a law never run here opens on its dex readings at the size asked, in view | the same |
| an unchanged answer is 304 with no body, through the web process | `tests/unit/test_an_answer_unchanged_since_its_revision_is_sent_with_no_body.py` |
| a law's readings in the dex by source, this folder's first; a size on the Top page names the law that reached it | `tests/unit/test_the_register_holds_zones_only_each_with_every_reading_by_its_size.py` |
| zone 9's central law of 184's dex shows its 23 imported readings; the Top page's 1,048,576 opens 7d3517ab | read by hand on the dex of 08:09Z: `tools/dex.py law <dex> 02c582c1` (23 imported, 5 sources), and `register.reached_of` on zone 9's rows (1,048,576 by 7d3517ab, 16,384 here by b588a93e) |
| the Top page's links, the law page's five tabs | `tests/ui/dashboard_smoke.js`, `tests/ui/candidate_smoke.js` |
| the full lane green | the Verification below |

## Verification

4519 passed, 41 skipped in 1251.44s (3 lanes at once)
