# How do short loops and reach change with graph size for C8 from a random start?

Status: open, unscheduled. Study 192 follow-up proposed for review.

**Decision.** Would a run at 1,048,576 nodes tell us more than following the same seeds longer at 262,144?
First check whether the apparent change in short loops persists at comparable run lengths. Use triangles per
node as the primary measurement and reach as the measure of distance across the largest component.

## What we can verify

The law appears as `S192-C4-G7027` and `S192-C6-G151`. Match records by the full law ID
`1819cbbd3c55026892d8a17db8e72578118b4ba82e722eb59c6c98e5fee20d76`.

In `dex_192_2026-12-11T18-26-25Z`, campaign 4 ran the random start (`given`, target mean degree
14.117987) on seeds 12, 13 and 14. These are means over those seeds. Reach is the mean number of hops
from a sampled node to half of the largest component.

| Nodes | Final mean degree | Largest component share | Reach (hops) | Attempted moves per node, each seed |
| ---: | ---: | ---: | ---: | ---: |
| 4,096 | 15.4269 | 1.000 | 3.9974 | 1,920 |
| 16,384 | 14.8033 | 1.000 | 4.0000 | 1,920 |
| 65,536 | 14.6018 | 1.000 | 5.0000 | 1,920 |

Sources are `readings.ndjson.gz` (`per_start.given`), `reading_rows.ndjson.gz` (campaign) and
`chain_runs.ndjson.gz` (`moves / n`). The random-start summaries above omit the four dimension estimates.

The candidate-page screenshot draws the 262,144 point with campaign 8 data. The red traces appear to show
fewer triangles and squares per node, more negative mean curvature and higher final energy per node at larger
sizes. These are visual leads. The supplied Dex ends at 65,536 for this law. Each size has its own runs, so
the energy comparison across sizes says nothing by itself about energy changes during a run.

## Work and decision rule

1. Recover the per-seed readings at 16,384, 65,536 and 262,144. Check the law, initial graph generator,
   analysis version, stopping policy, actual moves per node and seed identities. Count each run once across
   campaigns. Record missing values, probe refusals and any counting limits.
2. Before reading the follow-up, specify a common number of attempted moves per node, a longer run length
   and a meaningful change threshold for triangles per node. Compare 65,536 with 262,144 at the common
   length. Measure drift at 262,144 by following the same seeds to the longer length, using checkpoints
   or a reproducible replay if available. Report per-seed changes and spread. Check triangle counts directly
   even when the energy has met the stopping criterion.
3. If the size trend persists across seeds and exceeds the drift within runs, price a three-seed partial run
   from random and empty at 1,048,576. Verify a completed whole seed at 262,144 and refresh time and peak
   memory estimates first. If drift is comparable, prioritise longer runs at fixed size. If the evidence is
   incomplete or inconsistent, record what prevents a decision.

**Done when** a reproducible table gives the sources, run lengths, triangle counts per node and reach by seed,
with squares per node, curvature, energy per node, mean degree and component share alongside where available.
Record the decision and its uncertainty. A claim about 3D recovery would require separate evidence from
dimension measurements and a damage-and-recovery test.
