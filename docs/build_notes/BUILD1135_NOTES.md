**Type: every start of a law gets its sizes to N=4,096, a run still moving goes on until it rests or its budget ends, and a start that ends so has a word of its own; one press starts or films every start of a size; study 197. It changes frozen run rules, for a study whose design asks.**

# Build 1135: every start gets its sizes

The operator, 2026-12-22 12:09, of law 60c6's page: "why was this law its base 4 rung now finished?"; at 13:39 the change of a frozen run rule and the word "still moving"; at 20:03: "wasnt this already the default
tho? ... it should have been filled by default to 4k already, though yes we do want a button to start a seed/film for all starts on that rung, 1 seed each". The third of ten builds approved at 13:39
(`docs/ROADMAP.md`). No schema change; it opens a folder of 1123 to 1134 and goes over a running one. **A folder of study 196 keeps 196's rules**: its campaign's own record says them.

## Why law 60c6 never had its first four sizes

At N=64 a third of the seeds of five of its starts were still moving when the rule stopped them, at 64 times the first length, about 1% of their budget. A start with a seed not at rest had no cell at that
size and took no part in the law from there on. Let go on, every one of them comes to rest within 44% of its budget. 21 of 196's first 100 laws lost a start so.

## What changed

- **Every start gets the next size while that is at most 4,096**, whatever a seed of it did at a smaller one; only a start that hit the degree cap is not run on. Above 4,096 as before.
- **A run ends at rest, at the degree cap or at its budget**, no longer at 64 times its first length. A long run that rests by itself is let rest; one that does not is ended by its budget.
- **A start the paper says can move is not called at rest for having taken no move yet**: it goes on to 4,096 times its first length. 23 lattice starts of 195 were called at rest at their first look with a
  move open to them.
- **A start that cannot move ends after two shortest lengths** (1128's proof, asked for by 197): those moves are the check. About 2% of the hours of 195.
- **A start that never rests does not spend each size's whole budget** (finite temperature): where none of its seeds came to rest at a size, it runs about 64 times its law's sweeps at the next, as every run did
  before this build. It still gets every size, and its word. Without this 5 of the first 48 laws took over half of the hours at N=256.
- **"Still moving" is a start's word**: every seed of it that is not at rest was ended by its budget. Its law gets a class; no dimension and no score is read from it.
- **One press for every start of a size**: "+ all" beside a size starts one seed of every start there, "▸ all" films every start. To 4,096 no start needs a run at the size below; above it only those that
  have one are taken, and the answer names the others.
- **A size pressed while its smaller ones wait no longer runs to the end of its budget.** A run doubles while a smaller size of its start is queued, since that size sets its floor; a pressed seed goes before
  whatever was not pressed for, so it waited for runs that could only come after it, and was then refused as ended by its budget. Found on law 60c6 in the sandbox: at N=1,024 its empty start stood still from
  1,920 sweeps and ran 168,990. It was so in 196 too, for every "+" pressed ahead of the smaller sizes; the mend holds there as soon as this build is over it.
- A time left whose two ends print alike is said once.
- **Study 197**: 196's laws again from the same search seed on these rules, its criterion (V1 to V8) and reader committed before any start.

## Tried

Study 197 ran here for five hours in all, begun twice: the second time on the design as it is committed.

- **Of the first 50 laws, 18 would have lost a start at N=64 by the old rule** (95 starts whose seeds needed more than 64 times their first length). Now 48 of the 50 ran all eight starts at N=256; the other two
  lost only starts that hit the degree cap. 36 starts of 6 laws were still moving when their budget at N=64 ended.
- **Law 60c6 is read from all eight starts at 64, 256, 1,024 and 4,096**, pressed there with "+ all". Its cubic lattice melts at every size: at 4,096 its 12,288 edges are 22,488 at the end. Its bcc lattice is the
  one it cannot change. At 1,024 seven of the eight starts rest within 30,720 sweeps, in seconds; the cubic one needs 61,440.
- **What a start that never rests costs**: at N=256 it took 19 seconds a run on the whole budget and 5 with the rule above; at 4,096 the budget alone is four and a half minutes.
- V2 to V6 of the criterion hold on the first run's bundle (2,457 runs). No law of it had ended, so V1, V7 and V8 are the operator's folder to say.
- **For 1138**: of the laws that never rest, most stand at one mean degree from all eight starts (1.0, 2.0, 3.0, 29.0). What fails there is the count of independent samples, not the state. Whether eight starts that
  agree may stand in for it is the first question to ask of 197's bundle.

## The frozen sources that moved, and why

But for the last line of `one_shot.py` and of `run_length_floor.py`, none of these changes what a campaign made before 1135 does: each new rule is a field its design does not name, and a field left at its default is left out of a policy's fingerprint.

- `decisions/engine.py`: the policy field `every_start_to` (0).
- `decisions/every_chain.py`: a lost start's size stays in its chain as a refused rung where the field is set; the decision goes through `every_start.decide`.
- `decisions/every_start.py` (new): the rule.
- `decisions/gates.py`, `decisions/let_through.py`: the rule `every_start` named among the streams, and among those that are no verdict on a law.
- `scaleflow/one_shot.py`: `unmoved`: a start with no move taken goes on to the length its job names, where it names one. A run that passed its checks, is not under its floor and only waits for a smaller
  size is at rest when its budget ends.
- `scaleflow/certified.py`: `out_of_budget`: whether a refused seed was ended by its budget while its last looks still changed, carried beside the refusal.
- `observability/conditions.py`: the word `still moving`.
- `research/behaviours.py`: the word is known.
- `scheduling/run_length_floor.py` (`gsd-run-length-floor-4`): a floor taken only from runs that rested, where a design asks (`run_length_floor_of: "rested"`), and there a run that passed its checks is at rest
  where its budget ends below the floor; a pressed seed waits only for what runs or was
  pressed for too. These last two hold for every campaign.
- `tools/study_197_reading.py` (new): the reader.

`tests/fixtures/committed_readings.json` moved: 197's design and criterion are added, and `studies.json` carries 197's entry.

## Code

- `operations/push.py`: `short_of`, `every_start_at`; `more_seeds` with no `starts` is every start. `operations/films.py`: `of_every_start`. `resources/ui/candidate.html`: `everyStart`, `withEvery`.
- `operations/study_design.py`: `ladder.longest`, the limits of a campaign merged over the design's. `scheduling/proved_starts.py`: `unmoved_runs_to`. `scheduling/spent_budgets.py` (new). `scheduling/job_creation.py` reads both.
- `classes/reader.py`, `operations/law_place.py`, `operations/universality.py`, `research/study_record.py`, `resources/ui/map.js`: the new word's letter (M), colour and place.
- Tests: `test_every_start_gets_its_sizes_to_the_one_its_design_names.py`, `test_a_lattice_that_can_move_is_not_at_rest_before_its_first_move.py`,
  `test_a_start_still_moving_when_its_budget_ends_has_a_word_of_its_own.py`, `test_study_197_draws_196_s_laws_again_with_every_start_to_4096.py`,
  `test_a_start_lost_at_64_still_gets_its_next_size_postgres.py`, `test_a_start_that_never_rests_does_not_spend_each_size_s_budget.py`, page checks named 1135.

- `tools/lane_parts.py` (new), `tools/test_suite.py --keep`: the gate runs in parts of about three minutes, and a part that passed is kept for as long as the tree is the same to the byte. The host this build was made on
  restarted twice inside its gate, which takes about 45 minutes; it now goes on where it was. Every test still runs once on the tree that ships, and the line says how many parts came from before a restart.

## The pages

The ten builds are widened as the operator asked at 20:03 (`docs/ROADMAP.md`, 1139 to 1141): every parameter of every class's central law, then of every classified law; and what the terms say of the ending.

## What the operator decides

Nothing new. 1133 and 1134 are merged; merge this. Start 197 from this build in a new, empty folder (`docs/OPERATIONS.md`, "Study 197").

## What it lies on

Main as it stood on 2026-12-23, with eight pull requests of the other session in it: 143, which takes out what nothing used; 144, by which the pages follow the folder four times a second; 145, the vector engine
and the Engines page; 147, one reader of the machine and one of each queue; 148, the
study on the System page, one export of every row and no numbered reports; 146, the Explorer's search; 149, no score but the law's; 150, no tests that only pin a finished design. Two files had to be joined by hand: `candidate.html` (the style of the two buttons) and `scheduling/proved_starts.py` (its texts nobody read are gone here too). 143 took out
`tools/laws_of_a_bundle.py` and left its test, which failed on main: `test_every_law_of_a_bundle_is_had_whole.py` goes with it. That a study's laws are its seed's is held by
`test_a_campaign_s_laws_are_its_seed_s.py`.

## Verification

5137 passed, 41 skipped in 3226.07s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.04s (0:03:03)
