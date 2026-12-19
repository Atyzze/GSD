# Build 1099: study 194 read whole and closed; its skip rule armed nowhere

**Type: a reading and the pages after it.** Made on 1098 from study 194's last bundle and dex. **Nothing a study runs or shows changes**; the 194 reader
says two things more. It need not be applied: 1106 is the build to apply.

Study 194 ended on 2026-12-18 at about 23:20Z, both its campaigns done. The operator sent its bundle (`study_194_2026-12-18T23-22-45Z.tar.zst`, sha256
`ad244f52...9dee33a2`) and its dex (`dex_194_2026-12-18T23-20-51Z.tar.zst`, sha256 `3b4b08f3...35bf9018`) at 2026-12-19 00:24, and at 01:15: "keep building
until 1106 where we can start study 195 with it, dont stop until that build is ready to go".

## 194 against its criterion

Read by `tools/study_194_reading.py` on the committed criterion, which is not changed. 893 of 1,060 laws read at 65,536, 167 ended below it, none going: judged.

| bar | verdict | what 194 shows |
|---|---|---|
| S1, the skip rule | fails | wrong on 112 of 3,836 starts (2.92%), 35 of 656 laws; 26 of 3,346 at zero temperature, 86 of 490 at a finite one |
| S2, the rule without its checks | scored | wrong on 168 of 3,940 (4.26%) |
| S3, no seventh word | holds | none |
| S4, classes on new seeds | scored | 33 of 70 laws listed with others of their class read it again, 5 of 60 listed alone |
| S5, the floor | fails | 306 of 17,825 sizes ran a chain shorter than a smaller size of it; 17 "missed" (below) |
| S6, the dex holds | holds | 0 of 710 laws differ from their record on a chain of one seed and length |
| S7, the dex at 65,536 | holds | 620 of 710 read there |

**S1 fails and nothing is armed**, as the criterion says. The operator, 2026-12-19 00:57: "the skip rule itself has 2.92% wrong thats too much , ... this 1%
bar? wtf? no we want 0%"; and of the dex: "we dont want to save compute, we just want to verify the numbers and discard faulty/bad laws, the compute saving is
for the blind draw". The criterion had taken its 1% from 2026-12-13 11:08, which set the share a confirmed gate lets through, not a share of wrong calls.
Both are now in `docs/HISTORY.md`, "The operator's standing decisions", and the handoff's "Settled".

**S5's 17 "missed" sizes are no miss of the floor.** The floor holds a seed of a law to the most any seed of the law ran at a smaller size, read from the seed's
longest chain; S5 keyed by law and chain. In each of the 17 the seed's longest chain met the floor to the move: 12 chains (four laws, all lattice starts)
stopped a chunk or more before the rest of their seed, the chain's record naming no reason, and 5 (three laws) were ended by their own room in the seed's budget,
0.2% to 35% short. 1100 makes the audit as the floor is.

## What the reader says more

- **S1 by temperature**, beside its one verdict (`regimes`): the wrong calls sit at a finite temperature, where the mean degree rises with N.
- **The degree predictor, scored**: `research/degree_prediction.py`, in the tree since before 886, the Gibbs measure's saddle point for a law of degrees alone at a
  finite temperature, predicts the empty start's mean degree on 152 of 152 readings of 40 laws from 1,024 to 65,536, the worst 0.040 off. It is how such a law's
  degree climbs with N, and why its words flip. The outside review of 1098 found the formula again; it was already here.

## The reading committed

`graph_scale_dynamics/resources/readings/study_194_reading.json`: the reader's whole output on the last bundle, the bundle's and the dex's names and digests, the
criterion's digest, and the verdicts. `tests/fixtures/committed_readings.json` moved: that file added, and `studies.json`'s line, which
closes 194, written again.

## The pages

`docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` (where things stand, what the data says, four rows of "Settled", what the session cost), `docs/ROADMAP.md`
(1100 to 1106 in order; one question added: the walk dimension in the score's median), `docs/agent/NEXT_BUILD.md` (1100), `docs/HISTORY.md` (five decisions of
2026-12-18 and 19), `docs/TOOLS.md`. `CLAUDE.md` said the C and assembly engines were to come; they are in the tree, registered and not yet references.

## Outputs of a law

None moves. No frozen source, engine, schema, design, criterion or law list changed.

## Verification

377 passed in 152.04s (fast lane, 73 test files); the capacity lane, alone after it: 6 passed in 183.33s (0:03:03)
