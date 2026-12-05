# Build 954: one time a seed, the longest run first, the evolving blue, and a study's landscape in seconds

**Type: the operator's points on study 186's pages**, on their words of 2026-12-04 10:07 with six screenshots of
953's pages while 186 runs. Made on 953. No frozen source is touched, no decision or score moves, the schema is the
same, and no output of a law moves (`tools/outputs_of_a_law.py --against` 953's record: 0 changed). The mechanics are
in `docs/ARCHITECTURE.md` under each part's "Since 954".

## What changed

1. **A seed's time is one window, its run and its probes together** (`push.seed_windows`, `gsd-seed-window-1`;
   the law page's payload `gsd-law-place-3`). The law page priced the run alone from the two sizes below and its
   progress column added a probe's price: 186's S186-C8-G34 read "about 10 min" beside "13 min left". Now, at a size
   the law ran, from its fastest whole seed to its slowest; above, from every size it ran, the least and the most its
   time grew between any two of them (held between N and N cubed). The progress column counts down from the same
   window ("10 to 13 min left"). The line before each N and the *auto* of the base block are gone.
2. **The Top page reads the same window**: *a run takes* is *time a seed*, the law page's numbers; the rung under way
   runs from its oldest seed's start to its youngest's read, where 953 began it at the page's now (at 09:21, "09:21
   to 09:32" for seeds begun at 09:14).
3. **Blue while a seed evolves, green while it is probed, on every page** (`--evolve`, `--probe`): Home's bars (green
   or amber before), the law page's (orange), the Top page's timeline (each rung's probes a green tail, the memory
   bands amber and orange), the fleet ladder and the Dex page's working list. A lease past its typical says so by its
   multiple alone.
4. **Now researching lists the longest-running first**: laws by their longest lease, leases by how long they ran.
5. **The Dex page's sync is its table**: the big percentage and its line are gone (the machine is the *time*
   column's mouse-over); a read in that took under a second is not listed. The seeds by size stay.
6. **The Campaigns page says what each campaign is for**, under its id; an empty one is dimmed and says why. In 186,
   5 to 7 are the focus's N, S and D, made when a study starts: S takes a law only when the focus takes one outside a
   zone (186's takes zones only), D none since the N-push took its work (893), N a zone's central law where the
   search moves it off the centre. The work left wraps in its column: campaign 9's line no longer runs under the next.
7. **A study's landscape in seconds**. The server built one batch per page request while the page backed off to one
   request in 4 s; now a batch written starts the next and the last the merge, and the page asks again within half a
   second when a batch has come. And every batch, empty or not, re-derived the calibration table's control reference
   from the probes' source (1 s here); now only a batch with a law to score does.

## Measured

| in the 2-core sandbox | 953 | 954 |
|---|---|---|
| a fresh study of 13 batches, Home's landscape until ready | 51.6 s (twice) | 5.6 s (15.6 s with the chain alone) |
| one empty batch's landscape, its worker's whole run | 1.09 s | 0.41 s |

## Tests

`tests/unit/test_a_seed_s_time_is_one_window_on_every_page.py`, `tests/unit/test_the_study_s_landscape_goes_on_by_itself.py`,
the empty batch in `tests/integration/test_the_landscape_s_inputs_postgres.py`; in the smoke harnesses the law page's
windows, N cells and time left, Now researching longest first over two polls in two orders, the Top page's window and
probes' tail, the Dex page's rows, the campaigns' parts and wrapping; in Chromium, the law page's evolving and
probing fills are the two colours (`tests/ui/live_law_check.js`).

## For the operator

- **Let 186 finish on 953** and send its bundle and dex: 955 reads them first. 954 changes no science.
- **954 goes into the next folder**, or onto 186's once it is done; nothing to reset. Look for the window in *time a
  seed* with the time left inside it, the longest run on top of Home, blue evolving bars, the Dex table alone, each
  campaign's part, and a fresh study's landscape within a few seconds.
- **One reading to check**: "ALL lower rung behavior of this class" is read as every size this law ran; its class's
  other laws could widen a window above those sizes, though few run past 16,384 today. Say if you want them in.

## Verification

4659 passed, 41 skipped in 1563.49s (3 lanes at once)
