# GSD roadmap

What is open, in order; how builds are paced; and the constraints every build keeps. What the data settled is
`docs/RESEARCH_METHOD.md`; the operator's standing decisions are `docs/HISTORY.md`, "The operator's standing decisions".

## The thread

**Three studies make the paper** (the operator, 2026-11-15 14:07: "a perfect 3 studies to describe in the paper which
will most effectively describe the purpose/usecases of our instrument"). **Study A** searches a big set of terms and
scaled couplings, blind, on eight starts, without the curvature term, its gates learning from its own laws alone, and
its interesting laws chosen from its data alone; it is run, then replicated. **Then the gates are closed**: the
confirmed gates carried from study to study, against a study run fresh, to see whether carrying them is worth the
compute it saves. **The curvature term is added** as a study of its own, to see what one term added to the mix does
(the operator, 13:52: keep it out of A, "keeping 1 term out and comparing what adding it to the mix does"; 2026-11-16
14:04 calls it study B): first a small study runs both the exact curvature and the formula the term uses today, which
reads +1/3 on every edge of the triangular torus where the exact one reads 0 (752), to show where they agree and where
they part; then one of them joins the draw pool and the null map with it is compared with A's, the first case of
what adding a term does. Any other new term comes after the paper (14:04: "which will be for after the paper with
studies A, B and C all finished first"): this is the consolidation, scoping down.

**Study A's size and when it starts** (the operator, 2026-11-16 10:50, 11:01 and 14:04). 100,000 laws in ten batches of
10,000 (2026-11-21 04:29, five of 20,000 before) on eight starts and three seeds: 2.4 million graphs at each size of the base block, close to 10 million over the
four, "a good point to stop with the easy story being no single machine can hold more than this". Up to a month on
the host is the limit, less is better. Before it: a handful more pilots until the gates behave; the same trial run
twice to the same numbers, then once on a fresh seed; and A starts once the gates, the code and the calibration offer
no more to gain. **The paper says in advance whether more compute on the same pool would add anything** (14:04: "or
perhaps the paper will conclude that not even a super computer running for a day/week would be able to add anything
meaningful to this data set, that is the standard i'd like to anticipate in advance"): how complete A's null map is,
as the chance that a further draw finds a kind of law A did not, with its criterion committed before A runs, so that
a larger machine is said to be better spent on new terms than on more draws from the same pool, or not, and why.
Each design names its own search seeds, so a study draws a new pool unless its design repeats one, and a design run again on the same build draws the same laws and grows the
same graphs. The random
perturbations of A's most interesting laws (once study B) come after. The published models are reproduced beside
them. **No data from a study before 169** (the operator, 2026-11-15 14:07: "I want all other legacy data OUT";
2026-11-18 16:43: "ALL old data we want GONE"; the readings left in archives sent beside the builds that took them
out). **Pilots run on the host beside the builds** (2026-11-13 19:44 to 20:14): they steer, correct and verify the builds, and no law of one reaches the paper.
Each build's notes say in their first line whether it may be started for a pilot.

## Questions for the operator

Written here in plain words the turn a question is asked; it leaves when answered, the answer going to
`docs/HISTORY.md`, "The operator's standing decisions". Answered 2026-11-22 15:38: the next study's gates
(`nothing_read` from 16,384, `starts_apart_by_history` recording) and 16 workers, SMT decided against.

Open, from 961 (2026-12-05 12:17, the operator's six decisions answered):

* **When the cleaning is done**: everything 187 runs on is made (961, 963, 965); the operator asked for the
  housekeeping of 966 first (2026-12-05 17:32); 187 starts on their word after it.
  187's criterion takes a third version before it starts: 961 moves 19 laws of 186's read-in, nine of them zones'
  centres (961's notes).

Open, from 954 (2026-12-04 10:07, the operator's points on 186's pages):

* **A seed's window above the sizes a law ran: its class's other laws too?** Their words: "just give a time window
  with a min-max as best as possible based on ALL lower rung behavior of this class". 954 reads it as every size the
  law itself ran (the least and the most growth between any two, held between N and N cubed). Recommended: keep it;
  the class's laws widen the window only above the law's own sizes, and few of them run past 16,384 today. For 955 if
  they say so.

Open, from 929 (2026-12-02 09:24, the plan for 929 to 936 with every cause of the issues raised that morning; the
budget inside a first chunk answered at 10:08, option C, `docs/HISTORY.md`):

* **What do the pages call a class?** Recommended: the found class (the outcomes a zone's starts reach, whichever
  start), named from its signature; scheme 916's words each class's description, still what parks; the central laws'
  universality classes keep their name. For 932.
* **How much is a dex taken as recorded verified before zoning?** Recommended: one reading a zone on the record's own
  seeds to 4,096, every law on the plan's word; about a third of the 1 h 44 min every law took on 183, scaled, not
  measured. For 931.

Open, from 927 (2026-12-02, on study 183's last bundle):

* **When is study 184 started?** It is the operator's to start, on 927, in a folder of its own, 183's last dex in
  its import folder (`resources/readings/study_184_design.json`, its criterion beside it). Nothing on 916 unsticks
  183's zoning; taking S183-Z8-G0 off the push list, or first, frees its three workers.
* **A zone searched on other seeds?** 184 reads 183's laws on 183's seeds, which tests the build and the loop and
  says nothing new of the zones. Whether an edge belongs to the law or to the seeds it was found on needs a
  campaign that runs seeds other than its first ones, which none can today. Recommended: a study after 184.
* **A dex of 916 read in as recorded?** It records no reading of its laws' starts, so 184 runs every law again
  (1 h 44 min on 183). A tool could compute those readings from 183's bundle, whose chains hold them. Recommended:
  no; the dex 184 writes carries them.

Open, for after study 174 (the operator, 2026-11-22 15:50):

* **A tenth or a hundredth let through?** Every acting gate lets a tenth through in 174 (15:55); its 10,000 laws say
  what each tenth cost and found, and so what a hundredth would save and lose, gate by gate and size by size.

Open, from 864 (2026-11-25 11:06):

* **Study 176's standing controls: keep them?** Recommended, keep them and take their card off Home: the five laws of
  known answer (`controls_criterion_2.json`) cost 3.1 core-hours of 174's 750 (0.4%) and are the only laws in a
  folder whose right answer is known, so they catch a build or a host that reads wrong; the map cannot, since a map
  read by a wrong instrument agrees with itself. The map is the control of the search (a blind law inside a known
  region predicts its kind), the controls the control of the instrument. Cost of dropping them: nothing that checks
  the instrument inside a study's own folder and bundle.

Open, from 902:

* **Where the archive of the older data goes public**: the review asks for one, so a referee can see nothing was
  dropped selectively, and the operator wants it out of the tree; what goes in is theirs to name (every reading set
  aside at 714, `GSD_readings_archive_714.tar.zst`; the studies' bundles the builds read). (a) A GitHub release on
  `Atyzze/GSD` with the archives attached: free, made in minutes, deletable, as lasting as the repository. (b) A
  Zenodo record from the operator's own account: a DOI a paper can cite, each new version its own DOI, deletable by
  its owner only within 30 days of publishing. Recommended: (a) now, (b) when the paper goes out.

Closed in 902, answered or overtaken (the table in `docs/build_notes/BUILD902_NOTES.md`): past 65,536 (a law goes
past it when pushed, since 889, and stops at 1,048,576 unless pushed past it, the operator, 2026-11-27 15:47); E8 (the
operator, 2026-11-25 00:40 and 07:35, `docs/HISTORY.md`); study 176's first ten and which law first (176 seeded from
the map at 865, since 885 one order, the zone of the law in focus first); Home's refresh (since 894 the pages read
again when the work changes); 897's two questions (made in 899, `docs/HISTORY.md`).

Open, from 909 (2026-11-28 20:30):

* **The degree a start ends at, in the fingerprint?** The four probes read nothing where a start ends as a graph
  with no dimension, so they do not see that one family's cubic start ends at mean degree 6.00 on 16 laws and 6.86
  on 14 (one candidate zone of 52 under the four probes; 24 groups under the degree at 5%). Recommended: leave it
  out for the fast map, as built, and decide on study 180's reading (its P6 reports it); adding it later splits
  zones and merges none.
* **Each probe's own peak memory under its time?** (from 908) The four probes of a seed run in one process and are
  timed inside the estimator (`measurements/estimators.py`, the table's key); 908 shows the seed's probing peak under
  `sum`. Recommended when the estimator is next opened for a reason of its own; the operator's word either way.

Answered 2026-11-29 08:14 ("Agreed with all questions/suggestions"), the five of 911: which zones are worth the fleet,
a thinned lattice and the score, probing an unmoved lattice, the frozen zone on paper, the blind draw behind the zones
(`docs/HISTORY.md`); made in 913. Overtaken by 913: how much of a law's light may be a lattice it never moved (909):
a law that only keeps a lattice is parked.

Answered, from 918 (put 2026-12-01 15:29 with the reading of study 183's first bundle; answered 16:27: "agree
with all recommendations/projections, keep going"):

* **What names a zone's class?** The outcomes a zone's starts reach, whichever start reaches them: 43 classes on
  dex 183's 102 zones (per start it would be 71). Two zones that treat different lattices alike are one class;
  their records still say which. 919's pages group by it.
* **918 on study 183's folder, or 183 run out on 916?** 183 ran out on 916, for its own criterion, and stalled
  there on 2026-12-02 (927's notes).
* **A study 184?** Not yet (16:27: "theres no rush for study 184, lets wait until it has at least finished its
  zone search loop as well and pushed a few to 1M and then conclude it, ill send the final dex study over that
  we'll take before finalising our new design for 184 based on what we'll learn from 183"). A design, criterion
  and reader drafted in 918 on the recommendation were taken out before its release.

Open, from 913 and 914 (2026-11-29; the plan of four builds the operator said go to at 12:52 answered most):

* **An untouched start's runs** (913's D): no run past 1,024 for a lattice start untouched there, safe on 466 of 466
  starts; at zero temperature the paper says the same with no run. Taken: every start still run and probed; 916
  keeps the paper's word in shadow beside each run, and runs are left out only on the operator's word after it.
* **Is a tesseract thinned by an eighth kept, or changed?** 913 takes the table's word (changed; 28 laws, one zone).
  915 carries both rules as named readers (`quarter`, in force, and `half`: 13 laws in that zone, 20 more keepers);
  neither bundle read that zone at 16,384, 182's next one does (`tools/schemes_compared.py`); the choice is theirs
  on that reading, one word in the plan.
* **The margins of 915's judge** are set, not fitted (three standard errors; a tenth of the degree, a tenth of the
  graph, a probe's tolerance). They pass on 181's and 182's bundles; 182's next bundle is their first fair test.
  Recommended: leave them until it is read.
* **Is the 10 GB one reserve or two?** Answered 2026-12-01 17:40: two. One is the floor the system runs on, the
  other is kept for the small scouts beside the N-push; the second may be given to the push at the cost of the
  scouts, the first only by an override with a warning. So the N-push may use about 72 of the host's 92 GiB where
  it stops at 55 today. For 922.
* **A size between rungs has no row in the calibration table**, so the frozen score cannot count it. Recommended:
  run and probe it, show it marked between rungs, use it for the reach and the finite-size table, keep it out of
  the score; sizes of 5, 6 or 7 times a power of two, so every lattice start can still be built. For 922.
* **Which sixteen plots on which tab of the law page?** Answered 2026-12-01 17:40: ours to choose for now, theirs
  to change after; the first sixteen stay as they are. 920 proposes: tab 1 the eight chains as today, tab 2 what
  the page draws below them today, tab 3 every seed's own points, tab 4 trends not drawn yet
  (`docs/agent/NEXT_BUILD.md`).
* **A probe group on a GPU?** (2026-12-01 19:46: "could we not eventually port the engine code to be gpu
  compatible and run in the vram instead? If not, what exactly is the blocker?") Answered: a chain is one random
  stream consumed in order on adjacency lists that grow and shrink (`engine_rs/src/graph.rs`, `GraphState`;
  `lib.rs`, one `Mt`), so it is serial by definition and "to the bit" is the project's contract; a card's memory
  is under the host's 92 GiB, which is what limits a push. What could go there: the probes, which read a fixed
  graph from many sources (19% of the fleet's time), appended as a new probe group with its own calibration,
  never in place of the frozen ones; and a sampler that toggles many edges at once, valid at a finite
  temperature only, as a new engine admitted by the Boltzmann known answers. Their reply (19:54): "perhaps
  worthy of generalizing to both so we can compare their outcomes and timings? Definitely not something for the
  near time frame". So: a second sampler beside the serial chain, on the processor first, compared by what it
  makes and by its time, after the reference engines; a card after that.
* **"Pause all other work" for a law pushed by hand**: read in 916 as the other pushes, the zone search still
  running beside the N-push on the workers it leaves free (their word of 2026-11-28 09:43). If the whole fleet is
  to stop for a manual push, it becomes a switch.
* **The planted control in the fleet?** (2026-12-01 13:32.) Made at 923 as a harness beside the Python engine,
  which touches nothing frozen: neither the move set nor the probes fail, and the moves cost what counting gives.
  The energy "one unit for each missing target edge and one for each unwanted edge" is still not a term the
  language has. A term is needed only if the control is to run in the fleet, on both engines. Not recommended:
  924 shows what stops the lattice law is its own landscape, which a planted term would not change.
* **The blind draw on workers a zone leaves free** (914): not made. With zones side by side there is zone work in
  every stage; a blind law run beside them needs its probes and decisions scheduled in the zone's mode too.
  Recommended: read the idle share on the next study's bundle first.

Answered by the plan (2026-11-29 12:52, "go"; `docs/HISTORY.md`): the lines one zone a class; 181's push list theirs,
182 run on to the morning of 2026-11-30; a zone's central law to 65,536 by itself, deeper on a press (914); the score
kept and a second beside it (915); the paper test in shadow (916); a forecaster and the curvature's landmarks as
words (915); the benchmark on the tree's engines with a spec and a conformance test (917); the next study on the
last build that passes.

Open, from 910 (2026-11-28 21:50):

* **Where is a zone's fingerprint read: 4,096 or 16,384?** A trend is named on three readings, and to 4,096 the
  three sizes are 256, 1,024 and 4,096: on 179's bundle 433 of the 1,286 readings at 4,096 have all three, 690
  begin at 1,024 and 163 at 4,096 (most probes refuse a graph of 256 nodes). To 16,384 the three are 1,024, 4,096
  and 16,384: up to 1,123 of those readings. Reading the whole dex there is of the order of 45 core-hours if its
  laws cost what P1's do, about an hour and a half of the host. Recommended: keep the check at 4,096 for the fast
  map, let the search read 16,384 where it confirms (it does, 910), and decide on study 181's bundle.

Open, from 899 (2026-11-27 19:39):

* **G133 off the push list until zone 1 is benchmarked?** Zone 1 of study 178 (S178-C15-G2302) stopped two steps short
  when the N-push took the fleet at 11:20Z: its 3 edges read at 16,384 and its benchmark, under an hour of the fleet.
  The zone search runs only while the push list is empty; G73 ends at 1,048,576 around 11-28 morning, then G133 climbs
  from 64 to 1,048,576, a day or more. Recommended: take G133 off ("stop pushing" on the Top page) and push it again
  once zone 1 is benchmarked, which the zone map's next builds wait on. Other choice: leave it, zone 1 after G133.

Open, from 886:

* **A topology probe** (886): the probes tell a circle from a torus (d 1 from d 2) but not a torus from a plane patch
  or a sphere; a new appended probe group would count the cycles a graph keeps that its triangles and squares do not
  fill, its known answers first. Recommended after the first zones, if a zone reads d near 2.

Open, from 856 (`docs/build_notes/BUILD856_NOTES.md`), none blocking study 176:

* **How far a map variant moves a coupling**: a tenth in 176; 175's smallest real radius was 0.001. Recommended: a
  tenth until the first regions are known and say whether a tenth changes a kind.
* **How many halvings a line gets**: four, a boundary within a sixteenth of its line; a fifth costs one point a line.
* **Which CPUs the system keeps**: none until named (`main.py workload --system-cpus`).

Open, from 860 (`docs/build_notes/BUILD860_NOTES.md`), the first two before study 176 starts:

* **The counts the pages and the paper's draft give** ("83 laws score, 54 of them 1", from 14:22Z): recommended, read
  again by the folder's score (the reader's build above) and restated, the old figure kept in the history beside why.

Open, none waiting:

* **The noise floors** (offered with 805): the installed table's own floors are its cells' median errors, and its
  d_V floor is 4e-16, every seed of an exact lattice reading the same d_V, so no law's d_V step could fall inside
  twice it; the frozen floors of analysis 4.0.0 stay until then. Recommended: each law's own measured errors, as d_s's
  step tolerance is since 629, with a criterion committed first and judged on laws it was not set on.
* **The score's list** (made at 783, `docs/ARCHITECTURE.md`): what "settles" means for each probe (a relative step
  within a margin set on the table's exact lattices, judged on seeds it never saw), a line scoring as any other value,
  a kept lattice 0.3 and a lattice start that changed 0.6, the twins 1 (gsd-law-score-5); put to them with its list on
  the pilots' laws. Asked with it since 776 (the operator, 2026-11-14 10:33: "can it ever be any meaningful
  geometry if any of the probes doesnt return a value? does d_s alone by itself ever mean anything ... that einstein
  rule too right?"): whether a chain is a geometry at a size only where all four probes read and the Einstein relation
  d_s = 2 d_V / d_w holds, from 16,384, where the box and walk probes can read a small three- or four-dimensional
  lattice; the landscape's 5th band reads that relation since 783.
* **Exponential growth flagged in its own right** (offered after their question of 2026-11-11 10:48: "Are we 100%
  sure this wont prevent us from spotting exotic/interesting geometry though?"): a graph whose balls grow exponentially
  has no dimension and reads no probe, and a negatively curved geometry is among them; whether such a graph is flagged
  by a steady growth rate over N (kept since 761 in `volume_growth`) with local structure a random graph lacks (the
  growth class, below). Not asked for; theirs to say.

## Planned builds, in order

**Made, 965: the per-seed view reads the chain from empty** (a schema change of one view, so a new folder): the
bundle's per-seed table carries the empty start's dimensions (0 of 186's 52,224 such rows did); the per-start rung
table's missing rows are explained (summaries written before 956 in a folder brought forward; no fault today).
**Next** (`docs/agent/NEXT_BUILD.md`): 966 the housekeeping (old tables, the depth worker's state, the tools, the
docs, the gate), before or after 187 as the operator says; 967 187's third criterion and its start.

**Made, 964: what nothing calls**: 40 names that no code, test, tool or page references taken out (183 lines of 31
files), the science identity the same to the bit; 37 more in frozen sources and 38 that only tests read looked at and
left, and the tools read one by one (few are free to go; 964's notes). **Next** (`docs/agent/NEXT_BUILD.md`): 965 the
schema's two views that drop rows and the depth worker's state, 966 the tools archived, the docs and the gate, 967
187 the stabilization study.

**Made, 963: one price of a seed's memory, one push list** (the operator's decision of 2026-12-05 12:17): the push
table's column, the line under it, the refusal of a push and the ladder that buys a size read one rule
(`push.seed_memory`: the counted seeds' window, its highest asked, a tenth more where the size has not run); on 186's
last bundle it prices 7 of 37 pushed laws' next size otherwise and no push would have gone otherwise. The Dex page
draws the push list (`push.listing`) where it drew the depth worker's two panels; Home's filter and the law page say
zone where they said region. **Next** (`docs/agent/NEXT_BUILD.md`): 964 the removals (the tools archived, what
nothing calls, the depth worker's state, "batches"), 965 the schema, the docs and the gate, 966 187 the stabilization
study.

**Made, 962: the cleaning's first half** (the operator's decisions of 2026-12-05 12:17): the ladder and ring campaign,
the recompute press and the landscape's count of the proposer's exposures dropped (501 lines out, 127 in); the push and
the standing controls named where they run (the Dex page's "pushing and leftovers" gone, the controls on Home); the
law page on the one reading; the standing controls to N=1,048,576. **Next** (`docs/agent/NEXT_BUILD.md`): 963 the
code's second half (one push list, one definition and one price of a seed's time and memory, class and zone, the
tools archived), 964 the schema, the docs and the gate, 965 187 the stabilization study.

**Made, 961: one reading of a law at a size, and two faults that cost a law** (the operator, 2026-12-05 12:17, "yes,
continue"): each seed a campaign reads, from its longest run among the campaigns of the same study and starts, its
own on a tie (`dex_groups.ONE_READING`), for the classes, the dex and its probes, the zones, the study map, the scouts
and the push; a kept reading read again when its runs change; a longer run not bought where the study holds one;
measured on 186's last bundle (11:57Z), it moves 19 of the read-in's 334 laws, the 11 central laws of 959's first
kind to the record's numbers. A start with no band in the dimension rule no longer stops its law; an error the code makes
stops its law in a minute. **Next, 962 to 966** (`docs/agent/NEXT_BUILD.md`): one list of what runs, one definition of
a seed's time and memory, one push list and the six decisions' drops; the schema, the docs and the gate; 187 the
stabilization study; 187 judged; the run without a dex designed.

**Made, 960: the operator's points of 2026-12-05, and 186 closed** (09:33, "we want consistency everywhere"): every
column of a push row reads the same seeds, the push's own and those it keeps from another campaign under the same
execution (`push.counted`), and a seed's time and memory are both written lowest to highest on every row, never
"about" (`push.memory_windows`); a law's graph counted for triangles, cliques and squares to N=1,048,576 as the
calibration counts it, the census module untouched; 186's bundle of 08:26Z read as 959 judged it; the ladder and
the ring read (they add almost nothing); the plan turned: 961 the conditions from the longest chain, 962 and 963
the cleaning, 964 the contender with 187, then the run without a dex.

**Made, 959: 186 judged whole** (the first of 958's plan, on 186's last bundle and dex before the presses): the
overhaul moved no science; P1 and P4 hold, P2, P3 and P5 fail, each failure a reading of other chains or of fewer
seeds, named law by law (`study_186_judged.json`); a longer chain rebuilt as its folder ran it, the rehearsal's
`--longer`, the comparison's readings, and the scouts read no campaign of known answers. Found for 960 (961 since 960 turned the plan): two
readings of one size stand in 186's folder for 11 laws, its dex keeping the shorter; for 963: the per-seed table has
no dimension of the chain from empty, and the per-start rung table lacks 2,072 of campaign 11's 4,393 rungs.

**Made, 957: what the wait for 186 allowed** (2026-12-04 18:27): 186's bundle of 17:24Z read against 185's (P4 and
P5 hold so far); the one recompute a press of the Dex page, onto the push list; 187 read against the dex 186 writes
(its second criterion); the second size runs the record's longer chain; no grouping event while a law waits on its
probes.

**Made, 958: the handover** (2026-12-04 21:46, "plan the coming 8 builds from here"), with the operator's points of
21:41: the proposer's count off Home, why no 3D law is in the Einstein band (it needs a reading at 65,536), 186's
last files before either press, and 186 read with the dex 185 it read in (every start apart has a cause). **Next,
959 to 966** (`docs/agent/NEXT_BUILD.md`, "The plan for 966 to 969", 959 to 965 made since, the order turned at 960 to 965): 186 judged whole; the new starts and the
recompute read; 187 started and judged; the cleaning round, code then pages; the replications; the short paper's
draft and the next handover.

**Made, 956: the operator's points of 2026-12-04 15:30, and the new starts on 186** (asked 15:15): the Top page the
register alone; no law named by a hex string; each start's numbers kept with its rung (the view `rung_readings`
read at last), carried in the dex and drawn on the law page to the dex's deepest size; the ladder and the ring beside
186's read-in on a press of the Dex page.

**Made, 955: study 186 read so far** (its bundle of 2026-12-04 10:35Z and dex of 10:00Z): no science moved; P3's 8
laws read on shorter chains than the record holds, so a read-in now runs the record's longer chains first, and
`tools/study_compare.py` reads the dex a study writes.

**Made, 954: the operator's points on 186's pages** (2026-12-04 10:07): a seed's time one window, its run and its
probes together, on the law and Top pages, the time left counted down from it; Now researching longest first; the
evolving blue and the probing green on every page; the Dex page's sync its table, a read in that took no time left
out; each campaign's part said, an empty one why; a fresh study's landscape in seconds.

**Made, 945 to 953: the overhaul** (the operator, 2026-12-03 18:30; `docs/agent/OVERHAUL.md`, every build's acceptance
there). 945, made: readings B and C, the design, the audits, 185's record, GSD B945. 946, made: the dex of contract 3
with its calibration table inside, the bundle's copies kept once; 947, made: schema 3, seeds, chain runs and readings
as rows beside the old tables; 948, made: the seed policy (tied or islands) and the registry of starts; 949, made: the
class reader on B's answer (the eight settled words, the anchored outcomes beside); 950, made: the study's state as
rows, the zones, their edges and the classes as views; 951, made: the pages and readers on the rows (batches after
953); 952, made: study 186 ready as the proof run, 935's 186 renumbered 187; 953, made: the handover, a consolidation.
After it: the replications on the lean pipeline, a short paper and letters to their authors; replica exchange or a
graph grown node by node, since no run of P1 from empty reaches its lattice (945, reading C).

**Made, 885 to 891**, the zone map's road (`docs/agent/ZONE_MAP.md`; the operator's words in each build's notes and
in `docs/HISTORY.md`): 885 one order for runs and probes, zones named Z1, a lucky hit; 887 study 178, a dex read in as
its own campaign and verified first, the first zone chosen to confirm fast; 888 the dex read again to 4,096 law by
law from the start, "Working now" by law, a new dex on a find; 889 a law pushed to the N limit from its page and the
Top page; 890 the first zone searched by stepping and halving each parameter, a law alike by its locked-in curves, its
central law pushed, benchmarked against the ring method; 891 the zones one after another, the dex a list of zones
with their central laws, a zone read in not searched again, the lucky hits kept to revisit; 892 the push list holding
the host in the operator's order; 893 the fleet in one of three modes (the N-push, the zone search, the blind ladder),
the N-push its own ladder again from 64 on every worker with its break-points forecast, the law page reading every
campaign of its law; 894 a pushed law keeping its code on every page, each size drawn from the campaign with the most
seeds, the pages told of every change of the work (our own stack, the operator, 13:00); 895 the handover, the plans
before 886 moved to `docs/agent/ROADMAP_BEFORE_886.md`; 896 the N-push's probes given its slots, the sizes being read
said on the law page; 897 every seed the N-push buys read (a start cancelled 8 of G73's 16 at 262,144), its forecast
priced as the admission holds a seed with the rung under way said, the push stopped at N=1,048,576 unless a law is
pushed past it (the operator, 2026-11-27 15:47), the bundle carrying the N-push (`focus.json`'s `push_now`); 898 the
fleet ladder's graphs those grown, of those bought (1,048,576 read 64 with none finished), and a seed's rough time over
the seeds its law ran at the size below (it read 34 h 44 min for about 6.5 h); 899 a pushed seed asked and held at
1.1 times its own peak, and a bundle that leaves the N-push running (the operator's answers of 18:26); 900 the push at
3 seeds a rung (the operator, 19:52), a rung holding more keeping 3, and its rungs done saying how they ran; 901 a
resumed seed in a fresh seed's memory (at 16,384: 181 MiB where it held 304, a fresh one 170, the chains the same);
902 a consolidation, what 893 to 901 learned in `docs/LESSONS.md` and six questions closed; 903 the N-push sharing
the fleet with the zone search or the blind ladder beside it (the operator, 2026-11-28 09:43), every law read on paper
(`research/degree_screen.py`), zones ranked on paper with forced families written down and never run, one law enough
for a zone, P1's zone first (09:56); 904 a gap the seeds cannot tell apart no gap and the centre read as its steps
are (12:08, on P1's ten edges all on reach's slope, P1 not alike to itself), the search judged again from its runs,
the Map page walking through the search, the fleet ladder's older columns; 905 zones found the way universality
classes are (13:16, 13:42): at rest how the chain moves checked once, not stepped, a gap judged at the
largest size read, the seeds' spread beside an edge, zone 1's edges judged again; 906 a seed and its probes one unit
of work, the ladder's stops in four kinds (14:00); 907 study 179 designed to start the zone map again from nothing
(14:52 to 15:35), the zones a dex brings searched again with their recorded edges read first, 904's and 905's
re-judging removed, and the handover; 908 each dex law's claim (the smallest size its score was recorded at) carried
and read again there with its score judged (16:54: 179's 141 confirmed laws all scored 0 at 4,096, the score's first
pair being 4,096 and 16,384), the Dex page opening on its sync and the zones drawn as breathing shapes (17:00), the
machine beside every timing, never science, and the fleet ladder trimmed; 909 the turn to zones first (19:48 to
20:07): 908's reading of the scores again removed, every law of the dex given a fingerprint at 4,096 (each start's end
and what its four probes read) and the dex gathered by it into candidate zones and classes before anything is
searched (107 and 74 on 179's bundle), the Dex page a short sync with the work in two kinds, study 180; 910 the
fingerprint a trend (21:37): each probe's trend over the three highest sizes on all eight starts, the random one
compared, named only on three readings (113 candidate zones and 92 classes on 179's bundle of 20:22Z, a third of
the readings at 4,096 with three sizes behind them); the search its campaign's own buyer, a point bought whole, an
edge read again at 16,384 where it was stepped (179's confirmation stood three hours behind the fleet's other
work), the candidate zones choosing the order, the fingerprint's verdict kept beside the curves', study 181; 911 the
dex seen as it is read (23:03, on study 180's bundle): its laws run again best recorded score first and their scores
on Home from the reading in, three seeds for the law in focus, each step's and edge's times kept, the Dex page's
second drawing of a light by size, and the dex studied (`tools/dex_patterns.py`: all its light above d 1 is a
lattice a law left standing, nothing grows two dimensions from empty), study 182; 912 the handover of the session
that made 908 to 912: the pages read first rewritten for a cold start, a reader of study 181's criterion
(`tools/study_181_reading.py`), 913's plan, the session's lessons; 913 the keepers parked (2026-11-29 08:19, on study
181's bundle and the handover written on it): the condition of every start (`observability/conditions.py`), a law's
class from them, a class that keeps a lattice given no zone, no search and no push, a step judged by all eight
starts with the curves beside, no line on how the chain moves, the frozen zone read on paper and found exact at zero
temperature, study 182 on a criterion its reader was written for first; 914 the loop full and seen (2026-11-29
12:52, on study 182's first zone, which used 54% of the core-hours its minutes offered): the focus stepping every
five seconds while a zone is searched, a search buying its centre, its terms off and on free workers its lines three
verdicts on at once, zones side by side once a search's edges are bought, a central law pushed to 65,536 and deeper
on a press with its price, the page saying what the fleet waits on and which zone is in focus, a Dex row opening on
the centre searched, a dex saying what it adds, the law page a law's class, zone and ranges; 915 the schemes
(2026-11-29 12:17: "so that all different modes can easily be compared against each other"): the reader, steadier,
shaper, classer, judge, zoner, scorer and forecaster named parts in one registry, the plan naming the set in force,
any bundle replayed under any of them with no run, a judge with a margin that holds 11 of its 12 edges on 181's
steps and finds none of 182's four false ones, a law read again classed as recorded where its numbers allow, the
curvature's word, a second score beside the frozen one, and the first table of the size from which a start is told;
916 the zoning automated end to end (2026-11-29 12:52, 14:30, 14:37): every law parked, mapped, alone, on paper,
left or not read and the zoning saying when it is done; the paper's word for every lattice start read with no run
and kept beside the check's runs, acting on nothing; what the smaller size foretold written before an edge's runs at
16,384 and compared after; an edge that moved with N followed one step along its line; a central law one size
deeper only where 65,536 was not as told; a law pushed by hand first on the push list, the Top page's ten deepest
laws, a hex name recoded to its G code, the N-push in red; and, from study 182's last bundle and the operator's word of
2026-12-01 12:28, a class only the words that hold at 4,096 and 16,384, one zone a settled class a term set, a zone's
laws named for it, no wait without a named cause and an end, the zoning done when the choice has nothing to
choose, pushes side by side, scouts and lucky hits, the central laws grouped into universality classes, the fleet
ladder's most used work, and study 183 designed on it. 917 is the handover of that session: no code, the pages a new
context reads first brought to what is true and to the next four builds. 918 the register (2026-12-01 14:41: "I
basically want there to only be zones"): the dex written as zones and nothing beside them, each with its laws and
every reading by its size, run here or imported and from where; written when it changes and kept 24, 7 and 1; a
dex of this host and science read in with no law run again, one reading a zone for another host's, an older dex
as before, a zone verified to the bit or within the probes' tolerances and a button to verify again; a law read
only when the probes of every seed have ended (study 183's first bundle: 49 laws read otherwise on chains the same
to the bit, 10 from one seed); classes found by what the calibration cannot tell apart, judged first on the
table; the fleet ladder's two empty cells at 16,384; the Dex page's one bar. 919 the pages read the register: the
check, the second size and the zoning one timeline with time so far, left and an end, the check priced from the
record's own seconds; a term's chip where a page names it by number; the fleet ladder's work one column of five
numbers; the Top page's zones by their deepest reading, in the record and here, with the hashes they were read
under. 920 a push followed on the law's own page: a bar for every seed of every size in its state (whole,
running, taking up its saved state, stored, waiting, failed), as long as its time, read again every four seconds. 921
the law page's sections in four tabs, the chains first and untouched. 922 sixteen trends over N on its second
tab with their table, each from the numbers the chains' plots draw; a plot says why it lacks a size; the kept
share read over every size the page draws.

**Next, in order** (reordered at 909 on the operator's word of 2026-11-28 19:48: "shift all coming builds towards
fixing zones first! scoring and 1M pushes can go after"; fast first, accuracy after, "once we know how much time was
needed to get it done first, even if somewhat crudely"; each its own build, each free to start a new study, 20:07):

0. **Study 184's bundle**, the first after its zoning says it is done, read by whichever build is open (its first,
   of 08:21Z, is read in 929's notes as progress: P1 fails on its premise, the dex taken as recorded): read by `tools/study_184_reading.py`, then
   `tools/dex.py register` on its dex, the first a later study can read in as recorded. 183's last bundle
   (2026-12-02 04:05Z) is read in 927's notes: it fails its criterion, 4 of 8 holding, on a stall 927 mends. Not
   read from it and still open: how many classes rest on a reading of one or two seeds (918), and whether one
   seed at 16,384 classes a law as three would. What 918's draft held for the study that reads a register in: the
   dex read in as recorded with nine laws in ten held and not run; the first zone chosen within the hour; of the
   laws the record holds that are read here, four in five as the record has them, each other saying where it
   differs; no law run again denied.
2. **The plan to 930** (the operator, 2026-11-29 14:30: "all adjusted all the way up to 930"; reordered on their
   points of 2026-12-01 15:29). 918 to 926 are made; the law page took three builds where one was planned (920
   its push followed, 921 its four tabs, 922 sixteen trends and a plot that says what it lacks) and the planted
   control two (923 the labelled target from empty, 924 the lattice law from damaged tori), so the list below
   runs four numbers past 930 (the push's reach took two as well: 925 its room, its reserves and its refusal).
   926 is the parked keepers tested for mending (their yes of 2026-12-02 03:13 to 924's question), made before
   the push's remainder because that stands on 925, which has not run on a host. **927** mends what stopped
   study 183 and holds study 184 (their words of 2026-12-02 05:08), and **928** is the handover (05:10). The
   next ones, reordered on the operator's points of 2026-12-02 09:24 and their go of 10:08: **929** (made) the Dex
   page one story: five phases, one ledger, local time and a clock, the ladder's marks from their own counts;
   **930** (made) pages that update in place, the law page reading the dex; **931** (made) verified before zoned,
   every tick saying its failure, study 185 designed; **932** (made) classes the unit of the result under names
   that do not move; **933** (made) every first chunk priced before it starts on the push and the zone search, one
   central law a class to its N limit (left for a build of its own: a size between rungs kept out of the frozen
   score, a rung read once its first seed ends, a zone verified to a size worth its cost); **934** (made) the zoning
   as a benchmark: how each chain was run carried in the dex, a zone run again from the dex alone by each engine;
   **935** (made) a zone searched on other seeds: a design's first seed, study 186 on seeds 3 to 5 with 185 its
   control, each edge the law's or the seeds'; **936** (made) the classes compressed by role and kept lattices, the
   keepers read on paper, a criterion for both judged on 185's or 186's dex; **937** (made) a consolidation and a
   handover; **938** (made, the operator's points of 2026-12-02 18:12 on 185's pages) the header clock kept, every
   rung of a push in one table with its growth and seeds, the class phase with no share before it begins, laws named
   before hashed and a dex-held law drawn from the dex, the Top page one leaderboard, the law page in seven tabs;
   **939** (made, their points of 18:55 to 19:04) a seed evolving then probing with its time and end, "dex" and
   "verified up to", the Dex page's phases saying what they count, three more seeds of a size on a press;
   **940** the first bundles of 185 and 186 read, **941** the paper's keepers as a gate if their criterion holds
   (both in `docs/agent/NEXT_BUILD.md`). Left by 929 to 936, a build each: a size between rungs kept out of
   the frozen score; a rung read once its first seed ends; a zone verified to a size worth its cost; one study on
   both seed sets; the event stream naming the laws that changed; the Explorer and Reports pages drawn in place.

   Then, in this order, a build each: one campaign
   for the map, the finite-size table as data in the register (for every start, the size from which its word
   holds); acting on forecasts, on paper and on the classes found where they held 99 times in 100; the atlas, a
   card a zone and a class; C and assembly admitted as reference engines, every zone verified again on each; the
   ledger's first form, claims and attestations as files, two hosts compared, the register its first claim; a
   model of the map from the finite-size data, where to look next; a consolidation and a handover.
3. **Which zones, and by what, the rest** (911, 912): where a class is read, 4,096 or 16,384 (a changer becomes kept
   on 14 of 87 starts between them); every law of the blind draw classed as it is read, and a blind law in a parked
   class not carried into the dex's zones; the zone gate for the blind draw; the law page saying what each start
   did (913 says it on the Dex page).
4. **Seeing the zones**: the atlas, a card a zone with its light (909), its shape (908) and its central law's
   4x4 motif, after 936 on 932's classes; the law page refreshed in place is 930's; a law to the clipboard as an image. Left of the law page
   after 922 (938 made the run of one size sixteen plots, and the curves a tab of their own): the sizes and the
   record as plots with their table; four trends whose numbers the
   page is not yet given (each start's degree at its start against its end, work used of its limit, a seed's
   seconds, a seed's memory).
5. **After the zones are solid** (the operator, 19:48: "only for confirming the zone itself will we bother with
   pushing the N"): a zone's central law pushed to 1,048,576, and its claim read again there (908's record of where a
   claim can be read is in the dex); a score between zones, several named scores side by side in the dex with their
   definitions, none built until then.
6. **The benchmark across machines** (the operator, 17:00): a seed priced from the timings of the same CPU model
   where a dex holds them; the ground of the network's estimates on the far road.
7. **The project's own map** (the operator, 15:35), once the zone map runs from blind draws alone.
8. **The sampler's trap from empty** (below, item 1 there): the operator's to order.
9. **Older items, kept**: a draw aimed on paper (903); zone 1's lessons not yet made; the Rust engine's bytes an edge
   (`docs/build_notes/BUILD901_NOTES.md`); each probe's own peak memory (908).

**Still open from 884 to 896**, each its own build, the first two waiting on study 178's first zones:

1. **The search's hours** (890's benchmark): a line's steps follow one another, each a ladder to 4,096; since 893 the
   free slots run each line's two possible next points ahead (item 6), the one not needed left unread.
2. **A law taken by its score searched as a zone is** (884's "a smarter zone"): once the zones run out the focus goes
   back to the score and draws rings (861); the search would judge it the same way, its members the laws already read
   near it. Recommended once 178's benchmark is read.
3. **Each term set to 0 beside switched off** (884, law space's faces).
4. **Several sizes of a pushed law at once** (the operator, 09:19; 892's notes): since 893 the N-push buys its own
   rungs (`push_ladder.step`, outside the decision engine), the next once the size below has one finished run, and
   every slot not taken by the rung below runs the next. Open: starting a size before any run below it has finished,
   priced from the forecast alone, the price corrected as the size below reads. Since 897 the push stops at
   1,048,576, so this matters below it; since 900 a rung is 3 seeds, so the next size starts while two seeds below
   still run.
6. **The zone search's idle slots** (893; the operator, 11:37: "those free slots should be used to speed up the zoning
   mapping"): its lines run their two possible next points on the free slots since 893. Its members' readings and its
   edges at 16,384 could use them too, read from 178's next bundle.
5. **A topology probe** (886; "Questions for the operator"), if a zone reads d near 2.

**Still open from before 886** (the plans from 870 and 881 are in `docs/agent/ROADMAP_BEFORE_886.md`, moved there
unchanged by the handover of 895, each marked made where it was):

1. **The sampler's trap from empty** ("After study 172", item 4 there, measured at 854): whether a known law must grow its geometry from empty
   before more compute goes to blind laws from empty; parallel tempering the cheapest remedy, an engine change, its
   Boltzmann known answers read again after. The operator's to order. Since 903 P1's zone is mapped first, from its
   lattice starts and from empty: where the trap begins and ends in its couplings.
2. **Bundles as parts of the map** ("From 881", item 5 there): made in part by the dex (882 to 891: a dex written,
   read in, verified, its zones carried); open: a study bundle itself exported and imported as a map part, several at
   once, and a bundle of another science read for its laws alone.
3. **The neighbours read at a law's earliest identification** ("From 870", item 4 there), the operator's rule to
   choose once an early size is shown to agree with 16,384 often enough; the zone search's judging at 4,096 (890) is
   the first such rule in use.

### What still carries the past

The cleanup the operator asked for (2026-11-18 16:43: "ALL old data we want GONE"; 2026-11-20 03:09: "all references
to studies/data older than 169 out") ended at 829. What carries the past now is this history, the build notes, the
archive pointers (`docs/agent/NEXT_BUILD.md`, "Known blockers") and these rows, each for a build that may touch code:

| Area | What it keeps alive | Where | What to do |
| --- | --- | --- | --- |
| The ring method (886 to 889) | rings at radii, boundary lines halved, the settings on the Dex page's "focus's settings" | `operations/focus.py` (`neighbours`, `_add`, the stages after `NEIGHBOURHOOD`), `study_map.py` | Reached when a law is taken by its score, not by the zone rule: a folder with no dex, or a law the blind draw found once the zones run out; since 913 it takes no law the dex's zones hold (parked, searched or passed over). Keep until the zone rule takes every law; then remove with its settings |
| The focus's three campaigns | N holds a zone's central law only (910), S the lattice control only (911), D nothing since the depth worker's own law was retired (893) | `focus.campaigns_for`, `depth_next` | Made at every study's start. When the ring method goes, the search's campaign and the N-push's are enough |
| A claim's size and a timing's machine (908) | written into every dex, read by nothing since 909 | `operations/dex_claims.py`, `operations/hosts.py` | Kept as the dex's record: read again when scores are reproduced and when a seed is priced across machines ("Next, in order", items 4 and 5) |
| Three judges of a step | the condition of the eight starts decides (913, `conditions.alike`); the curves (`likeness.alike`, `curves`) and the fingerprint (`light`) are kept beside | `operations/zone_search.py` | The two beside go once study 182's P4 and P5 hold; the curves stay the judge where no condition is read |
| Lines on how the chain moves | switched off in the plan (913, `search.kinetic_lines`); the path, the 50% checks at rest and the knockouts of locality and swap are kept | `zone_search.lines_for`, `_dynamics_off`, `KINETIC` | Removed once a study at rest has run without them and nothing asked for them back |
| Calibration remnants | `noise_floors_analysis-4.0.0.json` (used for every table since 4.0.0, and through the control-family match a deep decision's lane) | `research/noise_floors.py`, `graph_scale_dynamics/resources/readings/` | The frozen floors stay until the floors are each law's own errors (asked with 805: the installed table's own d_V floor is 4e-16). Kept, read at 802: `calibration/baselines/276-certified.json`, the cost check's reference (`tools/baseline.py`), and `probe_windows.json`, current (measured again at 805, unmoved). |

**Searches that find the rest:** `gesd` (none left in the code or the readings since 829), `RETIRED`, `LEGACY`, `ACCEPTED_`,
`OLD_`, constants named `*_FROM = 6..` or `7..`, `before 7` and `since 7` in code and tests, `study_16`, `studies 16`,
`159`, and the build numbers inside test names and fixture names. **Not ours, so it stays**: the code that measures known
answers, which is run again rather than deleted.

Whichever build a bundle of the operator's reaches reads it first. **A pilot's bundle** is read against its design's
criterion with the readers `docs/OPERATIONS.md`, "The pilots", names; its reading opens that build's notes and goes
nowhere else, and the folder is then theirs to delete.

### The pilots beside the builds

Studies 169 to 172 are the pilots; none before 169 is kept (the operator, 2026-11-18 16:45: no pilot on probes
about to change; 2026-11-20 14:20: "this is our baseline"). **The rules** (2026-11-13 19:58): a
pilot's folder stays on the build that started it and is deleted once read; what it is read for is committed before it
runs and no law of it is a finding; no build waits for a pilot or is made for one beyond a design file, and a
difference nobody declared is fixed first in the next build; a run answers something a coming build needs. Their part
a build: a new folder, one command, one bundle. Since 806 no clock ends a seed, so a study run twice gives the same
bundle on any machine. Each build's notes say in their first line whether it may be started for a pilot.

## The far road

The operator, 2026-11-28 17:12, "for the far future [...] leave it in now"; nothing of it is planned before the zone
protocol is rock solid on one machine ("First, we want to confirm that everything works for just me as a single user.
Once everything has been squeezed out of our own single machine, then we can start to think about how to turn it into
a Steam game").

* **Science opened up and automated, played**: "open sourcing the scientific process itself and making it so simple
  such that a certain branch of science can be completely automated such that anyone can join"; players add energy
  terms, see at once what a term does to the zones already mapped, and spend their compute where a change might be
  recorded; "if there's any change at all, then you could say that you have effectively created your new phase
  transition map".
* **A peer-to-peer network that keeps the phase map**: people sharing the zones they found and how far they pushed
  them, "an automatic phase map updating itself just by new people joining the network"; work that explores the
  dynamics of dimensions instead of proving effort.
* **An identity from what was verified**: a chain of what a node verified, when and in what order, and how it
  changed its probes, readouts and engines, each swappable on its own; the four engines (Python, Rust, C, assembly)
  the start of a programming lesson.
* **The machine's own budget**: the player sets the frame rate they are content with; below it the workers drop, so
  the node learns how many threads the device spares; research management taught by doing. The dex's hosts (908) are
  the first stone: each machine's timings beside its CPU, never science.
* **The game**: on Steam, natively on the Steam machine, at "the price of a good bread times 10"; aimed at children
  with basic language, no maths needed, the visuals of a law and how it changes the map; a puzzle from scratch (the
  operator's own journey) or from the full dex; "a chat room for scientists, and the program itself does the
  science"; in the end a quiet discovery "that, frankly, we're all scientists".

## Unscheduled

* **A study with directed edges** (the operator, 2026-12-02 19:32: "a new study, where we toggle on the ability for
  edges to be directed with its own set of terms/variants =) so that we can then compare the data sets and see,
  which ones sustain more structure at what timings/budgets? which is more 'efficient'?"): after the paper's
  studies. An edge with a direction is a new kind of graph for every part of the engine: the moves (an edge added
  one way, turned round), the terms (in and out degree, directed cycles and triangles), the probes (a walk that
  follows the edges reads another dimension than one that ignores them) and the calibration table, which has no
  directed lattice. Its first build is the known answers: directed lattices and their undirected twins read by the
  probes both ways, before any law runs. Then the same blind draw on both kinds at one budget, compared by the
  structure each keeps a unit of work.
* **Laws and moves designed together, for healing** (940 and 941, the operator's "perhaps we can find 1 law that lets
  all of them heal?"): no law of the blind draw mends. Putting back an edge taken out is a matter of the moves: a local
  move toggles an edge between two neighbours of a node, so on the triangular and fcc lattices it can propose a removed
  edge (laws there put back 30% to 69% of them) and on the square, cubic, bcc and tesseract lattices it cannot (0% to
  3%, by lottery). Taking away what was put in is a matter of the terms, and the clearers do it where nothing comes
  back. 924 found the square lattice's own law with the local walk, which reaches, still does not mend. A study would
  pair a term that rewards the missing edge with a move that can propose it, on one lattice at a time, and judge them
  by 940's and 941's words.
* **The healing board on the pages** (940's reading, the operator's 19:32 "how would/should we rank the
  classes/zones up anyway? whatever is most 'healing' like perhaps?"): a column on the Top page's leaderboard, each
  zone's points and the lattices its central law clears, filled when a dex is read in by the same harness at a size
  and length a host can afford a zone. Held off by 941: clearing at 250 sweeps is mostly a passing state (its K3
  and K4 fail), so the board goes on the pages only if a later screen finds a clearing that holds.

* **A shared mapping effort, once one node has proven it** (the operator, 2026-11-25 11:08 and 11:10): when the zone
  mapping is confirmed on the host and only needs more compute, a node's bundle seeds another's study (865's seed is
  that path already, append-only, by science hash), its regions with their laws, ranges and the law sets that sustain
  them shared; the paper's invitation is to run a node and add terms to the collective map. Before it, the engines in
  order, each proven by replaying a study's seeds to the bit and timed on the same seeds through the same search:
  Rust to the limit of the language (the engine's diet, planned), then C, then x86-64 assembly
  (`docs/agent/APPEND_ONLY_PLAN.md`, the reference set of four).

* **Is the Rust engine as lean as it can be, in memory and in speed?** (the operator, 2026-11-24 18:28): not
  measured. A profile at 65,536 nodes, the bytes a node and an edge and the moves a second against a plain adjacency
  list of the same graph, says what is left; it comes before group D, whose depth memory sets.
* **The square lattice's hysteresis, a phase transition the instrument can report now** (2026-11-24): P1 holds its
  torus and stalls near 80% of its energy from empty (854's table). Run P1 with beta swept up from empty and down
  from the torus at 256 to 4,096, the energy a node and the induced squares at each beta: two branches that meet
  only at the ends are a first-order crystallisation, measured, and the loop's width at each N says how the trap
  grows.
* **The quantum walk beside a law's reading**, once its known answers are committed (`docs/agent/APPEND_ONLY_PLAN.md`,
  L2): on a chain's final graph, as the four probes are read, so a state that diffuses but holds a wave is named.
* **A release path for pages and appended files** (the operator, 2026-11-24 19:56: "that fast lane path for docs only
  updates shouldnt take that long"): `package_release.py --fast` taking a build whose only changes are pages, readings
  and files that no frozen source imports, without the PostgreSQL lane; today any change under
  `graph_scale_dynamics/calibration/` or a frozen source takes the full lane, about 22 minutes on two cores.

* **Can the probes see eight dimensions?** (the operator, 2026-11-24 19:49, and 2026-11-25 00:25: "is there enough data
  provided in their paper to reproduce their claims?"): read at 860 on this tree's probes. The 8D cubic torus at
  65,536 nodes reads d_V 5.07 and d_s 6.7 and refuses d_B and d_w; E8's torus at 256, 6,561 and 65,536 nodes refuses
  all four, the whole graph within four steps. A scaling window at d 8 needs a side near 20, about 2.6 x 10^10 nodes.
  So E8 is appended to the table as a known refusal at the host's sizes (side 4 and 5), with the 8D cubic lattice
  beside it, under the append-only plan's rule (a criterion before its readings vote), and no study at a cap above
  32 is run for it. The paper itself has no reading the instrument makes: its one number reproduces by arithmetic.

* **Calling a lattice left alone before it runs** (850): the early call from a chain's own moves catches a quarter to two
  thirds of the still lattices at 1,024 or 4,096; whether any single move of the law pays at the perfect lattice could
  call them before any chain runs, starting from `tools/neutral_moves_check.py`.
* **A law stopped `empty` while its other starts are full** (849): when every start but the empty one stops at the
  mean degree cap of 32, the law's own reading falls to the empty start and the stop is named `empty`, as in three
  of H15's four 1e-9 twins in study 175. A truer name changes a decision's words, so it is the operator's to agree.
* **Distribution: every folder its own seed** (the operator, 2026-11-21 23:21: "if 1,000 people run it, that 1,000 different starting seats have been tried out ... for later"): a run without `--study`, or of a design with no `search_seeds`, draws its own seed already; what is left is study A's design for others to run without fixed seeds, each bundle carrying its seeds so the runs pool and any one can be run again.

Each is fixed or closed before study A's trial, in builds held to move no output a running study runs; 814 sorted
them.

**Touches what a study decides, records or replays** (measured on the pilots' bundles first, each fix named in the
notes):

* Where repeats_a_known_result or a gate can still change a law's share or signature at a size, the law waits, as
  before 834, for every earlier law to be past that size: a gate with `confirm_after` let-through laws there, or
  `known_result_after` laws sharing a signature. The narrower wait is for the laws let through by that gate, or sharing
  the law's own signature, alone; measured on 170's bundle (where the gate acted, as seen_enough) before a gated study
  runs, once there is more data to measure it on (the operator, 2026-11-21 02:32: "wait with this until we have
  more/better data"). In 172 a fact gate may confirm in 2,500 laws, so its laws may wait there; since 834 a waiting law
  gives up its place.
* **repeats_a_known_result tuned after the other gates** (the operator, 2026-11-21 02:32: "A gate we definitely want to
  keep, but not enabled at this time"): until then it records only and marks no law, and the laws that reach the same
  result are found by the signature every decision from 4,096 carries, in the study's tables; 172's criterion reports
  them so.

* The fate of a lattice chain whose mean degree is more than a tenth from its start's reads the reach alone below a
  kept of 0.8, so a random graph of half the fcc start's degree reads `partly` at 1,024 (819's K1, K10, K11): read on
  169's bundle how often a chain's fate is `partly` with its degree off by more than a tenth, by start and size, before
  `observability/starts_reading.lattice_fate` reads such a chain `melted`; then 819's criterion run again on the fix.
* **The let-through ledger leaves out the verdicts of a law stopped `over_budget`** (821; done at 841 as a design's
  `ledger_counts_priced`, on in study 173): `Ledger.feed` read `salted` only on `run_next` or `hold`, so 11 laws of
  169 that gates would have withheld were in no gate's count.
* **What a gate withholds that scores** (821, on 169's score's list; corrected at 825): all 10 of 169's drawn laws
  that score come through a lattice start and meet a gate read off the twin starts (at 256, 1,024 or 4,096); the
  ledger counts them held. (Its other three scorers are the standing controls.) Read on 170's
  let-through laws before any gate is confirmed for study A: what the withheld laws score a size later, by law id.

* The score names a standing control's given chain "given (random)" where it starts at the declared answer (825, on
  169's controls): report 28's entry for a control lacks its `given_family`; read on 170's bundle, fixed in the report.
* `complete_rung` records a decision and its core-seconds when no job is created (`decisions/depth.complete_budget`,
  `decisions/decider`): read on 169's decisions how often, before changing what a decision records.
* From the code review of 2026-10-20 (`GSD626_review_reports.md`, the operator's; not in the tree, so each is checked
  against today's code when it is taken up): memory kills classified the wrong way round
  (`observability/child_diagnostics.failure_class` reads a SIGKILL as `oom_killed`); report 28 and the law page reading
  the space score's stage differently; the worker reading a child's whole output into memory.
* What still reads the fleet's state when it decides, none of it acting where a ladder ends at 65,536, as 169's does
  (806 found them): a deep size's lane (`deep_lane_full`, `lane_resumed`, `lane_yielded`), `hold_released` when the
  queue is empty, the structure gate's audit and plateau follow under their in-flight counts, the gate's early stage on
  its five-minute cache. Each takes a fixed point of its own before a study deeper than 65,536 is run twice.
* The control-family match compares a law only at a size the calibration table holds a cell at exactly
  (`research/stability_score.control_family_match`), so the balanced binary tree (2^k - 1 nodes), the gaskets and the
  close-packed 4D lattices are never matched; a match withholds the law's points from the score, so a match at a
  nearby size changes the score, read on the pilots' laws first (moved here at 837).
* `REFUSED_COMPUTE_BUDGET`, which nothing has written since 782, is still a bucket (`scaleflow/probes.py`,
  `decisions/gates.REFUSAL_LIMITS`, the law page, two tests); taking it out moves every report's bucket counts.

**Touches nothing a study decides**: none left; 837 took the list (below, and closed). Its notes say which were fixed
and which were closed.

**Closed, with the reason**:

* **The budget is read only between chunks** (821 on 169, 99 seeds past it; 172, 127): made at 840, a stop inside the
  chunk in both engines at the same move, the seed ending on its last whole chunk; a stop waits 120 s for the save
  and a seed saves inside a long chunk (`docs/build_notes/BUILD840_NOTES.md`). Left open by it: the first chunk runs
  whole; a save is JSON of every chain's edges, 19 s at 65,536 at mean degree 32, and grows with N, so before a study
  deeper than 65,536 the state is written faster or the wait is scaled.

* Taken at 837 (`docs/build_notes/BUILD837_NOTES.md`): a seed whose worker commits reads `committing`; the release
  ships only what git tracks and names what it left; `tests/integration/test_operator_path.py` runs its fleet in a
  folder of its own; the Campaigns page divides the fleet all or nothing and answers a failure as what failed; a
  deletion checks its guard again under the maintenance lock; the disordered reader leaves a study's controls out;
  the last dashboard test that read the page's source as text runs its code; two timing assertions count work instead.
* Kept at 837, each with its reason: the three connectivity floors', `DEGRADED_WITH_N`'s and `audit_sample`'s names
  are recorded keys (a campaign's spec, a policy's fingerprint, every report's bucket counts), and
  `docs/DECISIONS.md` says what each means; the CPU tile's btop is the publisher's child and dies with it
  (`power_sidecar._die_with_parent`), and an orphan one is ended at every fleet start (`leftovers`, `orphan_tile`);
  a re-made folder's old PostgreSQL is ended by `leftovers` (`replaced`), now held by a test; the staleness probe the
  2026-10-20 review named is not in today's code (the source fingerprint hashes every byte, the landscape counts
  inserts, updates and deletes).

* The d_s shape's errors are generous (`measurements/d_s_shape.py`) and the spectral gap is reproducible to its
  solver's tolerance, not to the bit: each touches a frozen file of the table's key or the start reading's
  fingerprint, so only on the operator's word; both stay as they are.
* The Rust engine on Python 3.14 waits for a PyO3 that builds it: outside the tree.
* Decisions of the starts' rule with two held lattices not replaying from their own row (the review of 2026-10-20):
  every decision of 169 and 170 replays from its own row (821, 827).
* The work unit weighs an energy evaluation alike at every degree (814): measured at 821 on 169's seeds, a unit at
  4,096 takes about twice the host's seconds at mean degree 16 and up as at 1 to 4; it decides nothing, the budget
  being in units, and the hours beside the units are an estimate.
* Readouts split by dynamics regime and by bands of each axis, budgets that scale with locality or swap share, causal
  structure as an axis: features, each offered when a study's data asks for it; the MEM BW tile after a suspend is
  parked by the operator.

## Open questions, gated on data

* How each reading of two chains' meeting scores; whether a rung's uncertainty should be the between-seed dispersion;
  seeds per rung at low N; geometry on budget-terminated envelopes; how large a budget (read on 169 at 821: 4,096 binds
  most; 171 runs four times 170's there); two consecutive certificate passes; does a seed at the multiplier's ceiling read
  what a certified one does.
* Is a hold a shape, read against its start's census and largest piece?
* Is the second number the cycles: beyond the degree, does d_s fall with the cycles a node sits in?
* Do the controls pass on the whole ladder (`tools/positive_control.py check <bundle>`), and what does each gate cost?
* The mean degree k (the operator, 2026-11-17 19:32): does a law under k 3 at a size ever score at a larger one, and
  what would a gate on k cost? Read on every pilot from 169.
* Rings (19:17): can they be parked before 4,096 from the energy (degrees alone, least degree 2) or from k, at what
  cost? Read on every pilot from 169. In 172 at its progress bundle 37 laws match the ring's calibration family and
  about 45 have a chain from empty or random reading d near 1 at mean degree near 2 in several pieces; none scores
  yet, a score needing a piece of 4,096 nodes at two sizes. They are classed and predicted, not parked (the operator,
  2026-11-21 18:08).
* Coefficients scaled by N (19:35, not strictly local): does a law with a coupling scaled by N ever score? Studies 169
  and 170 draw only laws free of N (the operator, 2026-11-18 01:04 and 10:17); asked again when a study draws such laws.
* What the sizes to 4,096 say (2026-11-18 00:12): a chain steady from 1,024 to 4,096, the kind of law, the starts
  alike at 1,024, the squares a node; read on 169's and 170's bundles before any gate moves.
* Additions draw from every pair of nodes and a run is the same number of sweeps at every size, so a law adds near
  a node a count of edges that does not grow with the graph (795): is that the dynamics the search wants at 65,536?
  The operator's to weigh; nothing changed.

## Standing constraints

Not to be re-litigated; a build that breaks one says why in its notes. The operator's own are `docs/HISTORY.md`,
"The operator's standing decisions"; these are the engineering rules every build keeps.

**Code and release**

* **A tree is self-contained**: what a new study starts from is in the archive
  (`tests/unit/test_a_tree_reads_nothing_outside_itself.py`).
* **A folder's scratch outlives a restart, and a superseded folder's does not.**
* **Nothing is kept in RAM without a ceiling and a place to overflow** (the scratch is half the host's RAM, moved to
  disk past 60%). A write that can fail belongs inside the `try` that gives the work back.
* **The Rust engine is the default, in the lane too.** `GSD_ENGINE=python` skips its cases only when set on purpose.
* **Only `tools/package_release.py` produces an archive.** If the gate will not run, fix what stops it.
* **No Python file over 100 KB and no function over ~400 lines.** The offenders are an allowlist that forbids silent
  growth: a build that grows one raises its bound and says why.
* **Every archive that leaves this machine bumps the build number**, its notes ending in `## Verification` with the
  token `GATE_RESULT`, which the release tool replaces with the full-lane line.
* **A projection between a producer and a report carries new fields by default** and names what it drops.
* **A concept that can grow is imported, never retyped**; a set of names is derived from its enum.
* **Every periodic interval is whole ticks of `domain/cadence.py`** (`tests/contract/test_one_tick.py`).

**Contracts and campaigns**

* **A recorded contract does not change without a reader for the old one** while a live database holds it.
* **A change a live campaign cannot satisfy is a bug in the build.** Silence never selects the dangerous configuration.
* **`schema.sql` has no in-place upgrade**: an edit strands every live database; prefer an existing table.
* **Depth is earned, and the operator sets how strictly.** Held laws are released only into an empty simulation queue.
* **Limits are population definitions, not tuning knobs.**

**Measurement and selection**

* **Three seeds a rung is a floor.**
* **Frozen and fingerprinted sources change deliberately**, re-anchored with evidence that no measured output moved.
* **The score is triage**: only rungs above the connectivity floor, and a usable top rung inside the tolerance.
* **A stop rule is not adopted until its loss is measured on the audit sample**, judged on what its predicate reads.

**Evidence, reports and tests**

* **A field is read from where it is written**; a report field is only as real as the SELECT that fills it.
* **A report that examined nothing must not look like one that found nothing.**
* **A measurement is not shipped until something has read it end to end on real data.**
* **Every dashboard render function ships with a smoke case that runs it with real rows**; a repository method with
  a case against a live database.
* **A guard protects the thing, not the thing next to it**, and a refusal names a recovery that exists.
* **A collector** runs from the project root with no required arguments, never writes to the database, records its
  failures inside its zip, samples on the four-second tick and prints the zip's path last.
* **Two environments only**: the research host and the agent sandbox (`docs/agent/TARGET_ENVIRONMENT.md`).

## Build cadence

Feature and fix builds change what the fleet does or shows. Consolidation builds change no behaviour: they fold the
notes of every build but the ten before them into a few lines of `docs/HISTORY.md`'s eras and keep their own notes
and those ten in `docs/build_notes/` (the operator, 2026-11-19 22:05; each build's notes stay in its own archive);
rewrite every standing document to say what is true now; check the documents against each other and the code; and
prune this roadmap. A feature or fix found on the way is recorded here.

Consolidation builds: when one is felt to be needed, on no schedule (the operator, 2026-11-24 10:22): when the notes
pile up or the standing documents drift, never in the middle of a fix a live folder waits for; the operator can call
one or skip one. A consolidation changes no behaviour and says so in its notes' Type line.

`tests/unit/test_build_cadence.py` reads the line above, holds that no line plans the next one, and holds a
consolidation to changing no behaviour.
