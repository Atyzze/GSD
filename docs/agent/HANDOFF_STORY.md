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
(`graph_scale_dynamics/resources/readings/study_186_judged.json`, `docs/build_notes/BUILD959_NOTES.md`); its bundle of
08:26Z reads the same, the ladder and ring adding almost nothing (960). **Since 2026-12-05** three builds clean
before 187, the stabilization study (the operator, 12:01 and 12:17). **187 is ready to start (968)**: its third
criterion (`study_187_criterion_3.json`) reads first whether the cleaning moved anything on the runs it shares with
186 (S1 to S3), then 185's predictions and the zone-edge question against the edges 186 found itself; its reader
ran dry on 186's last bundle (`docs/build_notes/BUILD968_NOTES.md`). **187's first start, on 968, stood still**:
its verify campaign (part V, made only by a study whose edges run on other seeds than the record's) was no campaign
of the zone mode, so no worker could take its runs; 969 mends it (`zone_search.OWNED`, `modes.ZONE_PARTS`,
`work_groups.ZONE_PARTS`), rehearsed 187's start in the sandbox, and words P10 for the campaigns there are
(`study_187_criterion_4.json`). **187 runs on 969 since 2026-12-05 22:07Z** on the operator's host, its second
start; how it is read and judged is one page, `docs/agent/STUDY_187_READING.md`. **970** makes the verify begin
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
are bounded by its dynamics (`docs/build_notes/BUILD945_NOTES.md`). 946 made the dex of contract 3 with its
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
state (`docs/build_notes/BUILD991_NOTES.md`). Since 992 an equilibrium chain's samples are counted over the late
part of its whole run, not its last chunk (gsd-certified-2): the audit on a law with an exact answer found the old
count refused 46 runs of 54 that had reached it (`docs/build_notes/BUILD992_NOTES.md`); since 993 the twin starts are
told apart only beyond their own spread (gsd-certified-3, 47 of 54). Since 994 every run in the dex carries its end,
its verdict and its UTC time, and `operations/dex_history.py` reads from them when each law, size, start and class
first became known and how often it was verified since; nothing expires (the operator, 2026-12-07 04:24). Since 995
each chain's probes are read at the checks of its run where a quarter of the run's work pays for them, kept with the
run and in the dex, and a stretch where they hold is named (`observability/along.py`); a refused size is a gap with
its reason under every plot of the law page. Since 996 study 188 is designed blind, from an empty register, on four
new search seeds (`study_188_design.json`), its criterion committed before any start (`study_188_criterion.json`, P1
to P6) and its reader run dry on 187's last bundle (`tools/study_188_reading.py`). The plan that made every rule final
before 188: `docs/agent/PLAN_991.md` (991 to 996, made). **Since 997 a dex whose runs carry no verdict is read in as
unverified prior** (`operations/prior.py`, the register's fourth mode): every law run here again, none of its
readings, zones or scores taken, nothing of it written out; T8 on dex 187: 162 of 162 sampled runs to the bit on their
own branch (`docs/build_notes/BUILD997_NOTES.md`). **Since 998 the fleet never idles with work queued and a law is
named by its class and hash**: 188's fleet stopped at 10:15:27Z on 2026-12-07 (a refused size above 4,096 never
reached the engine, six laws were left live with no work, one the last neighbour of the law in focus, and the zone
search barred the 337 queued blind runs); a refused rung now reaches the engine at every size, a buy that made no
work twice parks its law, and a mode leads without barring, the blind ladder on every worker the zone leaves free
(`docs/build_notes/BUILD998_NOTES.md`). A law's name is `C<n> ffff~ffffffff~ffff` on every page, its study code its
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
the plots below it, beside the fleet's last hour (`GET /api/fleet-order`; `docs/build_notes/BUILD1006_NOTES.md`).
**The plan from here: `docs/agent/PLAN_1002.md`** (the operator, 2026-12-07 16:57: the foundations first, classes in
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
come to rest. How the work came here, 871 to 989: `docs/agent/HANDOFF_STORY.md`.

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
  (999). Earlier studies and their folders: `docs/agent/HANDOFF_STORY.md`, "What was live".
