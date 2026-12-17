# Rest read on a run's last doubling

Status: the reading built at 1061; the course carried in the dex and the count at its write built at 1063
(`observability/doubling.py`); acting on it is study 193's decision 3, its test R3

The operator, 2026-12-12 01:04: "I keep seeing mentions of how we cant be sure about the chain being really
thermalized until you run it again for twice the length and then compare but isnt that already what weve been doing
with the chunks the entire time so that we can infer its finished or not? how can we settle this question for good in
the future? the dex data alone should be able to confirm that".

**They are right about the record.** A chunk ends where the run's length has doubled, and since 1053 the course of a
run keeps the cheap metrics at each chunk's end, since 995 the probes where they are cheap: a run's last two points
are the run at half its moves and at its end. No chain needs running again to have its doubling.

**What is missing is the reading.** The certificate asks whether the energy still falls (at zero temperature at most
1% of the whole fall in the late window) and whether the structure drifts past bands of 0.025 to 0.25; it does not ask
whether what the dex reports moved against the spread of its seeds. On the bundle of 2026-12-11T23:40:06Z: 890
certified cells off the cap with an exact last doubling on record; 230 frozen; in 472 every seed moved the same way;
455 moved by more than twice their seeds' error; 96 of the 135 with the doubling before on record moved the same way
in it too (`docs/agent/past/STUDY_193_DESIGN.md`).

**What the record does not yet hold**: the course is of the empty and the random start alone, from 4,096, and is in
the bundle's chain rows, not in the dex; the probes along a run are read at both ends of a doubling on about 130
chains of 10,851.

**To settle it for good**: (1) the course for every start from 1,024, in the dex's chain rows; (2) beside each
reading its last doubling in three words, frozen, within its seeds, still moving, by a rule whose known answers are
committed first (a ring law's degree on paper, a lattice kept, a line that coarsens); (3) the test that the course
tells what a longer run finds, R3 of study 193: dex 192's cells run again at twice or more their moves a node, the
prediction committed before. If it holds, the dex alone says whether a chain had settled, and a cell that had not
runs one more doubling instead of being reported.
