# Build 995: the probes along the run, and a refused size said on every plot

**Type: what a run records and what the page shows** (the plan of 2026-12-07 03:50, its third build; the operator's
"evolution over time" and "areas of stability"; C8, T5 and T6 of `docs/agent/CERTIFIED_READINGS.md`). Made on 994. No
rule of the certificate, the sizing or the engines changes: the probes read along a run are priced apart from its
work, so where a run stops, and every number it ends with, are as on 994. The schema is 966's.

## What a run now reads along its course

At each check of its run but the last (the analysis reads the end, as before), a seed reads each chain still running
with the four probes (`d_s`, `d_V`, `d_B`, `d_w`), the chain from empty first and the others in the design's order,
as far as the probes' room allows (`scaleflow/one_shot.probes_along`, contract `gsd-probes-along-1`). The checks fall
on the chunk ends, which double, so a run of x64 can be read at x4, x8, x16 and x32, and its end is the last point.
Each reading is kept with its check (`sampling_checkpoints[i].probes`, and the units it was priced at in
`probe_units`), as `[value, standard error, read]` for each probe.

**The room**: the probes along a run cost at most a quarter of the work the run has done so far
(`probe_share_along`, 0.25, in the campaign's one-shot policy), up to N=65,536 (`probe_along_to_n`). A chain's
probes are priced at 10,000,000 work units a node (`PROBE_UNITS_A_NODE`): measured here at 3.8 to 7.8 million units
a node (N=256, 1,024 and 4,096, the run and the probes timed in one process, the two cores shared with a release), so
the price is 1.3 to 2.6 times their cost and their time stays under a quarter of the run's. Priced in work, not in
seconds: where and what a run reads along its course is the same on every run of it, on any machine.

**Why a quarter of the work done, and not of the seed's budget** (the plan's words, which stood at their default):
the budget is a ceiling the run rarely meets (400 billion units up to N=1,024, 1.6 trillion at 4,096, 24 trillion at
65,536), and a quarter of it would let the probes cost several times the run itself; in 187 the analysis of each run's end
(its probes and census) was already 18.8% of the fleet's time (68 of 360 hours over its 11 campaigns). Read against dex 187's 10,172 runs, the rule
reads 44% to 59% of the runs at each size up to 65,536 at least once along their course, and those runs hold 78% to
93% of the chains' seconds: the long runs, where the course matters, are read; the short ones end before a probe pays
(an estimate: a run's last check before its end is taken at half its work). The share is the operator's to change;
it stands at a quarter until they say otherwise.

**Where it is kept**: the compact evidence (`along`, per chain, each check's sweeps, multiplier and probes), the
study tables' and the dex's chain rows (`along`, the same points, so where a chain held can be found again from the
dex alone), and the law page's run tab: "the probes along the run", one row a reading, the run's own final reading the
last, a row marked where its chain held. **A plateau** (`observability/along.py`, contract `gsd-along-1`) is a stretch
of consecutive readings of a chain that agree within twice their combined standard error on every probe that read at
both, at least one of them. The structure along the run was already kept by 993 (the course's twelve points of
triangles a node and the largest component's share), so the probes along read the four probes only.

**What is not in the dex**: the course itself (its forty points a chain) stays in the run's analysis and the study's
bundle, where 993 put it. 994's notes said the dex would carry both; it carries the probes along the run. The course
at forty points a chain would grow the dex several times over (dex 187 holds 74,032 chain rows in 6.2 MB); a thinned
course is left for the merge's design (`gsd-dex-4`).

**A lattice the law keeps reads as that lattice from its first check** (the plan's "a lattice start's plateau seen on
a known law"). P1, the planted control's law, keeps a square torus at zero temperature (924). Run from one at N=1,024,
its first check (x4, 120 sweeps) reads d_s 1.924 ± 0.035, d_V 1.994, d_B 1.91 ± 0.08 and d_w 1.983 ± 0.06: the
torus's own readings, to the digit, as the probes give them on the perfect torus. At 256 the same holds for d_s and
d_V (d_B and d_w refuse a torus that small), and with the run's final reading the stretch is named from its first check
to its end. The zero-temperature law of 187 that T6 runs below melts every lattice it is given to a mean degree near 1,
and none of its chains reads a probe along its run: a reading along a run is a reading, refused where the graph has no
dimension, as at its end.

## C8: a refused size on every plot across the sizes (T5)

A size whose seeds did not all certify is drawn as a gap in every plot across the sizes, as 989 made it, and is now
said as what it is: under each plot, "N=16,384: refused: not at rest (1 of 3 seeds certified)", its failure on hover
(`tcMissing`, `tcRefusedOf`). Before 995 the probes' plots said "refused on every seed" (the probes' own words, for a
probe that found no power law) and the others "not read yet". The plots of the share read drew a zero at a refused
size; they draw nothing there now, since nothing was read. The run's row of plots lists each refused size with its
reason and the chains it holds (`tcRefusedNote`), and a point that is drawn says "3 of 3 seeds read; 3 of 3
certified", never only "3 of 3 seeds" (R4 of the P0).

## T6: every chain read at zero temperature ends at rest

`tests/unit/test_every_chain_read_at_zero_temperature_ends_at_rest.py` runs a zero-temperature law of 187 from five
starts (empty, random, square, cubic, bcc) at N=64 and 256: every chain the page reads ends its run with its late
descent at or below the limit it was judged by (1%), the value the checks' plot draws is the one judged, and the
line the plot draws is that limit. Fifteen chains are read; the largest late descent among them is 0.031%.

## One law's outputs, and the sandbox

`tools/outputs_of_a_law.py --against` the record 994's tree wrote: no output moves. Eight are new, the law page's
`along` of each seed at each size, null on every one: this law's runs from 64 to 1,024 are too short for a probe to pay
at a quarter. Both records were written on the tree's numeric setting (`OPENBLAS_CORETYPE=SkylakeX`, the prefix file's)
with the calibration table in place, and 994's against 993's moves nothing, as its notes say; written once without the
setting, 1,196 numbers of the same tree differed in their last digit and one start's reading lost its references. A
record and the comparison against it are written on one setting (`docs/agent/ENVIRONMENT.md`, section 0, the Sapphire Rapids line).

The rehearsal folder was started again on 995 and ran nine minutes: 258 runs analysed (210 at N=64, 48 at 256), 20 of
them read along their course, 36 chain readings, 3 with a probe that read (at 64 and 256 most probes refuse, as at a
run's end) and one chain held; the probes along were priced at 4.3% of the runs' work. The newest 40 compact records
are all `compact-simulation-evidence-v3`, 6 with readings along; no run failed.

## The tests

`tests/unit/test_each_chain_is_read_along_its_run.py`: the probes are read at the run's own checks, never at its last,
within their share of its work; the same on every run of it; a run too cheap for one chain's probes reads none; the
readings reach the compact evidence, the study tables and the dex with their errors; plateaus end where a probe moves
beyond twice its error; P1 from a square torus at 256 reads the torus itself at its first check and holds to its end. `tests/ui/candidate_smoke.js`, "995: a size whose seeds did not all certify is a gap in every
plot across the sizes": the reason under each probe's plot and the degree's, the failure on hover, no share read at a
refused size, the run's row listing it, a drawn point's seeds certified. The T6 test above.

## Verification

4994 passed, 41 skipped in 2305.76s (3 lanes at once)
