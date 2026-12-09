# Build 1004: classing first, by class and by knockout, a hand-fed law held to the language

**Type: a change to the order of the zone search and to what a hand-fed law is held to** (the plan from 1002,
`docs/agent/PLAN_1002.md`; the operator's notes of 2026-12-07 16:57: "classifying first step = strip away a term and
measure its effect (rerun 3 seeds default, each selected start default 8) ... nulls equally valuable, excluded terms
learned"; and their answers of the same minute: P1 leads the zones no more, a hand-fed law is class work and not held
to the blind draw's term limits). Made on 1003. No engine, no schema; what a zone search runs first changes, and a
class that a search parks is not mapped ring by ring.

## What changed

**Knockout first** (`zone_search.KNOCKOUTS`, `gsd-zone-search-9`). A zone's search begins by switching each of its
centre's terms off in turn (and, where the chain moves, its locality and its swaps), each child bought whole to
N=4,096 on the design's seeds and starts (3 and 8) and read against the centre's own reading there; before 1004 the
terms were switched off only after the zone's ring of laws had read alike. A term whose knockout reads alike is a null
and is kept as one (`knockouts.null`, the zone's `inessential`), a term whose knockout reads otherwise is load-bearing
(`knockouts.load_bearing`, the zone's `core`), a term that cannot be switched off is said (`refused`). Then:

* a class that rests on no term (every term switched off reads alike, none refused) is **parked**: its class does not
  rest on its terms, so it is not mapped ring by ring, and the laws near its centre are passed over with it;
* a centre that is **frozen** (`zone_search.TRIVIAL_KINDS`, nothing moves from the lattices it is given: a start
  remembered) is parked after its knockouts have named what holds it; a design may map it all the same
  (`focus_plan.search.trivial_kinds`);
* every other zone goes on as before: its ring of laws, then the lines stepped and halved, then the edges confirmed.

A class's row in the dex's class table carries the core its zones' knockouts named (`cores`, by the zone's law).

**A blind law is classed before anything runs around it** (`focus.class_parked`, `rings_after_knockouts`). 189's
22.4 zone core-hours were not the zone search's: the focus took its best scoring blind laws and mapped each by its own
path, rings of neighbours out to radius 0.8 with its terms switched off beside them (Z1 and Z2, `done` in its bundle's
`focus.json`). Every one of dex 189's 141 laws keeps a lattice (role `keeps`, read from its own readings), the class
913 parks with no zone, no search, no central law and no push when it is read in from a dex; the focus's own path
never read a class. A law it takes by score, by bundle or as an outlier is now classed from its own runs at N=4,096
first (`dex_groups.conditions_of`, as the zone search reads its centre), and a parked class ends it there, before any
law around it is run. Any other law has its terms switched off first and its rings drawn once they are read
(`rings_owed`): where none bears, or the law is frozen, it is parked there too. A law the operator names is searched
whatever its class (the operator's word above all), its terms first all the same.

**Which laws of known answer lead the zones is the design's plan** (`dex_check.leading`,
`focus_plan.search.known_first`): P1 for every design made before 1004, whose plans are committed; a design that says
`[]` leads with none, P1 then classed and probed as any law (190's, at 1005).

**A hand-fed law is held to the language, not to the draw** (`scheduling.campaign.law_limits`, `around`): admitted by
the controller (`engine_campaign.admit_proposed`) and checked by the dex check (`dex_check.problems_here`) with the
language's own limits where it was hand fed, and probed around (knockouts, neighbours, lines and steps:
`focus.limits_of`) with its own terms allowed beside the draw's, the zone search's own rule for its steps made general. A
law read in from another study's dex keeps the draw's limits (184's rule, a law of a term the design leaves out named
and passed by). C1, whose `ollivier_curvature` 189's design leaves out of its blind draw, now runs hand fed. A hand-fed
law has no record to match, and its check read `unmatched`, a verdict no zone is drawn from: no law of a hand-fed list
but P1 (which leads by its own rule) could centre a zone. Its runs here are now its reading (`dex_check.beside_hand_fed`,
`read`), and its trail's decision says `read here` (1003's rule made general, `dex.READ_HERE`).

## The sandbox

Two starts on this tree, each in a folder of its own with a schema of its own and two workers, study 189's design,
the laws hand fed in its import folder:

* **Z1's centre alone** (`S189-C3-G118`, from dex 189): read here, classed `keeps triangular` by the dex's grouping
  and parked by its class within three minutes, no zone drawn, "the zoning is done: every law is 1 parked". In 189's
  own folder the focus mapped it ring by ring as a blind law, which its class would have parked had the focus read one
  (above).
* **Z1's centre and three laws of dex 187 that change a lattice** (`0ece1c1bd03d`, `0f6fa89275fe`, `9e0cec26377e`,
  one term set, role `changes` in 969's runs): the three read here (`read`, hand fed, 1004), Z1 parked by its class, and
  the zone of the three chosen at 22:36:30Z. Its search switched its centre's three terms off first, each bought whole
  to 4,096; at 22:42:35Z every knockout read alike (the centre reads `empty` at 4,096 under today's rules, with or
  without any one of its terms), so its class rests on no term: parked, its near law passed over with it, six minutes
  from the zone's choice, where its ring and six lines would have followed before. The next zone (`0f6fa89275fe`) was
  parked the same way at 22:47:42Z, and the zoning then had nothing left. The three were read in 187's record as
  changing a lattice; here, on today's rules, they empty the graph from every start, which is the record's dispute
  1003's heal reads.

No blind law scored on two workers in the time, so the blind path's class first is shown by its tests, not here.

## The tests

`tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py`: the terms switched off before the rings
and the lines; a class that rests on no term parked and its near laws passed over; a frozen centre parked after its
knockouts name what holds it, and mapped where a design says so.
`tests/unit/test_a_hand_fed_law_is_held_to_the_language_and_the_design_names_who_leads.py`: the limits of a hand-fed
law and of a law of a dex; a law's own terms allowed around it; the leading list the design's.
`tests/unit/test_a_blind_law_is_classed_before_anything_runs_around_it.py`: a blind keeper parked by its class with
nothing run around it; the operator's choice searched all the same, its terms first; rings after the knockouts, and a
law frozen or resting on no term parked there.
`tests/integration/test_a_hand_fed_law_is_read_in_and_run_postgres.py`: the five hand fed, C1 among them, all run
from N=64. The focus's integration tests (study 174's focus beside the blind draw, study 177's first scoring law,
the Map page's zone, study 178's dex read in) read a law's terms switched off before its rings, and 178's control
zone parked at its knockouts, its class resting on no term.

## Verification

5051 passed, 41 skipped in 1890.73s (3 lanes at once)
