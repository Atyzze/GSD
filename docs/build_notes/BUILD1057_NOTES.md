# Build 1057: healing with the probes read once, and the own-space screen of 192's central laws

**Type: the healing harness made cheaper under a new criterion, and read on a study's classes; no vote** (the
operator, 17:49 on the 11th: healing "should become part of the general set of measurements that are
asked/required/stored of every single central law of every class"; `docs/agent/PLAN_1049.md`, "The operator's word of
17:49"). Made on 1056. No law, score, class or decision moves; nothing on the host changes until 1059 asks it.

## What changed

- **The probes read once** (`graph_scale_dynamics/research/own_space_healing.py`). A reading can leave the probes
  out (`readouts(..., probes=False)`: the mean degree, the largest component, triangles, squares and curvature alone),
  and `run_start(..., probes_at=2500)` reads the probes and the half-volume radius only at each arm's long end: five
  probe readings a start and a seed instead of fifteen, where the probes are 98% of a reading's price (1054). The
  judge counts a readout read only at the arms' ends in the distance at the end and not in the one the damage put;
  one not read at all is `not_read`, apart from one read and found invalid (`unread`). Criterion 2's committed runs
  are judged to the same bytes as before.
- **Criterion 3** (`own_space_healing_criterion_3.json`, committed 16:38Z before any of its seeds ran: K1 on 121 to
  126, K2 on 221 to 223): criterion 2's checks with the probes at the long end, and one more, that the square torus
  P1 does not restore one edge in 16 rewired by the long arm either. **Every check holds**
  (`own_space_healing_3_judged.json`): the gas restores every damage by 2,500 sweeps at 1,024 and 4,096 (distances
  0.30 to 1.07 seed spreads), K0 is the same run to the byte, P1 spreads at 250 (43 and 146) and at 2,500 (503 and
  1,323). Criterion 3 is in force; criteria 1 and 2 are kept beside it.
- **The price with the probes once** (`tools/own_space_healing.py price --central --probes-once`): each class's
  central law of the dex of 14:56, three seeds, every certified start: 19.9 core-hours at 4,096 and 58.0 at 16,384
  (49.9 and 129.3 with every reading).
- **The own-space screen** (`graph_scale_dynamics/research/own_space_screen.py`, `tools/own_space_screen.py`,
  `gsd-own-space-screen-1`): each class's central law from a dex's class table, its first three seeds at one size
  run again from the dex's own records by `tools/graph_archive.py fill`, kept only where they reproduce the dex to
  the bit, and every start the law made (an accepted move) and certified healed with the probes at the long end;
  words per law, start and damage, and per class the central law's words at the long arm as shares of its cells.
  It is not the healing screen of lattice starts of 940 (`tools/healing_screen.py`), which stays as it was.
- The register's entry for the healing of a law's own space names criterion 3 and the screen.

## Read here: 192's 63 central laws at N=1,024

`tools/own_space_screen.py plan` on the dex of 14:56:19Z gave 189 runs (63 central laws, their first three seeds at
1,024), committed before any ran (`own_space_screen_192_plan.json`; first named `healing_screen_192_plan.json`, moved
unchanged so it is not taken for the healing screen of 940). `tools/graph_archive.py fill` ran them again on rust: **181
reproduce the dex to the bit and 8 do not**, all on a bcc or fcc start (3e2765bd16bd seeds 0 and 1, 0882accb13d8 seed
1, 9de2bfbc2ccf seeds 1 and 2, 6203e95e532e seeds 9 to 11), each reading more moves than recorded (one fcc chain
7,864,320 against 5,898,240): their seeds left the sweep count of a lattice start where a straight run does not, which
a run resumed after a preemption could do; that is for a later build to read, and the screen leaves those seeds out.

Healing then ran on two cores for 1.0 core-hour of engine and probes (7 s a start at the median) and was stopped to
make the builds; **the first 15 classes in the class table's order (C1 to C15) are read whole**, 408 cells (start,
damage) at the long arm, the rest to be read by the folder itself (1059). Of the 408: **restores 71%**, eases 16%,
spreads 8%, frozen 5%, collapses 1%; at 250 sweeps restores 57%, and 225 of the 289 cells that restore by 2,500 had
restored by 250. By damage at 2,500: one edge in 256 rewired restores 78%, one in 16 rewired 67%, a ball of 1 in
256 taken out 73%, of 1 in 16 66% (eases 27%: the hole closes slowly). By start: empty 85%, given 82%, tesseract 80%,
cubic 75%, square 73%, bcc 62%, triangular 55%, fcc 52%; frozen only on fcc, triangular and square (15%, 16%, 7%), the
states a zero-temperature law keeps whole once grown. **C5 restores every cell**; C8 (eases 44%, spreads 34%) and
C14 (eases 50%, spreads 25%) restore least; C15 freezes 40%. 48 starts made no accepted move (a lattice the law
leaves as it is) and 3 were not certified: neither is healed, and each is said so. The words, the classes' shares and
what was left out: `graph_scale_dynamics/resources/readings/own_space_screen_192_read_1.json`.

## The tests

- `tests/unit/test_the_own_space_screen_reads_each_class_s_central_law_with_its_probes_at_the_long_arm_s_end.py`: a
  reading without probes holds the same five cheap readouts; a run reads the probes at each arm's long end alone; a
  readout read only at the ends counts at the end alone, and one not read is not unread; criterion 3 asks criterion
  2's checks and one more on new seeds; the class table's centres; a start healed only where the law made and
  certified it; a class's shares; the screen heals an archived run and resumes where it stopped; the price with the
  probes once.

## Verification

5368 passed, 41 skipped in 1879.56s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.86s (0:03:03)
