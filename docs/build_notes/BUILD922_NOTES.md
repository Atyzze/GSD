# Build 922: sixteen trends on the law page, and a plot that says what it lacks

**Type: a feature build of one page, on the operator's word of 2026-12-01 17:40** ("make your own suggestions as
to how to go about this and what new trend to monitor/draw to add to the pool [...] ill let you decide for now, we
can adjust later"). Made on 921. No frozen source is touched and no reading, score, kind, gate or decision of any
law moves. Study 183 runs on 916 and is not touched.

## What changed

**1. The second tab opens on sixteen trends over N, with the table of their numbers under them**
(`candidate.html`: `TREND_QUANTITIES`, `TREND_ROWS`, `tcDeriveTrends`, `renderTrends`, `trendTable`). Every one is
made from numbers the first tab's plots already draw, so nothing new is measured and nothing is read from the
server. The tab is now "trends, flow and score"; the flow and the score follow the trends as before.

| row | its four plots | what it tells |
|---|---|---|
| each probe's change from the size below | d_s, d_V, d_B, d_w at this size less the size below | a dimension that has settled stays at 0; one that still drifts with N does not |
| the seeds' spread | the standard error of each probe over its seeds | it falls with N where every seed makes the same thing |
| how many seeds each probe read | seeds that read, of seeds run | a probe that read on one seed of three is a reading of one seed (918's fault, visible) |
| the chain and its geometry | accepted moves an edge; the mean degree's change from the size below; d_s less 2 d_V / d_w; the d the reach implies between two sizes | whether the chain touched its start; whether its degree holds; whether walk, volume and spectrum agree; a space holds its d, a small world's rises without end |

**2. A plot says why it lacks a size** (`tcMissing`, on every plot of both tabs). Under a plot that draws fewer
sizes than the law has: which sizes, and why: not computed above a size, refused on every seed, a number it is
made from missing, or not read yet.

**3. The two causes the plan asked for.**
- *Triangles and squares a node lack the largest size* because the census counts them to N=262,144 and no
  further: `measurements/structure_census.py`, `CLIQUE_MAX_N = 262144` and `SQUARE_MAX_N = 262144`. Nothing is
  wrong; the two plots now say "not computed above N=262,144".
- *"How much of its start each chain keeps" stopped at the home campaign's sizes* because the page draws every
  size from the campaign of the law with the most seeds there (`readings_route.structure`: `shown`), while the
  starts' reading it takes the kept share from was made from the home campaign alone (`chains`), as the score
  must be. The page is now also given the starts' reading over every size it draws (`starts_reading_every`) and
  the plot uses that; the score and every list still read the home campaign's own seeds.

## What it does not do

- **Tabs three and four are not sixteen plots each**: they hold their sections in the form they had
  (`docs/ROADMAP.md`, "Next, in order", item 4).
- **Four trends named in the plan are not drawn**, because their numbers are not in the page's payload: each
  start's degree at its start against its end; work used of its limit; a seed's seconds; a seed's memory.
- **Nothing on a host has run it**; the page's tests run its script without a browser, but for the layout check.

## For the operator

- On any law's page, the second tab: the top row shows at a glance whether a law's dimensions have settled.
  The choice of the sixteen is ours and yours to change.

## Acceptance, line by line

| what | where it is held |
|---|---|
| sixteen trends, four a row, with their table, the first tab as it was | `tests/ui/candidate_smoke.js` |
| each trend derived as it says | the same ("a trend is derived from the numbers the chains' plots already draw") |
| a missing size with each of its reasons | the same |
| the kept share read over every size drawn, the score's reading unchanged | `tests/unit/test_the_law_page_reads_every_campaign_of_its_law.py` |
| the two causes, with the line that showed them | above |
| no reading of any law moved | the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4458 passed, 41 skipped in 1227.37s (3 lanes at once)
