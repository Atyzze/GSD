# Build 997: dex 187 read in as unverified prior

**Type: a read-in mode for a dex whose runs carry no verdict, and T8 on dex 187** (the operator, 2026-12-07 09:27:
"next builds please"; the plan `docs/agent/PLAN_997.md`, revised on their points of 09:55). Made on 996. What the fleet
runs does not change for a folder that reads no dex, or a dex whose runs carry their verdicts: such a folder runs as on
996. 188's folder reads none. The schema is 966's.

## What it does

Since 994 every run in a dex carries its verdict (`certified`, `certified_under`). A run that carries none was made
before the gate of 989 judged runs, and its reading is unverified prior data (`docs/agent/CERTIFIED_READINGS.md`).
Until 997 such a dex was read in by the register's other modes: as recorded where its science was the folder's and
its runs came from this host model, which is how dex 187 would have been taken into a folder, its readings, zones and
scores as if certified.

**Prior is decided by each run's own verdict** (`operations/prior.py`, `gsd-prior-1`): `prior.verdict` reads a run's
verdict where it names the rule that judged it; a law with a reading (conditions, a fingerprint, scores, a sighting's
score) and no run with a verdict is a prior law (`prior.laws_of`), as is one whose readings stand without a run.

**One door, the export's own filter.** The folder reads every dex through `dex.read_in`, which is `prior.kept_apart`
of `dex.read_part`. `kept_apart` is the export's filter (`dex_export.kept_part`, which keeps the laws verified here and
drops the rest), made to keep a prior law's name where it drops its readings: each prior law keeps its spec, codes and
sightings, each sighting's score moved to `prior_score` (the order its law is run in, never a score); none of its
runs, readings, zones, regions or lucky hits; and an old run without a verdict of a law read since is dropped beside
it. No second filter was written for it (the operator, 09:55: "refactor old code to be more generalizeable vs adding
yet more code"). `read_in` is the door for the seeding view (`study_seed.read`, which now reads the dex's runs too),
the dex the folder writes (`dex.imported_parts`), and the record's conditions and prints the grouping takes
(`dex_groups.recorded_conditions`, `recorded`). `read_part` stays the record whole: the heal and the benchmark read it.

**The register's fourth mode, `unverified prior`** (`register.PRIOR`; `mode_for(prior=)`): a dex with a prior law is
read so whatever the plan asks; every law is run here again (`register.runs_every_law`, the one test of what
`every law` also does), none held. **The check** (`dex_check.keep`): a law of a prior record read here is `read`
(`zone_choice.READ`, standing for a zone's choice as a confirmed law stands) or `confirmed` where its runs here are
the record's to the bit, never `denied`, its comparison kept for the heal (`dex_check.beside_prior`); no longer chain
is bought to match a prior run's length, since only a run with a verdict says how long its run needed (`longer_owed`
and `dex_groups.recorded_chains` read those alone). **A study bundle made before 994**, whose laws table carries no
run, seeds its laws alone in the order of their prior scores, no score and no zone carried (`prior.bundle_seeding`).

**What it says.** The dex the folder writes names, in its changes, how much it kept apart ("N laws read in as
unverified prior: ... kept beside, never taken as readings; each law is written once read here", `prior.total`,
`prior.words`, the held-back record's `prior`); the import folder's row on the Map page says how many of a dex's laws
are prior; the Dex page's check counts the laws `read here beside an unverified prior record`, and its title says the
mode.

## Dex 187 through it

`dex_187_2026-12-06T21-43-59Z`, sent at 09:55 (the last write, two minutes after the `21-41-32Z` the record was pinned
from): contract gsd-dex-3, made by build 969, 376 laws, 74,032 runs, none with a verdict, 19,960 readings, 170 zones,
52 regions, 5 lucky hits, 3,319 ways of running. Through `read_in`: all 376 laws prior, and nothing of its runs,
readings, zones, regions or hits taken; `read_part` gives the record whole.

## T8 on dex 187

T8 asks whether a run of 969 is the same run on today's build where no rule moved it. The zone benchmark takes it
(`tools/zone_benchmark.py`, two options made general rather than a tool beside it): `spec --sample 16 --to 1024` took
16 laws spread over dex 187's laws by id and every run of them the dex records the execution of, to 1,024: 162 runs,
54 at each of 64, 256 and 1,024, from 186's folder (144) and 187's (18); 1,152 more chains of these laws come from
sources before 934, with no execution recorded. `run --branch` ran each on its own branch to the record's own length
(its cumulative sweeps, the longest chain's moves over N, no certificate deciding where it ends) on the Rust engine of
997 and compared every chain's edges at the end and at their peak, largest degree, moves, accepted moves and work:
**162 of 162 to the bit** (64: 54 of 54 in 31 s; 256 and 1,024: 108 of 108 in 684 s). The engine and the chains are
969's: no rule of 991 to 995 moved a chain itself. What the rules moved is where a run ends:
`run` under today's rules ends 107 of the 162 where the record ended, to the bit, and 55 sooner, none later: 54 of
the zero-temperature runs (19 at 64, 20 at 256, 15 at 1,024; 14 of the 16 laws are at zero temperature), whose length
since 991 doubles from the declared sweeps and ends at the first rest it reaches, where 969 jumped by the effective
samples of the chain that moved least (R1, C5); and 1 equilibrium run at 256, which today's certificate passes a
chunk sooner, by the late-run count of 992 or the twin starts' own spread of 993 (the record does not say which of its
checks failed, so the two are not told apart). No run of the sample was cut by its budget, so 991's run-on from a
refused size's saved state is not read here; the heal reads it (999).

## The tests

`tests/unit/test_a_dex_without_verdicts_is_read_in_as_unverified_prior.py` (9): a verdict only where its rule is
named; every reading of a verdictless dex kept apart, each law keeping only its name, the record untouched; a law with
verdicts passing whole beside one without; an old run of a law read since kept apart, the law not; the register's mode
whatever a plan asks; a law read beside its prior `read`, never denied; a prior dex written and read again, kept apart
on its way in and whole as a record, its import row saying so; an early bundle seeding laws alone; the folder's dex
saying what it kept apart.
`tests/integration/test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres.py`: a verdictless dex of two
classed laws in a study's import folder: the mode, no law held, no zone of the record taken as mapped, no prior score
carried; the check reads both laws `read` on runs here that go on past the record's end, buys no longer chain, denies
none; the grouping classes each by its reading here; the Dex page's title and counts; the dex the folder writes holds
none of the record's runs and says what it kept apart, and writes no prior score as a score.

**Fixtures given today's verdict.** A dex read in as recorded is, since 997, a dex whose runs carry their verdicts. The
hand-made runs of ten test files that model such a dex (each `"termination": "certified"`) carry
`seed_ended`, `certified` and `certified_under` now, and three dexes that had scores and no runs at all were given
runs with a verdict (`test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py`,
`test_the_dex_is_grouped_by_its_laws_fingerprints_as_it_is_checked_postgres.py`,
`test_the_dex_carries_every_scoring_law_and_checks_a_run_again.py`); two bundles of the import folder's test were
made by a build with verdicts, and one of build 865 now lists its scoring law as prior.

## What does not change

No science source, no engine, no frozen file, no schema; the committed readings are not touched. A folder that reads
no dex, and a dex whose runs carry their verdicts, are read as on 996.

## Verification

5008 passed, 41 skipped in 2353.68s (3 lanes at once)
