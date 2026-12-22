# How the work came to 989

Moved out of `docs/agent/HANDOFF.md` at 990, the handover, unchanged: its five-minute account as written at 937 and
kept up to 989, and what was live before study 187. It is the story, not the state: where it and `HANDOFF.md`
disagree, `HANDOFF.md` is right.

## The account, as written at 937 and kept to 989

**What is asked.** Whether simple local rules make a graph grow a dimension, keep one they are given, and whether that
can be told before a law runs (`docs/WHERE_WE_ARE.md`). Since 2026-11-26 the work is the zone map
(`docs/agent/ZONE_MAP.md`, read first until 958); since 909 zones first, fast before accurate, each build free to start a new study in a new
folder; since 918 the dex is a register of zones only, a law a reading inside a zone.

**Where it stands.** Study 184 (927) is the first to map its zones to the end by itself: 118 zones, 315 laws, the
zoning done in 7.5 hours, then the blind draw (935's notes). None of its laws makes a dimension above 1 from empty or
random; most keep a lattice they are given, and most of what no probe reads is a random graph at the law's degree
(936's notes). **Study 185** (bundle and dex of 2026-12-03 14:43Z and 14:46Z) is the reference of the overhaul: its
record is committed at 945 (`graph_scale_dynamics/resources/readings/study_185_record.json`). **The overhaul (945 to
953) is made** (`docs/agent/OVERHAUL.md`, "What was made"): the dex carries its calibration table, every primitive
and the study's state are rows, a law's class is its eight settled words. **Study 186** is its proof run, on 957
since the 4th (started on 953): the dex 185 of 2026-12-04 07:55Z read again on 185's seeds, every law to 4,096 and
its class, its zoning done (29 zones searched, 27 mapped) and its two central laws pushed to 65,536 by 21:40 local
on the 4th; 935's design for seeds 3 to 5 is 187. **Judged whole at 959** on its last bundle (2026-12-05 00:47Z)
and dex (00:16Z), taken before either press: the overhaul moved no science; P1 and P4 hold, P2, P3 and P5 fail, and
every failure is a reading of other chains or of fewer seeds, named law by law
(`graph_scale_dynamics/resources/readings/study_186_judged.json`, 959's notes); its bundle of
08:26Z reads the same, the ladder and ring adding almost nothing (960). **Since 2026-12-05** three builds clean
before 187, the stabilization study (the operator, 12:01 and 12:17). **187 is ready to start (968)**: its third
criterion (`study_187_criterion_3.json`) reads first whether the cleaning moved anything on the runs it shares with
186 (S1 to S3), then 185's predictions and the zone-edge question against the edges 186 found itself; its reader
ran dry on 186's last bundle (968's notes). **187's first start, on 968, stood still**:
its verify campaign (part V, made only by a study whose edges run on other seeds than the record's) was no campaign
of the zone mode, so no worker could take its runs; 969 mends it (`zone_search.OWNED`, `modes.ZONE_PARTS`,
`work_groups.ZONE_PARTS`), rehearsed 187's start in the sandbox, and words P10 for the campaigns there are
(`study_187_criterion_4.json`). **187 runs on 969 since 2026-12-05 22:07Z** on the operator's host, its second
start; how it is read and judged is one page, `docs/agent/past/STUDY_187_READING.md`. **970** makes the verify begin
with the study (`dex_check.sample_first`; the verify campaign in the dex's tier, the dex's own campaign offered
first), shows a size's own limit on the fleet ladder, folds an ended row green, and is the handover of the session
of 959 to 970; 971 to 982 are another context's candidates and 983 their repair, gated; 984 is the handover of
that session, which read 187 (13 of 14 hold); **985 is the door**: the browser keeps the admin token, `?snek=` is a
tab's login, one `.admin-passphrase` above the studies serves each, a wrong token is held a second, a refused press
says why (`docs/OPERATIONS.md`, "Who may control the fleet"); **986 starts by choice**: a box a start on a law's page,
a press of the ticked starts alone, read apart as partial (`docs/OPERATIONS.md`, "Seeds of chosen starts"). **On
2026-12-06 17:10 the operator made the dex the root** and left 186 behind, and at 17:22 approved the plan
(`docs/HISTORY.md`); **987 the law's controls by start**: the boxes in the chains' key, a press that asks first
when a start is hidden, each start's own time, growth and reach alone (`operations/start_costs.py`); **988 the dex
as the root**: what was read in crosses into the written dex only once verified here, the rest held back and named
(`operations/dex_export.py`), the dex every hour a seed was read, "write the dex now" apart from the page with its
steps drawn, and the bundling stage's ten steps drawn and timed; **989, the operator's P0 of 19:14**: a reading
exists only where its seeds are certified, every reading before it unverified prior data
(`docs/agent/CERTIFIED_READINGS.md`); next, `docs/agent/NEXT_BUILD.md`: 990, the handover. What a review watches for: `docs/agent/REVIEW.md`.
**A dex keeps a zone's first mapping** (958 saw it for 186's P5, 968 for 187's P11): 45 of the 50 zones dex 186 records edges for carry edges of
studies 178 to 184, about 45% of which 185 and 186 each found elsewhere on the same seeds; what a dex should record
is the operator's to say after 187 (973). **Since 961 a law is read one way at a size** (`dex_groups.ONE_READING`): each seed a campaign reads, from
its longest run among the campaigns of the same study and starts, its own on a tie; the pages' readings and the
law page reads it too since 962; a campaign's own report and the decider read the campaign's own runs.
A dex is read by `tools/dex.py register`, `tools/class_compression.py`, `tools/paper_keepers.py` and, since 945,
`tools/class_audit.py` and `tools/study_record.py`; a study's bundle by its reader (`tools/study_<N>_reading.py`) and
`tools/data_audit.py`: say first, in one plain sentence, how the study stands, then the cause of each prediction that
fails.

**How a study goes now** (913 to 927). A dex put into a folder's `import/` is read in, and how it is taken depends
on what it carries (`operations/register.py`, `mode_for`): the same science from this host model with its laws'
readings recorded is taken **as recorded**, no law run again; from another host **one reading a zone** is run and
compared; an older dex (every dex written before 918's register ran on a host, 183's among them) or another
science has **every law** run again to N=4,096 and compared chain by chain. A law the folder's design cannot run
is said so at the start and offered to nothing (`dex_check.cannot_run`, 927). **Since 931 a dex taken as recorded
is verified before the zoning**: one law of every zone run here again and compared chain by chain before the second
size, and a zone the second size draws apart read before the first choice; a reading that differs is filed
"otherwise" and its zone searched as the rest. Every law has the condition of each
of its eight starts (`observability/conditions.py`: full, empty, kept, a line, another, dark), read only once the
probes of every seed have ended, and from them its class. A candidate zone is one class inside one term set
(`operations/dex_groups.py`). **A class that keeps a lattice is parked**: no zone, no search, no push. Under
scheme 916 a class is only the words that hold at 4,096 and at 16,384, the second size read on one seed. What is
left is searched zone by zone (`operations/zone_search.py`), up to two more having their edges read aside: the
zones the dex recorded first, from their recorded edges; then the zones in the order of their classes. A search
switches each term off, steps every coupling both ways and halves the gap, each point bought whole in its own
campaign, each step judged by all eight starts against the centre, each edge read again at 16,384. A search that
waits on nothing queued or running gives it up after two hours. **The step that moves all this**
(`operations/focus_step.py`) tries each part apart since 927: a part that fails is put back, noted with the last
line of the tree it went through, shown in red on Home and carried in the bundle, and stops nothing else; a zone
that ends is saved before the next is chosen. **With a dex read in the focus takes zones only**: after the last
one the zoning says done, the push runs its laws side by side (`modes.pushed_may_run` is the one rule for the
claim and the stop) and the blind draw takes the other workers, with `operations/scouts.py` listing a law that
reads above a line from empty or random. The fleet is in one of three modes, never mixed (`operations/modes.py`).
Every way of reading is a named part (`observability/schemes.py`).

**The register and the pages** (`docs/ARCHITECTURE.md`, "The register of zones"). `dex.json` holds zones and
nothing beside them; `readings.ndjson.gz` every reading by its size, run here or imported. The Top page lists the
zones by their deepest reading; the Dex page draws the check, the second size and the zoning as one timeline
(919); a law's page follows its push seed by seed (920), draws sixteen trends over N (922) and since 938 stands in
seven tabs, each a mode (`docs/ARCHITECTURE.md`, "The law page's tabs"), its push table every rung from 64. Since 930 the pages update in place: one four-second tick in `system.js` that every box joins, each answer
asked with the revision last seen and answered 304 with no body when nothing changed (`services/api/revisions.py`),
and a keyed patcher in place of a panel's HTML, so folds, scroll, focus and a plot whose data did not change stay as
they were. A law's page has a tab *in the dex*: every reading the folder's dex records of it over N, by source
(`operations/dex_law.py`); a law never run here opens on a page of its own drawn from them, and a size on the Top page
opens the law that reached it. Since 938 the Top page is one leaderboard of zones, sorted and filtered by any column;
since 939 a seed on a law's page is evolving, then probing, then whole and read, and any rung that ran takes 3 more seeds.

**What 923 to 927, 940 and 941 found** is in `docs/WHERE_WE_ARE.md`, "The trap from empty": the moves are not what stops a
law from empty at small sizes; no lattice law, no parked keeper and no zone's central law mends a damaged lattice, at 16,384 or 2,500 sweeps either; a push's room (925) has
not run on a real host.

**Not found, so not to be assumed**: whether an edge is the law's or the seeds' (187 asks it); whether one seed at
16,384 classes a law as three would; whether keeping read on paper holds on laws it was not chosen on (936's
criterion); what 925's push room does on a host. **Answered to the operator, so not asked again**: the engine caps
the mean degree only; search at 4,096 and confirm at 16,384; a cut seed ran out of work before it came to rest;
`cooling` is for laws with a temperature; a design with no seeds draws them at the start; the engine on a GPU
(`docs/ROADMAP.md`).

**What to build** (`docs/agent/NEXT_BUILD.md`): the overhaul the operator agreed to on 2026-12-03 at 18:30, built
from 946 to 953 by `docs/agent/OVERHAUL.md`. 945 read first: a law's class is its eight settled words, scheme 916 its
projection, its anchored outcomes beside it; a law's terms predict four of its words in five; every start adds to the
others; and no run of P1 from empty, a hundred times longer or cooled, reaches its lattice, so the survey's negatives
are bounded by its dynamics (945's notes). 946 made the dex of contract 3 with its
calibration table inside (`docs/ARCHITECTURE.md`, "The dex of contract 3"); 947 the primitives as rows ("The
primitives as rows"); 948 the seed policy and the registry of starts; 949 the class reader (`docs/ARCHITECTURE.md`, "The class
reader"); 950 the study's state as rows; 951 the pages on the rows; 952 study 186 ready as the proof run; 953
the handover; 954 the operator's points on 186's pages; 955 186 read so far; 956 each start kept and drawn, the new
starts beside the read-in; 957 186 on track, the recompute a press, 187 against 186; 958 the handover, the
proposer's draws off Home, the 5th band's 3D reason said, the comparison giving each cause; 959 186 judged whole, a
longer chain rebuilt as its folder ran it, and the scouts reading no campaign of known answers; 960 the operator's
points of the 5th (a push row's columns one set of seeds, time and memory both lowest to highest, a law's graph counted
to 1,048,576) and 186 closed; 961 one reading of a law at a size and two faults that cost a law; 962 the cleaning's
first half (two presses and a count dropped, the push and the controls named where they run); 963 one price of a
seed's memory (`push.ONE_PRICE`) and one push list (`push.listing`); 964 what nothing calls taken out; 965 the
per-seed view reading the chain from empty; 966 the housekeeping (two dead tables and two tools out, the rest read
and left with its reason); 967 no depth campaign, the push's step named for what it is, campaign where the pages said
batch. What 929 to 970 made: `docs/HISTORY.md`, "What the builds made, 800 to 1048"; in full, each build's notes. 968
wrote 187's third criterion and ran its reader dry on 186; 969 mended what stopped 187's first start; 187 runs on
969; 970 is the handover; 971 to 984 judge nothing and move no criterion: 187 was read at 984, and its judging
and the pass for what is said or made twice stand in the plan (987).

**What went wrong before you, so it is not repeated** (`docs/LESSONS.md`, "What not to do, in short"): a loop
that stopped read as a loop that waited; a fallback nobody had run since the method changed; a comparison that
changed two things at once; a rule judged on the data it was chosen on.

**How the operator works** (`docs/agent/WORKING_WITH_THE_OPERATOR.md`): one plain sentence first; each build an
archive (`GSD<N>.tar.zst`) sent in the chat and a pull request against `main`, theirs to merge; a bundle of the
running study comes back with their words, often mid-build with a dozen points: answer every one at once, give
each its build, and go on. The data wins over any page.

**The builds, in one breath** (each one's notes in `docs/build_notes/`; the operator's words in `docs/HISTORY.md`).
871 to 902: law codes, the dex (882), the zone map (886), a dex read in and checked, a zone searched by stepping
and halving, the N-push, the fleet's three modes. 903 to 912: laws read on paper, zones as classes, the Dex page,
the search buying its points whole, studies 179 to 181. 913 to 917: the keepers parked, zones side by side, every
way of reading a named part, a class the words that hold at two sizes, study 183. 918 to 922: the register of
zones, the pages that read it, a law's page in four tabs. 923 and 924: the planted control, the lattice law from
damaged tori. 925: a push's room. 926: the keepers tested for mending. 927: what stopped study 183, mended; study
184. 928: the handover. 929 to 970: `docs/HISTORY.md`, "What the builds made, 800 to 1048".

## What was live

* **Study 186** runs on the operator's host on 957 (started on 953, 2026-12-04 08:06Z), dex 185 of 07:55Z in its
  import folder: 1 to 4 the blind batches, 5 to 7 the focus's N, S and D, 8 the dex read in, 9 the standing
  controls, 10 the N-push, 11 the zones' edges. Its own plan was done by 21:40 local (the verify 334 of 334, the
  class, 33 zones dealt with, the push); the blind draw and the pushes run on: the operator's of S186-Z10-G0 to
  1,048,576 (since 21:06Z on the 4th, at 262,144 by 00:47Z), the class pushes, and three standing controls the scouts
  took for hits (959 leaves them out from now on). Its bundle and dex of 00:47Z and 00:16Z, taken before the
  presses, were judged at 959; its bundle of 08:26Z reads the same (960). **Closed by the operator** (2026-12-05
  13:04, with its last bundle of 11:57Z and dex of 09:49Z): no recompute; 961 measured its one reading on that bundle.
* **Study 183** (916) ran on the operator's host from 2026-12-01 13:45 local, 182's dex read in; its zoning
  stalled at 00:02Z on the 2nd and its last bundle (04:05Z) is read in 927's notes. **Study 184** is designed
  (927) and theirs to start, 183's last dex in its import folder. 182's last bundle is read in 916's notes, 181's
  in 913's, 180's in 911's. A folder's mode is the flag `fleet_mode`, its push list and the N-push's ladder the focus
  state's `pushed`, `depth_now` and `campaigns.P`; how its dex was taken is the focus state's `register`
  (`docs/ARCHITECTURE.md`, "The fleet's three modes", "A law pushed to the N limit", "The register of zones").
* **Studies 174 to 176** in folders of their own, stopped or the operator's; the baseline bundles are 174's of
  2026-11-24 14:22Z and 175's of 08:35Z. Every older folder (169 to 173, 156, 158) is the operator's to delete.

## The account, as written at 1006

Moved out of `docs/agent/HANDOFF.md` at 1007, the handover, unchanged but for its heading.

**What is asked.** Whether simple local rules make a graph grow a dimension, keep one they are given, and whether that
can be told before a law runs (`docs/WHERE_WE_ARE.md`). Since 2026-11-26 the work is the zone map: a zone is one class
inside one term set, searched by stepping its couplings, and the dex is the register of zones that every folder writes
and the next study reads in (`docs/agent/ZONE_MAP.md`; since 988 the dex is the root, "whatever garbage data goes in
through the import, does not make it to the export").

**What changed on 2026-12-06 19:14, and comes first.** The operator found that readings of runs that never came to
rest had fed probes, classes, zones, scores and the dex since at least 969: S187-Z13-G0's "giant component growing
with N" was a stopwatch, runs cut by their budget at 630 sweeps while still breaking up. **Refuse, never flag**: since
989 a reading exists only where every seed of it is certified (`scaleflow/certified.py`), and every reading made
before 989, in every dex, bundle and study folder, is unverified prior data, kept as a test corpus and a heal
baseline. The whole account, what 989 made and what is left: `docs/agent/CERTIFIED_READINGS.md`. Since 991 a
zero-temperature run doubles its length, and a refused rung holds the ladder and runs on from each seed's own saved
state (991's notes). Since 992 an equilibrium chain's samples are counted over the late
part of its whole run, not its last chunk (gsd-certified-2): the audit on a law with an exact answer found the old
count refused 46 runs of 54 that had reached it (992's notes); since 993 the twin starts are
told apart only beyond their own spread (gsd-certified-3, 47 of 54). Since 994 every run in the dex carries its end,
its verdict and its UTC time, and `operations/dex_history.py` reads from them when each law, size, start and class
first became known and how often it was verified since; nothing expires (the operator, 2026-12-07 04:24). Since 995
each chain's probes are read at the checks of its run where a quarter of the run's work pays for them, kept with the
run and in the dex, and a stretch where they hold is named (`observability/along.py`); a refused size is a gap with
its reason under every plot of the law page. Since 996 study 188 is designed blind, from an empty register, on four
new search seeds (`study_188_design.json`), its criterion committed before any start (`study_188_criterion.json`, P1
to P6) and its reader run dry on 187's last bundle (`tools/study_188_reading.py`). The plan that made every rule final
before 188: `docs/agent/past/PLAN_991.md` (991 to 996, made). **Since 997 a dex whose runs carry no verdict is read in as
unverified prior** (`operations/prior.py`, the register's fourth mode): every law run here again, none of its
readings, zones or scores taken, nothing of it written out; T8 on dex 187: 162 of 162 sampled runs to the bit on their
own branch (997's notes). **Since 998 the fleet never idles with work queued and a law is
named by its class and hash**: 188's fleet stopped at 10:15:27Z on 2026-12-07 (a refused size above 4,096 never
reached the engine, six laws were left live with no work, one the last neighbour of the law in focus, and the zone
search barred the 337 queued blind runs); a refused rung now reaches the engine at every size, a buy that made no
work twice parks its law, and a mode leads without barring, the blind ladder on every worker the zone leaves free
(998's notes). A law's name is `C<n> ffff~ffffffff~ffff` on every page, its study code its
history. Study 189 is 188's design on new seeds on 998 (`study_189_criterion.json`, P1 to P7, read by
`tools/study_189_reading.py`). 999 to 1005, each in its notes and in `docs/ROADMAP.md`'s "Made" entries: the pages'
ladder and names (999, 1000); the controls given up, a law hand fed through the import folder (1001,
`operations/hand_fed.py`); every law of a dex classed from its own readings, its trail and the class table (1002,
`dex.with_classes`); the dispute protocol, and the heal of dex 187 run dry as study 187h (1003, `operations/heal.py`,
`tools/dex.py heal`); a law classed before anything runs around it, each term switched off first (1004,
`focus.class_parked`, `zone_search.KNOCKOUTS`); the fleet's order read from every bundle's runs, and study 190
designed, its criterion P1 to P10 committed before any start (1005, `observability/fleet_order.py`).
1006 makes Home the blind map: in the study's view the landscape, its counts, the Top 100 and the fleet ladder's
candidates read the campaigns of group A alone (`study_scope.merge_landscapes`' `blind_counts`; **every group** under
Which laws shows the rest), a law the dex has classed leaves the Top 100, and a table of each start of the blind draw
size by size (`observability/start_table.py`, `GET /api/starts`, read from a bundle by `tools/start_table.py`) drives
the plots below it, beside the fleet's last hour (`GET /api/fleet-order`; 1006's notes).
**The plan from here: `docs/agent/past/PLAN_1002.md`** (the operator, 2026-12-07 16:57: the foundations first, classes in
place of zones): the Dex page the register, Top with the Explorer (1007); 189 and healed 187 merged (1008); predicting
before running (1009); the handover (1010). No dex goes into 189's import folder until the operator says its blind mapping is
confirmed.

**What runs.** Study 189 on 998 on the operator's host from about 13:30 on 2026-12-07, in a new folder with nothing
in its import folder (the operator, 11:29, 11:49 and 13:39), stopped for its bundle of 15:53:20Z (16:57: "we can stop,
report and start a new study from scratch any time"); its dex of 15:58:19Z and that bundle are read in 1002's notes. Study 188, on 996, stopped working at 10:15:27Z that day; its last bundle
(`study_188_2026-12-07T10-26-05Z`) and dex (`dex_188_2026-12-07T10-03-56Z`) were sent at 11:29. Study 187 stopped at
2026-12-06 21:47:08Z (`/data/projects/GSD/187/main`), its folder and scratch kept until its dex is healed. Its last
dex is `dex_187_2026-12-06T21-43-59Z` (two minutes after the `21-41-32Z` its record was pinned from) and its last
bundle `study_187_2026-12-06T21-35-43Z`, both sent at 09:55; the tree holds their record and census
(`graph_scale_dynamics/resources/readings/study_187_record.json`, `study_187_certified_census.json`), not the files:
ask for them by name.

**How the operator works** (`docs/agent/WORKING_WITH_THE_OPERATOR.md`): one plain sentence first; each build an
archive (`GSD<N>.tar.zst`) sent in the chat; two gates at once (`docs/agent/ENVIRONMENT.md`, section 9); points come
mid-build, often a dozen: answer each, give each its build, and go on. Their words, dated: `docs/HISTORY.md`. A
question is theirs only where the answer changes what is built; otherwise take the advised default and say so.

**What went wrong before you, so it is not repeated** (`docs/LESSONS.md`, "What not to do, in short"): a loop that
stopped read as a loop that waited; a fallback nobody had run since the method changed; a comparison that changed two
things at once; a rule judged on the data it was chosen on; and since 989, a reading taken from a run that had not
come to rest. How the work came here, 871 to 989: `docs/agent/past/HANDOFF_STORY.md`.

## What waited at 1006

Moved out of `docs/agent/HANDOFF.md` at 1007, unchanged but for its heading.

* **Asked at 997, each at its default** (`docs/ROADMAP.md`, "Questions for the operator"): 188 keeps running on 996
  as designed; the five known-answer laws shipped by 1002 as a reference dex read only when dropped in.
* **The pull requests**: 902 to 927 merged (#44 to #64); 928 (#65), 929 (#66), 930 (#67), 931 (#68), 932 (#69),
  933 (#70), 934 (#71), 935 (#72), 936 (#73) and 937 open, each stacked on the one before, theirs to merge in that
  order. 931 to 937 are for the next study. 938 to 944 went to the operator as their archives alone: their session
  could not push to the repository, so their pull requests are opened by the next session that can, on `build-937`;
  945 to 990 the same.
* **Studies 185 and 186**: 185 ran on 942 to 944 and is the overhaul's reference (its record committed at 945);
  186 is the overhaul's proof run, its design and criterion 952's (`docs/agent/OVERHAUL.md`, "Study 186"), running
  since 2026-12-04, read so far at 955, 957 and 958, judged whole at 959 on its bundle and dex taken before the
  presses and read again at 960 (the same); 187 is read against that dex, `dex_186_2026-12-05T00-16-12Z` (957), and
  starts again on 969 in a new folder as the stabilization study (its first start, on 968, stood still), its fourth
  criterion committed (**said at 968**: its P11 reads against the edges 186 found itself and its P3 band is 26 to
  43; **said at 969**: P10 worded for the campaigns there are; **asked at 968**: after 187, should a dex record a
  zone's latest search). **Answered 2026-12-05 12:17** (to six decisions of
  12:05; **asked at 965 and answered 17:32**: the housekeeping of 966 before 187; **asked at 966 and answered 18:56**: the focus's depth names renamed to the push before 187, and campaign the pages' one word, both made at 967): the ladder and ring campaign and the recompute press dropped, the tools of finished pilots and studies
  archived, the standing controls' ladder to 1,048,576, one price of a seed's memory for the table and the push, the
  pages saying class and zone; the order 961, 962, 963, then 187. **Asked at 961 and answered 20:11**: the cleaning is done; 968 is the build 187 starts on. **Asked at 954**:
  whether a seed's window above the sizes a law ran should take its class's other laws in (`docs/ROADMAP.md`,
  "Questions for the operator"). A class is the outcomes a zone's starts reach (2026-12-01 16:27); since 945
  read as a law's eight settled words, the outcomes beside them.
* **Answered 2026-12-02 10:08**: the budget inside a first chunk, option C: every first chunk priced before it
  starts, every seed past its budget noted (929 notes, 933 prices). Open: what the pages call a class (932), how
  much a dex taken as recorded is verified before zoning (931); `docs/ROADMAP.md`, "Questions".
* **Asked on 2026-12-01 and not yet built** (`docs/HISTORY.md`): the law page's third and fourth tabs as
  sixteen plots, each start's degree (`docs/ROADMAP.md`); a size between rungs and the first seed read at once,
  which wait until the zoning loop is right (2026-12-02 05:08). **Answered 2026-12-03 10:11**: the laws that
  clear a damage run longer and larger (941). **Answered at 942 and 943**: a seed's budget a ceiling from its first
  chunk, the price fitted over three sizes (943). **Answered at 944**: the push keeps what ran, a press runs first,
  and the overhaul is the next context's (2026-12-03 14:21). **Answered 2026-12-03 18:30**: every recommendation
  of the overhaul's plan, 945 to 953 (`docs/agent/OVERHAUL.md`). A GPU: answered (`docs/ROADMAP.md`).
* **The plan to 930 and its questions** (`docs/ROADMAP.md`, "Next, in order", item 2, and "Questions for the
  operator"): a size between rungs kept out of the frozen score; whether a manual push stops the zone search too.
  Answered at 17:40: two reserves of 10 GB; the tabs' plots ours to choose for now.
* **Older questions, open** (`docs/ROADMAP.md`, "Questions for the operator"): 913's (an untouched start's runs;
  **a thinned tesseract kept or changed**: 915 carries both readers, `quarter` in force); 910's (where a zone's
  class is read); 909's (the degree a start ends at in the fingerprint; each probe's peak memory); study 176's
  standing controls kept as a tick.
* **Where the older data's archive goes public** (`docs/ROADMAP.md`, "Questions for the operator", from 902): a
  GitHub release now, recommended, and a Zenodo record with a DOI when the paper goes out.
* **The sampler** (`docs/ROADMAP.md`, "Still open from before 886", item 1): whether a known law must grow its geometry from empty before more
  compute goes to blind laws from empty. 945's reading C: P1 does not, a hundred times longer or cooled; replica
  exchange and a graph grown node by node are the next ways to try, after 953.
* **Folders**: every pilot folder once read is theirs to delete.

Builds go on without them while nothing waits on them.

## What was live at 1006, its first entry

* **Study 188** runs on 996 on the operator's host, blind, from an empty register; its criterion is
  `study_188_criterion.json` and its reader `tools/study_188_reading.py`. Nothing built since applies to its folder
  unless the operator says so (998 changes no run and may). **Study 187** stopped on 2026-12-06 at 21:47:08Z; every
  reading in it is prior data since 989 (`docs/agent/CERTIFIED_READINGS.md`), and its last dex,
  `dex_187_2026-12-06T21-43-59Z`, is read in as unverified prior since 997 and is the input of the heal's dry run
  (999). Earlier studies and their folders: `docs/agent/past/HANDOFF_STORY.md`, "What was live".

## The rules that hold, newest last, as the handoff listed them to 1073

Moved here whole at 1074 from `docs/agent/HANDOFF.md`, "In five minutes", to keep the pages read first inside their
budget; each build's notes say how.

**The rules that hold, newest last** (each build's notes say how). Refuse, never flag: a reading exists only where
every seed of it is certified, and every reading made before 989 is unverified prior (`docs/agent/CERTIFIED_READINGS.md`).
A dex whose runs carry no verdict is read in as unverified prior (997). The fleet never idles with work queued, and a
law is named `C<n> ffff~ffffffff~ffff` (998). Every law of a dex is classed from its own readings (1002). The dispute
protocol writes each law's decision into its trail, and `tools/dex.py heal` reads a record against a folder that ran
it again (1003). A law is classed before anything runs around it, a frozen one parked (1004). The fleet's order is
said once and read from its runs: a press of the operator's, the push, class work, the blind draw on what is left
(1005). Home is the blind map (1006), with no control of its own and the fleet's last hour under Now researching; a
region the page redraws is patched in place, so no tick closes an open dropdown (1008). In the blind draw the budget
is a maximum and an uncertified chain acceptable, in classifying none is; the push climbs only on a size read and
runs no seed twice (1009). Every certificate failure names its chain, and a bundle says
which start held each seed back (1010). Home reads the blind draw alone but for Now
researching, the whole fleet's, and the Top 100 has one checkbox for classed laws (1011). The Top page is one row a
class, ranked by the size its central law reached; the Explorer stays a law by its hash (1012). A bundle carries the
folder's class register and a reading takes its numbers (1013). A class runs in two campaigns of its own, made
when the focus first takes one of its laws, the law kept in the campaign it was found in (1014). A class takes its
number in the order its laws were first found, a record's certified classes numbered before its laws are read
again; dex 187 read again on 1014 for 45 minutes keeps H1 and H2, about 157 core-hours left (1015). The
handover: the plan from 1017, two constants folded (1016). Each start has its own room in a seed's budget: a chain
that spends it ends alone, refused on its own, and the rest run on; the compact record keeps each failure's chains
(1017). In the blind draw each start is read on its own verdict, a start refused at N stopping there and the law
climbing on its chain from empty; classing reads as before (1018). A job carries its start list, so a refused start
is not run at the next size and a press of chosen starts runs in its law's own campaign (1019). The bundle says per
start what was refused, the dex's contracts have one home and `gsd-dex-4` is freed for a dex of each start (1020).
The certificate is audited per start and the dex of each start is contract 4 (1021). A class's zone search runs in
its own campaigns and a class is held by its words (1022). A run the dex records replays onto a time grid, every probe
group measured at each stop with its price (1023, `tools/record_by_replay.py`). A record healed by the folder that read
it again merges with other dexes, its classes matched by their words, every class with its centre and bounds (1024,
`tools/dex.py make --heal`); the merge of 189 and healed 187 is a host step once 191 has run. The handover: the
plan from 1026 (1025). A dex uploaded on the Dex page goes into the import folder; each dex read in keeps its own
mode, progress and price, and its laws run again on the seeds its record ran them on; a dex whose laws carry no
reading of their starts is read as every law on any host (1026). A dex read in later keeps its workers while its laws
are owed; one dex is taken at a time; the folder's dex heals a prior record at every write (1027). A class's push waits while
a dex read in is owed its check; the press keeps a prior record apart as a folder does (1028). The Dex page is the
register: what it is doing, the classes of the last dex written with their centres and bounds, and a merge button
that presses the folder's newest dex with dexes ticked in the import folder (`dex_press`, the rule of `tools/dex.py
make`); the sync's phases said for each dex read in (1029). A seed runs once whichever campaign asks: a run whose
twin is done and measured elsewhere is written into the campaign that asks with its chains and measurement, one
whose twin is in flight waits for it (`kept_runs`, `JobStore.keep_job`, `wait_for_twin`); a law is put into a
campaign one way (`campaign_laws.put`) (1030). Every dex is written in contract 4, the dex of each start; the Dex
page says the heal whole, each unread seed of a record with why (`heal.unread_why`); an upload is kept beside the
focus's trimmed events (1031). How few rules tell the classes: a tree over each law's own numbers, held out on five
folds, each start's word alone too, kept at every write and drawn on the Dex page (`research/compression.py`,
`tools/class_rules.py`) (1032). The early gate replayed on 190 and 191 and measured in every dex since, holding
nothing: much to spare (39% of 190's hours at 4,096 and above) at a miss in 30 laws held, 9 behaviours never seen;
what missed nothing spares 1% (`research/early_gate.py`, `tools/early_gate.py`) (1033). Study 192, the default
explore from empty, designed with its criterion and reader; a law a dex only ranks is no reading, so dex 191 reads in
as recorded (1034). The dashboard holds the operator's tabs: one event stream a browser, hidden tabs silent, the
operator's actions on a lane of their own, a slot held only for the work and every read under its asker's deadline
(1035, `docs/agent/past/PLAN_DASHBOARD.md`). A viewer reads snapshots, the dashboard's connections lent from one pool,
the overview rebuilds taking turns (1036). One event stream from the API for every browser; a full door refuses at
once (1037). A class's own campaigns rest once their laws are decided, nothing is queued and the focus has moved
on, and wake when work is put into them (1038). A folder's dex is written in a process of its own, and a law
with no class number runs in the shared campaigns; the dashboard measures itself (1039). A claim that names no
process holds no write: it is set aside at once (1041). A law held back travels with its spec and why, and the merge
runs in the writer's process (1042). The classes are merged into behaviours, an unread start agreeing with any word,
and every curve is held out by zone as well as by random folds (1043). The write's first step is eleven timed parts,
its bar moving through them, the times kept in the dex; an answer above 4 MiB goes compressed (1044). The behaviours' 18 rules grown on dex 191 are committed before 192 is
read, judged each zone once (`tools/compression_prediction.py`, 1045). Deferring what the early gate would hold, replayed
on 191, reads the rest only 0.9% of the hours sooner: measured, not adopted (1046). The lists of names many modules shared have one home, `domain/names.py` (1047). The handover: study 192 the
baseline, the plan from 1049 (1048). The push reads the size it ran itself, its law's base block read where its kept
seeds ran, and says why it waits; a press stamps its time; every page shows times in the browser's zone; the fleet's
last hour left Home; a bundle holds the focus while it is made; 192's density prediction is committed (1049). The roadmap is a tree of files, `docs/roadmap/`, the operator's register
file its first; the measurement register is one list, `docs/MEASUREMENT_REGISTER.md`, every value of a dex and a
bundle named once (1050). The graph archive keeps every start's final graph of each run of a pushed law and of each
class's central law in the folder's `var/graphs`, named by its hash, with its origin; a replay gives the same bytes on
every engine; a register entry runs over it in one command (`tools/graph_archive.py`); the dex names each archived
graph (1051). The seed spread is carried beside each readout, recorded only, and read on a bundle by
`tools/seed_spread.py`; a pushed law is scored on its home board at the sizes its push ran (1052). Every run reads
the twin starts' cheap metrics at each chunk's end, the course of a run, into its compact evidence and the bundle's
chain rows from 4,096 (1053). The healing of a law's own space is built and priced, its known answers committed before
they ran (criterion 1 failed one check as written and is kept; criterion 2 beside it), `tools/own_space_healing.py`
(1054). Study 192 read on its bundle of 14:38 (`docs/agent/past/STUDY_192_READING.md`, 1055). The class reader in shadow:
"another dimension" kept only where d_V settled and the reach grew as d says, `tools/class_shadow.py` (1056). Healing
with the probes read once under criterion 3, and the own-space screen of a dex's central laws,
`tools/own_space_screen.py` (1057). What every class's central law must hold: the register's `of_central_laws`, the
folder's store `central/` and the dex's `central` section, `tools/central_laws.py` (1058), filled in by the folder
itself on the fleet: the controller's tick "the central laws' readings", a campaign of focus part `C` (1059). The
handover: the plan from 1061 (1060). The Dex page is ten boxes, twice Home's, each opening on its numbers, a growing
list scrolling in its box or behind a fold with its count (`docs/agent/DEX_PAGE.md`); a push never waits on a seed only
queued where the fleet's mode serves no run, a seed it waits on is a worker's first claim wherever it is queued, and it
says queued and running apart with since when; a run's last doubling is read from its course
(`tools/doubling_reading.py`); study 193 proposed (1061). A zone campaign with a run left queued is in the fleet's
mode before the blind ladder, so no queued run waits on a mode that serves no one; a new roadmap is confirmed by the
operator before its first build (1062). The dex carries each chain's course and its write counts the cells
still moving over their last doubling (`observability/doubling.py`), recorded only (1063). A design may arm a
size's floor: from the size it names, no seed of a law ends a passed run below the most multiplier a smaller size of
it reached (`scheduling/run_length_floor.py`); no design arms it before 193 (1064). Two readings of a law at a
size are a repeat only on the same chains' moves (`tools/repeat_reading.py`: none of dex 192's fails); a chain's
seconds are every chunk it ran; a slot is owed only to a run a freed worker would take first, never to one its zone
set behind (1065). Study 193 is committed and not started: 192's draw on new seeds with the floor from 1,024 in its
campaigns' `limits`, dex 192 in its import folder, R1 to R7 read by `tools/study_193_reading.py`; decisions 3 and 4
taken by their other option (1066). A law the operator pushed takes slots within seconds as a press does, and a law
the push ended is reopened when pushed again (1068); a run reads its law's floor where it ends, and a refusal stands
against every push but the operator's own (1069); the import folder reads itself (1070); 193 committed again (1071)
and a third time (1072); the handover (1073). A study is a number
(1007): 191, once the heal of
dex 187, is the merge since 1026. How the work came here, the five minutes as written at 1006 among it:
`docs/agent/past/HANDOFF_STORY.md`.

# The handoff as it stood at 1097

Moved here unchanged at 1098, when the page was written anew: what each build from 1080 to 1097 told the next, the fleet's loop in detail, what was live
and what waited. Where it says a study runs, it is 193 or older, and closed.

### At 1097, first

- **What 1097 made** (1097's notes): one test for staying in the dex (`operations/retired.py`), made each time a dex is
  written and each time one is read in: a law whose every start that came to N=4,096 ended empty, full or in pieces, on three seeds, with nothing
  more read anywhere, is a record only. It is not run, stays in every later dex, and one press runs it again. 139 of the 1,060 laws of 194's dex
  of 14:47Z, `eb08` among them.
- **And**: where a design says `no_longer_past_budget`, no longer run is bought in the blind draw for seeds the budget ended; 194's does not,
  195's will (the operator, 2026-12-17 16:35).
- **What runs**: study 194 on the host; 1097 changes none of its decisions. Advised at 17:15: pause its campaign 4 (the dex, whose laws left at
  65,536 say little that is new) so that the listed laws get every worker, then close it.

### At 1096, first

- **What 1096 made** (1096's notes): two dexes compared, "did anything change in the landscape?"
  (`research/landscape.py`, the fold on the Dex page, `tools/landscape.py`): the runs made again, the same laws both ways at like length,
  chance, what no law showed before. It is what a new term or directed graphs will be read by.
- **And**: where a design says `one_length_from`, a law's sizes are read at the longest run any of them needed
  (`decisions/one_length.py`); 194's does not, 195's will, from 1,024, with the floor from 256 (the operator, 2026-12-17 14:47).
- **Two faults 194 meets, mended**: a run its floor took past x64 failed for good once it was stopped (one law so far; given
  back at the next start), and a seed that had ended hid its second run on its law's page.

### At 1095, first

- **What 1095 made** (1095's notes): a law goes on while any of its starts is at rest, where its
  study's design says `any_start_climbs`; 194's does not, 195's will (the operator, 2026-12-17 10:44).
  `tools/stopped_by_empty.py` names the laws 195 begins with.
- **And**: a law read in from a dex draws all sixteen plots of its page at once (`dex_law.imports_of`); every size keeps its run
  (`over_run`), so a dex written on 1095 gives all sixteen on the next import. Dex 193 lacks triangles, squares, curvature,
  energy and the run: 194's runs fill them, for which its host wants 1095.
- 194's first bundle (2026-12-17 12:00Z, on 1093) is read in part: `docs/agent/NEXT_BUILD.md`.

### At 1094, first

- **What 1094 made** (1094's notes): the dex's laws run one size at a time from N=64 up, each size
  compared before the next opens, the listed laws in the gaps (`operations/bottom_up.py`); the strip is steps, each with a
  bar and when it ends; a size past its expected time is said; Home, Top and a law's page show 194's laws.

### At 1093, first

- **What 1093 made** (1093's notes): 194 runs every law of dex 193 again to 65,536 on its
  record's seeds, each start on its own certified seeds, and compares them; a confirmed law says up to which N; a reading
  cut short gives way to the folder's own; S6 and S7.

### At 1092, first

- **What 1092 made** (1092's notes): 194 as a list of 429 laws with no gate holding and a focus
  that starts nothing by itself; the skip rule with its two checks, its criterion S1 to S5; the list of behaviours live on
  the Dex page; the law page's table N, seeds, the starts, progress.

### At 1091, first

- **193's heal steps waited on the push list's last 64 laws** (1091's notes): healing took 22% of
  the hours and says nothing of larger sizes; a start's word at 1,024 is its word at 65,536 in 93.6%, at 4,096 in 96.0%.

### At 1090, first

- **The handover** (1090's notes): 1081 to 1090 applied to 193 on 2026-12-15 in one restart;
  the plan from 1091 proposed (`docs/agent/past/PLAN_1091.md`).

### At 1089, first

- **The paper's skeleton** (`docs/paper/SKELETON.md`): four claims, each with its reader, reading, table, figure and
  what it lacks; no prose before 194's first bundle.

What 1082 to 1088 made is in their own notes (`docs/build_notes/`).

### At 1081, first

- **What runs**: study 193 on 1080, and from 04:48Z on the 15th nothing. The focus's step failed at every try from
  2026-12-14 16:48Z (`KeyError: 'kept'`, `operations/push_ladder.py`): a pushed law that became its class's central
  law owed three more seeds at N=1,024, no other campaign kept one, and the line that reports the kept runs raised.
  A failing step saves nothing, so the push's lead never ended and nothing was chosen once the blind draw's last law
  was read. **1081 mends it and makes each law of the push a guarded part**; applied with a restart, the push list (6
  central laws, 39 scouts) and the heal step take the fleet.
- **What 1081 made** (1081's notes): that; a size short of the design's six owed the seeds
  it has not run (`push_ladder.owed`); a central law's reading keeps its slot against the mode (`pressed.one_unit`);
  a dex write keeps what it read (`operations/dex_kept.py`: the second write of an unchanged store 0.4 s where it took
  3.7 s in the sandbox's measure, 75 of the host's 99 s the two parts it spares); the Dex page's strip six steps; the
  law's page one table of sizes, starts and seeds with a memory chart beside the time's; the dex's readings dotted
  among the chains, the dex tab gone.
- **What 193 says on the 15th** (`docs/agent/past/PLAN_1081.md`, "Where it starts"): the blind draw done, nothing above a
  line from empty or random; R1 and R6 fail, R2 and R7 hold; G2 fails now on one law in 175; healing read on 52 of 80
  central laws, 13 whole, the restoring share falling with N (56%, 44%, 31%) and a kept start not healing (5 of 120).
- **What waits on the operator**: apply 1081 with a restart; the plan to 1090 and its eight decisions, first whether
  193 runs its push list and heal step out and closes at 1083, and whether 194 is the classes' finite-size study.
- **What the next session does first**: 1082, the heal step finishing by itself (`docs/agent/NEXT_BUILD.md`).
- **Seen once, not explained**: `tests/unit/test_the_dashboard_measures_itself.py`, the record's file kept a row
  that was not the api's, in one full lane on the untouched 1080 tree; three runs alone pass. 1087's row.

### At 1080, first

- **What runs**: study 193 on 1073, since about 21:25Z on 2026-12-12, the final dex of 192 read in; its first bundle
  (09:39Z on the 13th, 1,897 of 10,000 blind laws) read at 1076, a progress reading: R1 and R6 fail, R2, R3 and R7
  hold. 192 stopped; nothing more is read from it (the operator, 2026-12-13 13:44), so R4 stays unread.
- **What waits to be applied**: 1074 to 1080, in one restart of 193's folder (pull requests #113 and #114 merged;
  #115 to #118 and 1080's after them, each on the one before). 1077 changes what 193 runs: a size of a law is taken
  only once its smaller sizes from the floor's start have ended in its campaign, and a run reads its floor at its
  start. The rest add readers and pages.
- **What the session of 1074 to 1080 found** (each build's notes): the dex's gates committed again with no guessed
  bar, the twin key holding no law of 193's (dark twins at 1,024 grew by 4,096 in 26 of 636 blind laws); R1's 1,333
  chains under the floor, four ways around one check (868 never passed, 287 before a longer run elsewhere, 112 in the
  push's ladder, 66 the floor's own); the edge search 40% of the hours, two of three edges it reads again at 16,384
  moving, and readings moving under unchanged words along 27 of 38 step lines; analysis keeping up with every run.
- **The operator's rules of the session**: a gate saves about a quarter of the compute or is not added (13:44); no
  guessed bar, a count of exceptions or their own number (11:08); a size depends on its lower rungs being filled
  (13:57); classes, not zones (14:31).
- **What waits on the operator**: the plan from 1081 and its four decisions (`docs/agent/past/PLAN_1081.md`), first whether
  194 drops the edge map for each class's response (`docs/agent/past/STUDY_194_DESIGN.md`, about 40% of the hours less);
  whether probes are made resumable (the frozen measurement code).
- **What the next session does first**: 1081, 193's second bundle (`docs/agent/NEXT_BUILD.md`).

### In five minutes (written at 1007, the handover, for a context that opens this archive cold; kept true at 1016, 1025, 1034, 1040, 1048, 1060, 1067, 1073 and 1080, the next handovers)

**What is asked.** Whether simple local rules make a graph grow a dimension, keep one they are given, and whether that
can be told before a law runs (`docs/WHERE_WE_ARE.md`). A law is a few weighted terms of a graph's local structure
under Metropolis moves, run from eight starts (empty, random and six lattices) at sizes 64 to 65,536 and read by its
probes. Since 2026-12-07 16:57 the foundations come first: a dex that can import, review, heal, append and share its
readings, and classes in place of zones; since 2026-12-08 each start is its own pattern, judged on its own history
(made, 1017 to 1024, `docs/agent/past/PLAN_1016.md`); from 1026, two dexes merged in study 191 (made, 1026 to 1031); from 1031, the classes compressed to the fewest rules
that predict them, a dynamic gate on them, and study 192 started empty (`docs/agent/past/PLAN_1031.md`). Since 2026-12-13 the dex
is trimmed and compressed first, a gate is added only where it saves about a quarter of the compute, and a law's
neighbourhood is read as its class's response to a step of each coupling rather than an edge map, if the operator
says so (`docs/agent/past/PLAN_1081.md`).

**What the data says now** (the final dex of 192 and 193's first bundle, read at 1074 and 1076): dex 192 holds 614
laws in 407 zones, 352 classed in 70 classes, 551 at zero temperature; none grows more than a line from empty or
random, most only keep a lattice they were given, and every lattice start kept at 1,024 was still kept at 4,096 and,
where read, at 16,384 (232 and 182 of them). 193 reads that dex again at a run length that does not fall with size:
its first bundle says 192's large-N rings were their run length, that the blind draw rises as 192's did, and that
the floor holds for all but 4% of sizes, the rest explained (1076's notes). Where the hours go
and what the edge search buys: 1078's notes.

**The rules that hold** (each build's notes say how): the list as the handoff kept it to 1073 is `docs/agent/past/HANDOFF_STORY.md`, "The rules that hold, newest last". Since: the report pointer is kept by one writer at a time, and the dex's gates are read measured only, apart from the early gate the dex writes, their bars for 193 committed before any of its bundles was read (1074). The Dex page opens on one strip of steps drawn from the register, the phases named as its steps, their stored keys kept (1075). A criterion committed again names the one it replaces and keeps it under its hash; `/api/focus` leaves a fold's rows out and keeps its count, the rows read when it opens (1076). A size of a law is taken only once its smaller sizes from the floor's start have ended in its campaign, and a run reads its floor before its first chunk (1077). What a choice saves is priced against all the study's hours, by part and size (1078). A start's time a seed is priced from its trend over N, the host's load beside it (1079). The plan from 1081 is proposed with its decisions, nothing of it acting before the operator says so (1080).

**What runs** (the host as of 2026-12-12): study 192 started empty on 1041 in a new folder (`docs/OPERATIONS.md`,
"Study 192"), dex `dex_191_2026-12-10T22-17-49Z` read into it on the 11th, on 1068 since the 12th. Read at
1068 on its bundle of 08:54Z and dex of 08:41Z (1068's notes): C1, C2, D1, D2 and E3 hold,
E6 fails (12.7%), E7 misses 2; 37 of 69 central laws hold healing at all three sizes. Study 191 closed: its final
bundle `study_191_2026-12-10T20-25-03Z` read at 1042, its folder kept only until the operator removes it. 190, 188 and
187 stopped (187's folder kept); 189 on 998.

**The plan from here: `docs/agent/past/PLAN_1081.md`**, proposed at 1080, nothing of it acting before the operator says
so: 193's second bundle (1081), each class's response (1082), 194 committed (1083), resumable probes on the operator's
word (1084), the words and the clean (1085), 194 started (1086), the handover (1087). `docs/agent/past/PLAN_1074.md`: 1074
to 1080, made, its rows from 1077 changed at the operator's word. `docs/agent/past/PLAN_1068.md`: 1068 to 1073
made, its later rows taken into `PLAN_1074.md`. `docs/agent/past/PLAN_1061.md`: 1061 to 1067, made. The plans before it, as made: `docs/agent/past/PLAN_1060.md`,
`docs/agent/past/PLAN_1049.md` (1049 to 1060), `docs/agent/past/PLAN_1048.md`, `docs/agent/past/PLAN_1042.md` (1042 to 1048),
`PLAN_1040.md`, `PLAN_1035.md`, `PLAN_DASHBOARD.md` (1035 to 1039), `PLAN_1031.md`, `PLAN_1026.md`, `PLAN_1016.md`.

**How the operator works** (`docs/agent/WORKING_WITH_THE_OPERATOR.md`): one plain sentence first; each build an
archive (`GSD<N>.tar.zst`) sent in the chat; two gates at once (`docs/agent/ENVIRONMENT.md`, section 9); points come
mid-build, often a dozen: answer each, give each its build, and go on. Their words, dated: `docs/HISTORY.md`. A
question is theirs only where the answer changes what is built; otherwise take the advised default and say so.

**What went wrong before you, so it is not repeated** (`docs/LESSONS.md`, "What not to do, in short"): a loop that
stopped read as a loop that waited; a fallback nobody had run since the method changed; a comparison that changed two
things at once; a rule judged on the data it was chosen on; and since 989, a reading taken from a run that had not
come to rest. How the work came here, 871 to 989: `docs/agent/past/HANDOFF_STORY.md`. Since 1007: a file sent in the chat is checked by its first bytes
before it is read (the dex of 2026-12-08 arrived as text).

**The first message of a new session**: one sentence on where things stand (193 running since the 12th at about
21:25Z, its first bundle read at 1076; 1074 to 1080 made, to be applied in one restart), then the next build of `docs/agent/past/PLAN_1074.md` (`docs/agent/NEXT_BUILD.md`).

### The loop in detail: the fleet, a zone's choice, a zone's judge

**The fleet now** (893, 894, 903; the operator's words of 2026-11-27 10:35 and 2026-11-28 09:43 in
`docs/HISTORY.md`): the fleet is always in one of three modes
(`operations/modes.py`, the flag `fleet_mode`), named on Home beside Now researching and on the Top page. **The
N-push** while the Top page's push list holds a law, and since 903 the zone search (or, with no zone at work, the
blind ladder) beside it on the workers and memory its seeds leave free, its seeds claimed first and their slot split
kept (896): the first law runs its whole ladder again from N=64 in a
campaign of its own (part P, `operations/push_ladder.py`), 3 seeds a rung as every law's ladder runs (900), all at
once while memory holds them, else in passes; when not one
seed of the next size fits the host's memory, or at N=1,048,576 unless the operator pushed the law past it (897; the
operator, 2026-11-27 15:47), the law leaves the list and the next is pushed. **The zone search**
while a zone has work: the dex read in taken as its record allows (918), then the zone chosen, its laws judged, each parameter
stepped and halved, the edges read again, its central law pushed to 65,536 (914; it joins the end of the list); the
slots the zone leaves free run its lines' next points ahead, three verdicts on (914), and a search whose edges are
bought steps aside for the next zone (914, `zone_search.step_aside`; a search aside is zone work). **The blind ladder** with its gates leads when no zone is in hand, and
since 998 runs beside the zone and the push on every worker they leave free, its newest run giving its slot, its seed
saved, to a run of the zone that waits with no worker free (`pressed.makes_room`); 188 stopped on the bar before. A run
the mode leaves out stops within two seconds, its seed saved; a zone's run goes on when a law is pushed (903).

**The zone choice now** (903, 913). Every law is read on paper first (`research/degree_screen.py`): a family whose
degree terms force it (empty, pairs, rings, the cap) is written on paper and never run. P1, the lattice control,
comes before any law of the dex, in the focus's seeds campaign (`zone_choice.KNOWN_FIRST`). Since 913 the dex is
classed inside the check's own pass (`dex_groups.group`) before its first zone is chosen; parked laws are left out
(`dex_groups.parked`); the zones go in the order of their classes (`dex_groups.order_of`: what reads above a line
from empty or random, the changers from sound to breaking, the lines), then by the paper's rank and size; a
candidate zone is searched once (`dex_check.searched`); a zone a dex brings is searched again from its recorded
edges unless its centre is parked (`dex_check.imported_first`, 907); the ring method takes no law the dex's zones
hold (`focus._chosen`).

**The zone's judge now** (915: `schemes.judge_by_margin`, by the scheme the centre's reading names; `docs/ARCHITECTURE.md`,
"Schemes"). A start differs between two laws where its state differs and a number both read is apart by more than
three of the seeds' standard errors or its floor; on 181's bundle its edges hold at 16,384 on 11 of 12, 913's on 12
of 14, the curves' on 36 of 80, and of 182's first four edges it finds none. A folder that names no scheme is
judged as at 913 (`conditions.alike`).
The centre is read where its steps are, in the search's own campaign E, and again at 16,384 where its edges are
(904, 910); since 918 a centre the register holds as recorded needs no run in the dex's campaign
(`zone_search.as_recorded`). A point is bought whole and read when its runs, probes and summaries have ended. Zero
first (907): every term switched off is read before any line steps, and a term whose absence changes nothing is
never stepped. No line on beta, locality or the swap share (the plan's `search.kinetic_lines`; 905's checks at rest
are behind it). A centre its own reading classes a keeper ends `parked` before any step. A seed and its probes are
one unit of work (906); every page follows the fleet's event stream (894). How each part works:
`docs/ARCHITECTURE.md`, "The condition of every start, a law's class, and parking" and the two after it.

### What is live

* **Study 193**, committed at 1066, again at 1071 and a third time at 1072, started on the host on 2026-12-12 at about
  21:25Z with `dex_192_2026-12-12T20-50-24Z` alone in its import folder; its criterion R1 to R7, and beside it the dex's
  gates G1 to G3 committed at 1074 before any of its bundles was read. **Study 192**, the baseline, started empty on
  1041 and stopped for 193 on the 12th, its final dex of 20:50Z sent; its folder kept. 191 closed (1042's notes), its folder kept until the operator removes it; 190
  stopped (1026's notes); 189 on 998; 188 and 187 stopped, their readings prior data. Earlier studies:
  `docs/agent/past/HANDOFF_STORY.md`, "What was live".
* **The worker count while a study runs** (846, System page, Workers): `compute_worker_target`, read by the
  supervisor every half second; a lower count stops the slots above it at once, each saving its seed and giving its
  rung back uncharged (`docs/ARCHITECTURE.md`, "What the fleet does").
* **Auto extend** (829, acting from 830, `operations/auto_extend.py`): the flag `auto_extend`, off in every folder
  until ticked on the Campaigns page; at the end of every controller pass (`controller.finish_pass`), when every
  budgeted campaign reads **done** (`study.budget_state`) or completed, each gets 50 more laws. A study's batches are
  continuous, never completed. `auto_extend_last` keeps the last one.
* **A class's campaigns at rest** (1038, `operations/class_rest.py`): completed at that pass once decided, idle
  and out of focus; woken by work put into them (`docs/ARCHITECTURE.md`, its class campaigns).
* **The dashboard's capacity** (1035, `GET /api/capacity`, the System page's "Dashboard capacity"): each pool of
  database slots (viewers' 4, the operator's control lane 2) with what holds it, the pooled connections (1036), the
  request threads, the event streams, the shared answers and the snapshots. When a page reads "capacity busy", the panel names the routes holding the slots.
* **The dashboard's landscape** (829, `services/api/landscape_inputs.py`): due at 16 s, built only when the write
  counters of the tables it reads, or a score board, moved since the last build; the tables are held to what a build
  reads by `tests/integration/test_the_landscape_s_inputs_postgres.py`.
* **The budgets in work** (806): a seed's budget is its size's entry in the design's `ladder.budgets` (the shipped
  spec's `engine.policy.work_budgets`), in units of the engines' weighted count of work (`engine.policy.work_unit`,
  fitted once on 288 sandbox seeds, `graph_scale_dynamics/resources/readings/work_unit_fit.json`); a seed ends with
  reason `budget` when the next chunk would not fit or, since 840, inside a chunk that passes it, read on its last
  whole chunk, and `rung_terminal.work` says what it did, refused and where it was cut. A
  law whose first chunk at the next size would not fit is stopped `over_budget`. The fleet table shows each size's
  budget in work alone (839; `engine.policy.seconds_a_unit` is the sandbox's rate, no clock on a host); report 28's seed table carries each seed's
  `work_budget`, `work_units` and `budget_fraction`. A bundle carries every decision's inputs in
  `tables/decisions.ndjson.gz`, the group and the batches a law learned from among them (`learned`);
  `tools/replay_bundle.py <bundle>` replays each.
* **The finds** (795): every study bundle carries `finds.json` (each law scoring above zero with its spec, score, `d`,
  mean degree and which terms scale with N), the study's own data. A register across studies is made again after study
  A from the candidates chosen there.
* **The work** (794): both engines count each move's work and its parts in every chain's move accounting, equal on the
  parity suite, replayed from the seed; since 806 a seed's budget is counted in it.
* **The host**: their own `apply_build.py` applies a build to a folder; the MEM BW tile reads their collector
  (`/run/membw/latest.json`) and shows zeros after the host suspends until they restart it. Studies 156 and 158's
  folders are theirs to keep; no build goes onto either.

### What waits on the operator

* **Study 193**: running since the 12th at about 21:25Z with the final dex of 192 read in; its first bundle read at
  1076; 1074 to 1080 applied to its folder in one restart (1077's notes): from then a size
  of a law waits for its smaller sizes in its campaign. When
  191's folder is removed. **T1**, S187-Z13-G0 to 262,144, pressed once its law reads again.
* **The plan from 1081** (`docs/agent/past/PLAN_1081.md`): its four decisions, first whether 194 drops the edge map;
  whether probes are made resumable.
* **Whether a law that only keeps a lattice it was given may be held**: answered by the data at the operator's word
  (2026-12-13 10:47, "let the data speak for itself"): G4 of `study_193_dex_gates_criterion.json`.
* **189**: whether it runs on.
* **A bundle of 1017 or later**: the twin split's share of refusals at 1,024 to 16,384 (`tools/twin_split_reading.py`;
  3 of 86 refused seeds at N=64 in the sandbox).
* **The score**: it credits a start kept (855 of 866 of 189's finds); whether a find should need growth from empty or
  random is theirs to decide, and a score changes on their word alone.
* The questions asked before 1007, most answered or overtaken: `docs/agent/past/HANDOFF_STORY.md`, "What waited at 1006";
  the ones still open are in `docs/ROADMAP.md`, "Questions for the operator".

Builds go on without them while nothing waits on them.

# The next-build page as it stood at 1097

Moved here unchanged at 1098: where 1098 was to begin, and the plans from 1074 and 1081, made.

### Where to begin: 1098, 194 read whole

**Starting cold**: bring the tree up by `docs/agent/ENVIRONMENT.md`, section 10. Then read, in this order:
`docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("At 1097, first" and "In five minutes"), this page,
1097's notes and 1096's notes whole, `docs/paper/SKELETON.md`,
`docs/LESSONS.md` ("From 1081"), and `CLAUDE.md`.

**What is running**: study 194 on the host, started on 1093 on 2026-12-16 at about 19:08 with dex 193 of 09:14Z in its
`import/`, 16 workers; 1096 or 1097 is unpacked over its folder when the operator does it. The dex is expected done on Thursday
evening, the listed laws on Friday (as told on the 16th at 19:45, before 1094's order).

**Its second bundle, of 14:40Z** (2026-12-17), is read for `eb08` and the fault of 1096's part 3 alone.

**1098** reads 194's next bundle, its dex or its list done: `python3 tools/study_194_reading.py <bundle>` (S1 to S7; a progress reading while any
law is still going) and `tools/behaviour_reading.py read`. The dex first: S6 (a law that differs is looked at before
anything else), up to which N its laws matched, and which laws S7 names as ended below 65,536, the start from empty not at
rest among them (below). Then S1 said, its wrong starts named and looked at, and the classes read again on new seeds
counted. Where S1 holds, the build after arms the rule: a start it calls does not run 16,384 or 65,536, but for a share
let through that keeps it checked; where it fails, what its wrong starts have in common is read first, and nothing is
armed.

**Its first bundle, of 2026-12-17 12:00Z, on 1093, read while it runs** (a progress reading, no
bar judged): 328 of 1,060 laws at 65,536, all from the dex; none of the 350 listed laws has run. **S6**: 413 laws compared, none
differs. **S1**: wrong on 3 of 1,282 starts (0.23%, the bar 1%), 74% of the hours at 65,536 spared; on every law of the dex, those
the rule was made on too, 22 of 1,733 (1.27%) in 11 laws, 13 of them in two: `522fe51d`, certified at 1,024 and 4,096 after 1,920
moves a node where 256, 16,384 and 65,536 needed up to 7,680 (its degree 2.05 there, 2.01 after the longer run), so a run cut
short and no behaviour; `61db4dbc`, its degree still rising with N. **S5**'s four certified chains are under their floor by 0.1%
to 3%; its other 413 were refused and never read. Tried and dropped: the growth of reach from 1,024 to 4,096 does not tell which
dark start reads at 65,536. `tools/stopped_by_empty.py` names 19 laws for 195 so far.

**Study 195** (the operator, 2026-12-17 10:44, 14:47 and 16:35) runs on the rules of 1095 to 1097: its design sets
`engine.any_start_climbs`, `engine.one_length_from: 1024` and `engine.no_longer_past_budget`, with `limits.run_length_floor_from: 256`, and it
begins with the laws 194 stopped because their start from empty was not at rest (`python3 tools/stopped_by_empty.py
<194's bundle> --json <file>`). 194 finishes under the rule it started with. What else 195 asks follows from 194's reading
and is proposed to the operator before it is committed.

**A law can be a record only** since 1097 (`docs/ARCHITECTURE.md`), by itself in every study that reads a dex in: of 194's dex of 14:47Z 139 laws are
not run. 78 more laws of it have no start at rest at 4,096, most stopped at 64 to 1,024 because empty was not: they stay in, and
`any_start_climbs` is what gives them another go. **Not a question for the operator again** (2026-12-17 19:10: "why are we back to this ...
are we working on the blind draw or on the dex here??"): a blind law that shows nothing is stopped by the gates `empty`, `disconnected` and
`too_dense`, a tenth let through, since 170 and 171; in 193 they ended 6,114 of 10,000 laws by N=4,096. 194 alone only notes them, its laws being there to
be read at every size. 195 is about the dex and has no blind draw.

**The landscape before and after a change of the rules** stands since 1096 (`docs/ARCHITECTURE.md`, "Did anything change in the
landscape?"). For a new term or directed graphs what is left: the term itself, off at zero with the same random numbers
drawn in the same order; how the eight starts and the four probes are read on directed graphs (the operator, 13:10: "for later").

**Waits still without a bar or a time** (the operator, 2026-12-16 20:08: "anywhere we have to wait more than our regular 4s
interval, we want a progress bar + an eta"): the folder's start in the terminal with its calibration and the reading of a
dex in `import/`; a study bundle being made (shares, no time); a page that takes longer than four seconds to load.

**After it** (`docs/agent/past/PLAN_1091.md`): the skeleton's figures in the tree, the clean's second part, the claims as
prose, directed graphs' known answers, each on the operator's word.

**Before a release** (1082 was refused twice): a page of the build may name only tools that exist at it; nothing else
runs on the two cores while the gate runs.

### The plan from 1081

`docs/agent/past/PLAN_1081.md`, proposed at 1081: 1081 to 1090, the handover at 1090. It replaces the plan proposed at
1080. `docs/agent/past/PLAN_1074.md`: 1074 to 1080, made.

### The plan from 1074, made

`docs/agent/past/PLAN_1074.md`, proposed and taken up at 1074. `docs/agent/past/PLAN_1068.md`: 1068 to 1073, made.

| build | what | done when |
|---|---|---|
| 1074 | the dex's gates committed for 193 before it is read; the report pointer's race; the power line a status | made |
| 1075 | the Dex page's strip, the phases folded under it, named as steps; the Explorer kept | made |
| 1076 | 193's first bundle read, R1 first; the dex's gates committed again and read; `/api/focus` made small on its focus | made (192's close waits for its last bundle) |
| 1077 | the floor by its order: a size waits for its smaller sizes in its campaign, a run reads its floor at its start, R1 says why | made |
| 1078 | the compute of the classes' edges: a cut of a quarter or none; a reading that moves as a coefficient is stepped, watched | made: no edge map saves 40%, 27 of 38 lines move before the word |
| 1079 | progress and times per law, start and seed, projected over N; 194's design from 193's result | made: the law's page with every seed and start; 194 proposed, not committed |
| 1080 | the handover, with a consolidation | made |

**Acceptance, every build**: what it says is done is shown by a test or by a run here; an output of a law moves only
where its notes name it and why; a change to a science source (the engines included, since the operator lifted the
freeze on 2026-12-06 20:39) is explained in its notes and re-anchored (`tools/science_freeze.py --write`); a build
that touches what the fleet may run is started once in the sandbox before it is delivered, and a change to where a
campaign or a law runs is checked first with the PostgreSQL tests that drive it (1022); the full lane; and (the
operator, 2026-12-07 09:55) no new mechanism beside one that exists: the old one made general.

**Standing, any build**: refuse, never flag (`docs/agent/CERTIFIED_READINGS.md`); no scalar guessed where a run's own
record can say it (the operator, 19:20); every part made extensible and portable where it is meaningful (19:14); one
table of a campaign's parts; a session that can push opens the pull requests (above); a study is never read on another
criterion than the one committed before its run; a study is a number (1007); the gate's time is not cut yet (966's
notes); no queued run waits on an idle fleet (998: a mode leads, it never bars); a region the page redraws is patched
in place (1008); in the blind draw the budget is a maximum and an uncertified chain acceptable, in classifying none is
(1009); a plan says how a dex will be read in only after reading whether its laws carry their readings (1026).

# From the handoff of build 1130, folded at 1131

## The builds 1115 to 1130, as the handoff said them

- **What 195's rows showed when read against the code** (2026-12-21, before the roadmap to 1131): 5,386 of 5,387 decisions replay, the one that differs being that
  law's; 87,318 chains equal an older study's row, none differs; every identity of 99,403 chains holds. 61 starts never ran, 42 of them in 3 laws because empty
  and random both ended at the cap at 64 (1123 took that rule out). 31 longer runs were asked for at the cap of their length, made no move and refused seeds that had been
  certified (1124). "Frozen, not one edge changed" is said of 926 of 3,729 cells that accepted moves: it compares edge counts (1124). 104 of 182
  classes hold a start that was not read (1126). 10,551 chains at zero temperature are proved unable to move, and none did: 52.0 of 422.3 core hours (1128). The length a size needs, told
  from the size below, was wrong at 65,536 for 4 of 12,479 chains (1129).
- **The ten builds to 1131** are approved (their word of 16:27; `docs/ROADMAP.md`, "Planned builds, in order"): a job a start, 195's reading, study 196, the classes'
  pages, proofs and forecasts of run lengths. Half of each build's effort goes to folding what is there (`docs/roadmap/cleaning/the_running_list.md`).
- **1130** (its notes): a run may end as told (`scheduling/told_ends.py`, `limits.runs_end_as_told`), where a design asks and the count holds no wrong call; in shadow until then. 196 cannot ask (Q2).
- **1129** (its notes): a run's length and time are told before it begins from its start's smaller sizes (`research/run_forecast.py`), set beside what it took; the law page prices by it.
- **1128** (its notes): a start that cannot move is proved so from the law alone (`research/frozen_paper.py`, a committed list of every start's moves), every finished run is set beside it
  (`operations/told_ahead.py` since 1129), and a design may have such starts begin at the shortest length (`limits.proved_starts_run_short`; none asks yet).
- **1127** (its notes): a class's nearest classes and what tells them apart (`classes/nearest.py`); its laws' films by their last frame; a class is named by its number alone.
- **1126** (its notes): the Dex page is a list of classes (`classes/pages.py`, `classes.js`), a class has a page (`/class/<n>`), a law with a start that was not read has no class
  but waits beside those it fits; the page of the dex's work is at `/dex/work`. The film (`gsd-film-3`): a colour a degree, carried on while its energy falls, large pieces laid out, the last frame its cover.
- **1125** (its notes): study 196's design, criterion and reader (`study_196_*.json`, `tools/study_196_reading.py`): campaign 0, the blind draw with no limit
  of laws, numbered 0, on 195's rules of length; of 193's gates `starts_alike` records only, set against what it would have stopped among 195's laws.
- **1124** (its notes): every worker keeps one process with the children's modules loaded and forks a child a run (`operations/ready_children.py`); the last
  doubling in three words (`gsd-doubling-2`); a longer run is asked only of a start that has not run that long.
- **1123** (its notes): **a job is one start.** One law, one size, one start, one seed, with its own certificate, budget, length and ending
  (`docs/ARCHITECTURE.md`, "The starts"); a seed is its starts joined where it is read (`observability/seed_of_starts.py`); a press under a start queues that start
  alone; whether two starts agree is a reading. A new schema: a folder of before is refused, so 195's stays on 1122 and 1123 waits for a fresh one.
- **1122** (its notes): films on every free slot before the blind draw, timed and played on the page; the law page follows its law's stamp each second and is read again only when
  it moved; the seeds column adds up its row's starts; the explorer opens on every campaign; black backgrounds.
- **The films** (1115 to 1122): `research/film.py` makes one from a seed run again, refused where its end is not its record's; `operations/films.py` queues them in
  `auxiliary_attempts`, no schema of their own; `docs/ARCHITECTURE.md`, "Films as queued work".
- **The dex's open size leads and never bars** (1116, `operations/bottom_up.py`): seeds at or below it first, then every other campaign, then the smallest size above it.
- **What a chain records from 1107** (`observability/course.py`, `gsd-course-2`; 1107's notes): after each chunk and at the end, to N=65,536, every
  start's graph is read in the worker: how many of the start's own edges it still holds (`kept`), the nodes its lost and its new edges touch, the
  largest piece's leaves and largest degree, the moves accepted so far; at the end the largest piece's degrees and what the late window did to the start's
  edges. From 1109 the chain rows also carry the seed's own probe values (`probes`), its end graph's census (`census`) and the late window's totals, and a
  chain that reproduces a record's row to the bit gives that row what it lacks, with the run it came from (`filled_from`). No engine source, no score and
  no decision changed with any of it.

## The session of 1099 to 1106, what it cost

- **A rule tested on the dex became the study's aim.** 194 was built to audit the dex and finish its list; its criterion also judged a skip rule, and the reading
  led with it. The operator (2026-12-18 10:04): "why are we creating skip rules when we're just trying to audit the existing set of candidates". A study of the dex
  reads the dex first.
- **A share set for one thing was read as a bar for another.** The 1% of 2026-12-13 11:08 is what a confirmed gate lets through; 194's S1 used it as the wrong calls
  a rule may make. A bar is quoted with what it was set for.
- **A dex took in every law its folder ran**, 194's 350 sample laws with it, 104 of them graphs that empty. 1104 gives the dex one rule for who is in it.
- **What the tree already has is looked for first.** The degree formula found again in the review of 1098 is `research/degree_prediction.py`, in the tree since
  before 886.

## The session of 1107 to 1112, what it taught

- **A bundle is made while seeds run.** Its tables are read one after another while the fleet goes on, so a seed can end between the chains and
  the readings: 35 readings of two laws looked unlinked and one summary covered 1 of 3 seeds in the bundle of 2026-12-20 00:12. A progress reading
  sets such cells apart by name (1110); only the final reading judges every cell.
- **A floor is read as the run could ask it.** Four seeds looked as if they had missed the floor; it was recorded 21 to 25 s after they ended. The
  audit holds a seed to the floor known when it ended (1110).
- **Say a number only once it is measured, and take it back at once.** Twice this session a number was said and then measured otherwise (a time read
  as 00:52 that was 20:52:23; 35 readings of one law that were of two); each was taken back in the next message.
- **A picture's continuity is measured, not seen.** The first film of a dex law looked like one line unwinding; from one stage to the next it
  kept 0% to 1% of its edges, every swap being free for a law of degrees alone (`docs/roadmap/pictures/the_film_of_a_run.md`).
- **A count named "claimable" held seeds the claim cannot take.** The compute report's check counted as claimable every queued seed whose law
  waited on a smaller size; from 1112 it follows the claim's own clauses in their order, so "claimable while the fleet stands idle" means what it says.
