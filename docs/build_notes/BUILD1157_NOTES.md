**Type: pages. No run, reading or class moves, and no engine: nothing a worker computes for a study is changed.**

# Build 1157: a law is written on its card, and what the probes read on a closed sheet

## A law is written on its card (204)

The operator, 2026-12-25 16:18. The table of terms on the Custom page is gone and the card stands in its place: tap a term in or out, slide its strength up or down, slide the temperature, near or anywhere, and the share of adds, swaps and cuts. On every other page the card is locked; a tap says so and offers the way to the Custom page, and so does its gear. The card carries the law's name as everywhere, `a283~d3182851~babe`.

A mix with more adds than cuts can be drawn now. It is sampled right: checked move by move against the formula. What was changed is said whole there ("moves 42.5% add, 42.5% cut, 15% swap to 70% add, 15% cut, 15% swap").

## What the probes read on a closed sheet

The links tell that a graph closed. Beside it now stands, from 256 nodes, whether the probes read two dimensions on it: on a law's page and in the Dex page's box. A tube is a line to a probe, so sheets are told apart by their shape: wide (up to 3 times as long as round), long (10 times or more), between. The limits were measured on tori and Klein bottles made by hand (`docs/ARCHITECTURE.md`).

**On the first closed runs of babe at N=256**, nine in two small folders on this machine, all begun from lattices and none from empty or random, eight of them with a reading: six wide ones read `d_s` 1.89 to 2.03 and `d_V` 1.97 to 1.98, a tube 0.97 and 1.02, one between 1.10 and 1.95. A look, no finding; 203 and 204 have many more.

## A browser that hangs up prints nothing (206)

The operator's console filled with tracebacks from the dashboard's web process on 2026-12-25, one for each connection a browser dropped: a closed tab, a reload, a phone that sleeps. It was noise and no crash. The web process now ends such a connection quietly, as the API does; a fault of our own still prints its traceback. It shows once the dashboard is started again.

## What moved

- Changed: `operations/surfaces.py`, `operations/hand_crafted.py`, `services/web/main.py`, `resources/ui/` (`custom.js`, `law_badge.js`, `candidate.html`, `classes.js`, `run.html`, `system.css`, `system.js`). New: four test files and three briefs for agents (`docs/agent/briefs/MERGER.md`, `MESSENGER.md`, `WORKER.md`).
- No schema, no pin, no committed reading, no frozen source.

## Verification

6160 passed in 2768.41s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.55s (0:03:03)
