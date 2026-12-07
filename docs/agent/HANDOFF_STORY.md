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
batch. What 929 to 970 made: `docs/WHERE_WE_ARE.md`, "What 800 to 970 changed"; in full, each build's notes. 968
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
184. 928: the handover. 929 to 970: `docs/WHERE_WE_ARE.md`, "What 800 to 970 changed".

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
