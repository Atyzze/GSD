# Build 1096: did anything change in the landscape, answered from two dexes; one run length for every size of a law, for 195

**Type: a reading of two dexes, a rule of the engine that is off until a study's design turns it on, and two faults mended that
194 meets.** Made on 1095. **Study 194's rules and decisions stay as they are**; a run of it that failed only because it was stopped
past its usual ceiling is given back at the next start.

The operator, 2026-12-17:

- 14:47: "yes", to "Shall I build 1096 with this fix and the landscape comparison?". The fix answers 14:37: "Are you saying theres
  still a problem with proper automatic thermalization?"; the comparison's shape stood since 13:10: "yes, you got the general
  gist/idea right".
- 15:47, of law `eb08` in 194: "its been going on for 4hours according to the home page? but the actual start seed numbers only
  seem to go up to a few seconds, feels very broken ...". Why its page hid the runs is mended here. "its almost as if we're missing a
  mechanism to remove a law from the dex?": so it is; what is proposed for 195 stands in `docs/agent/NEXT_BUILD.md`.

# Part 1: did anything change in the landscape?

`research/landscape.py`; how it is judged, `docs/ARCHITECTURE.md`. On the Dex page, under "browse the laws of the dex", a fold sets the dex
read in against the last one written, by itself, the answer already in the closed fold; any two dexes of the folder can be
chosen, with how far the comparison is and the time left. `tools/landscape.py <before> <after>` prints the same.

## Its first reading: 193 against 194's dex of 14:47Z

**Nothing changed beyond chance**, as it has to say of two dexes under the same rules: 65,337 runs of 710 laws made again, every one the same
to the last move; at N=4,096, 2 of 473 laws read both ways moved, where new seeds alone move 3 of 175. 153 laws read for the first
time add 9 combinations of the eight starts to the list. 28 seconds on two cores.

**What it found on the way**: 10 of the 37 laws that ran at least twice as long in one dex moved at N=65,536, all from dark to a
line. Studies 190 to 192 had read them after 60 to 480 moves a node, 194 after 960 to 7,680. At like length 1 of 43 moved.

Two wrong answers it gave while it was made, both now tests: it called that a change until runs of unlike length were left out, and
it called 79 listed laws a change until laws read for the first time were counted apart. A planted term that moves 12 of 40 laws is
found and named; planted noise as large as chance is not; a planted fault in one run stops the page.

# Part 2: one run length for every size of a law

`decisions/one_length.py`, `engine.policy.one_length_from`; `docs/DECISIONS.md`, "One run length for every size of a law". Until now a
law's larger sizes ran at least as long as its smaller ones, never the other way, so a small size called at rest too early
stayed so, and the skip rule reads the small sizes. For 195: the smaller ones too, from N=1,024, with the floor from 256.

- **Price**, on 194's first bundle: about 13 of 201 hours (6 to 7%); about one law in five runs some seeds on. Above what was said at
  14:47 ("a few laws"), and a law whose longer run wakes it up costs more.
- **`522fe51d`**, the law it was made for, in the sandbox on the dex's own seeds: dark from seven of eight starts at 1,024 and from all
  eight at 4,096 before; a line from all eight at both sizes now, as at 256 and 16,384.
- **At rest is not for good**: `644e9d86` held three lattices at 1,024 without a move up to 960 moves a node, passed twice, and filled up
  before 3,840. The rule sent it on because 4,096 had needed longer.

# Part 3: two faults 194 meets

- **A run stopped past its usual ceiling could not go on.** The floor takes a run past x64; stopped there for another law, it came
  back with its ceiling at x64 again, refused its own saved state, failed three times, and its law was stopped for good. In
  194's bundle of 14:40Z one listed law has lost a seed so (`98a065f5`, N=4,096), and 49 laws have runs past x64. The saved state now
  carries its ceiling (`one_shot.cap_of_the_resumed`; an older one takes it from where it stood), the run ends as if never stopped,
  and the next start gives such failed seeds back (`failure_repair`).
- **A seed that had ended hid its own second run** on its law's page: the table took a seed's furthest state. The second run now has its
  bar beside the reading (`push.running_on`).

# Outputs of a law

None move under 194. `scaleflow/one_shot.py` changes only a run that was stopped past its ceiling, which failed before. The freeze is
taken anew for it, `decisions/engine.py` and `decisions/every_chain.py`; the science a reading is made under is the same, and 194's rules'
fingerprint is `3e449670c67f62e9` on 1095 and here.

# Started in the sandbox

194's design with `any_start_climbs`, one length from 1,024 and the floor from 256, three laws listed and `522fe51d` in its dex, two
workers: each ran to N=16,384 and ended; the rule spoke four times; a seed failed by the first fault above and, after a restart on
the mended code, went on and ended at x256 like its two siblings. The comparison opened on its Dex page.

# The tests

- `tests/unit/test_two_dexes_say_whether_the_landscape_changed.py`, `test_the_dex_page_compares_two_dexes_by_itself.py` (new).
- `tests/unit/test_every_size_of_a_law_runs_one_length_where_its_design_says_so.py`,
  `tests/integration/test_a_size_runs_on_to_its_law_s_one_length_postgres.py` (new).
- `test_a_size_runs_no_shorter_than_a_smaller_size_of_its_law.py`, `test_a_full_scratch_is_not_a_laws_failure.py`: the first fault;
  `test_a_push_is_followed_seed_by_seed_on_the_law_s_own_page.py`, `tests/ui/candidate_smoke.js`: the second.

## Verification

5627 passed, 41 skipped in 2345.71s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.14s (0:03:03)
