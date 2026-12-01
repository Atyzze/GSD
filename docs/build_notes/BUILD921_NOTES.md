# Build 921: the law page in four tabs

**Type: a feature build of one page, on the operator's word of 2026-12-01 17:40** ("the tabbed layout 4 tab 4x4
layout can be put in place in advance"). Made on 920. No frozen source is touched and no reading, score, kind,
gate or decision of any law moves. Study 183 runs on 916 and is not touched.

## What changed

**The law page's sections stand in four tabs** (`candidate.html`: `lawTabs`, `LAW_TABS`). Above the tabs, on
every one of them: the law's title card, its dynamics, and its class, zone and push with the seeds' bars of 920.

| tab | what it holds, as the page drew it before |
|---|---|
| **the chains** | the sixteen plots of every chain over N, the run, and the table of every value they draw: untouched, and the tab the page opens on |
| **the score and the flow** | the finite-size flow of every start, and the score |
| **sizes and graphs** | each size's jobs, compute and certificate; every chain's graph and curves, size by size; what happened; the base block |
| **the run's record** | the thermalization screening and the chains' mixing, the law's context, the engine's decision and its trail |

A tab that is not shown keeps its width and has no height, so a plot drawn in it is drawn at its true size. The
page drawn again, as it is within fifteen seconds of new readings, keeps the tab that was open. The order the
sections are assembled in is one line of the page, as before.

## What it does not do

- **Tabs two to four are not yet sixteen plots with their table.** They hold today's sections in today's form.
  Bringing each into a 4x4 with its table, the new trends, a missing point's reason and the two causes still to
  find are 922.
- **The first tab is as it was**: nothing of the chains' plots is changed.
- **Nothing on a host has run it.**

## For the operator

- Open any law's page: the chains are where they were; the rest is one click away instead of a scroll.

## Acceptance, line by line

| what | where it is held |
|---|---|
| four tabs in order, each with what it holds, the page opening on the chains | `tests/ui/candidate_smoke.js` |
| a click shows a tab and folds the others; a page drawn again keeps the open tab | the same |
| the law's class, zone and push above the tabs | the same |
| no table wider than its panel | `tests/unit/test_layout_check.py` |
| no reading of any law moved | the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4458 passed, 41 skipped in 1200.34s (3 lanes at once)
