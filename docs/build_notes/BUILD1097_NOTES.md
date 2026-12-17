# Build 1097: a law with nothing left to read stays in the dex as a record and is not run again; the same test stands at its door

**Type: what a study runs of a dex it reads in, and a rule of the engine that is off until a study's design turns it on.** Made on
1096. **Study 194's rules and decisions stay as they are**, and it has its dex in already, so nothing it runs changes; the dex it
writes on 1097 says which of its laws are records only.

The operator, 2026-12-17:

- 15:47, of law `eb08`: "its almost as if we're missing a mechanism to remove a law from the dex? once its added, it stays in for
  forever? when does it get removed? is there a path for that?"
- 16:35: "Yes", to "Shall I build retiring laws and that budget rule in 1097, for study 195?"
- 17:00: "though when retiring a law, one has to ask, how did it even make it in in the first place, it shouldnt have ...". So the test is
  one, made at the door and inside: each time a dex is written and each time one is read in, on every law alike, whether it came by a score, by
  a design's list or from an earlier dex.

# Part 1: a record only

`operations/retired.py`; `docs/ARCHITECTURE.md`, "A record only". A law is kept as a record only where, on three seeds at N=4,096:

- every start that came so far ended at rest as an empty graph, a graph filled up to the degree cap, or pieces smaller than half the
  graph; a start still moving there, or not run there, keeps the law in;
- and no study has read more from any start of it, at 4,096 on a run as long or at a larger size.

Its record stays: in the list of behaviours, in the classes, in the comparison of two dexes, and in every later dex. A study that reads the
dex does not run it. The Dex page lists these laws in a fold of their own, "kept as a record only, not run again", with what each start
ended as; a law's own page says it beside its class. "Run again", on either, starts it in the study under way and in every later one, until a new
reading at 4,096 judges it anew; one press does it for all of them, for the day the rules have changed.

## On 194's dex of 14:47Z

**139 of its 1,060 laws**, `eb08` among them: 32 of the 633 laws that came with 193's dex and were read at 4,096, and 107 of the 182 listed
laws read there so far.

- **38 was said before, and it is 32.** The 38 were counted on 194's own readings. Six of them kept a lattice in 191 to 193 (`a9731762`,
  `4598617a`, `8196634a`, `b3d0a37e`, `c7f43e3b`, `c9fc8182`), a start 194 never brought to 4,096. They stay in.
- 31 of the 32 were read at 65,536 and one at 16,384, and none showed more there. They took 9.2 of the 135 chain hours 194 has
  spent above 4,096 on its dex.
- **How they got in**: 193's dex took a law in on a score above 0 or a place in a listed campaign and never looked back; the 107 came in
  because 194's design puts every listed law in its dex. Now they come in as records.

# Part 2: no longer run where the budget ended the seeds

`engine.policy.no_longer_past_budget`, for 195; `docs/DECISIONS.md`. In the blind rule a size whose seeds do not come to rest is run
once more, longer, on the same budget. Where the budget itself had ended them, the longer run ends at the same place. In 193 and
194 such a run was bought 75 times and has ended: **none read**. (One that read, `65e14575` at N=4,096, was bought while classing, on a larger budget, which the
rule leaves alone.) `eb08` at 16,384 is such a run, the 76th. Where the length ended the seeds the longer run is bought as before: 1,592 of
3,224 read.

# Outputs of a law

None move. `decisions/engine.py` changes and the freeze is taken anew; with the field off every decision is the same, and 194's rules'
fingerprint is `3e449670c67f62e9` on 1096 and here. The science a reading is made under is the same.

# Started in the sandbox

A study on 195's rules so far, four laws of 194's dex (`eb08` and `0039e491`, every start empty, among them) and three listed laws, two workers. The two
were not started; the Dex page listed them and a press started `0039e491`, which ran to N=4,096, ended empty from every start again, and was a record
only again in the dex the trial wrote, on two readings now; `eb08` went on into that dex without a run. Two of the listed laws were ended by
their budget at N=64 and parked there with no longer run; a third size whose length had run out got its longer run as before and came to rest.

# The tests

- `tests/unit/test_a_law_with_nothing_left_to_read_is_kept_as_a_record_and_not_run_again.py`,
  `tests/integration/test_a_dex_s_law_with_nothing_left_to_read_is_not_started_until_it_is_pressed_postgres.py` (new): the test itself, the
  mark in the dex and in the next one, the press; `tests/ui/dashboard_smoke.js`: the fold.
- `tests/unit/test_no_longer_run_is_bought_where_the_budget_ended_the_seeds.py` (new).

## Verification

5650 passed, 41 skipped in 2020.56s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.02s (0:03:03)
