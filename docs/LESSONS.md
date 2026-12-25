# Lessons

The rules this project learned by shipping their opposite, each once, with the shortest pointer to its case and its
guard where it has one.

## What not to do, in short

The three that cost most often:

* **Do not ask the operator to run a query or a command of your own, and do not hand them a patch.** Ask for a bundle
  (what the database holds belongs in it) or an existing collector's zip ("Evidence"); they apply archives
  ("Releases").
* **Do not ship a fix for a fault you have not measured.** Reproduce it on the path it happens on first ("Diagnosis").
* **Do not change scoring or decision semantics, or fix a validity predicate, in a build about something else.** A
  validity predicate is the search's denominator: measure a change to it, write the numbers down, and change it only
  on the operator's decision.

And:

* **Do not read a number from a run that did not come to rest** (989; the operator, 2026-12-06 19:14): the run-level
  checks had found the fault, and every reader downstream ignored their verdict. A reading exists only where its seeds
  are certified; refuse, never flag (`docs/agent/CERTIFIED_READINGS.md`). A cut that stops a run is a stopwatch, not a
  measurement.
* Do not weaken a test to make a change fit: every guard that refused a change here was right. Reversing a standing call
  is a design change, not a test deleted.
* Do not compare a frozen spec with a raw one: freeze both sides first.
* Do not type out a shared set, or compare against a state the producer never emits: import the module's constant
  (`decisions.engine.WINDOW_TERMINATIONS`, `TERMINAL_CANDIDATE_STATES`, `INTERRUPTED_ATTEMPT_CLASSES`; a test fails on a
  literal list of states outside `domain/model.py`).
* Do not validate a stored fragment as though it were the whole: validate it as its reader sees it.
* Do not read a search through `head`: read the whole result, or count it first.
* Do not build a recommendation on an idea of the operator's before saying it back to them. Their "two sets of probes"
  (2026-11-12 10:42) meant a second set of four; the answer split the four into two pairs, recommended a verdict from
  their agreement, and both went: theirs as more than is needed, the answer's as not what they meant.
* Do not compare two readings that differ in more than the one thing asked about: a scheme moves an edge as a seed
  would (935). Do not judge a rule on the data it was chosen on (936).
* Do not report agreement where nothing was compared (929), or a limit passed without reading the limit the record
  was held to (929).

## From 1081

* **A picture for a program on the operator's screen is tried in that program.** 1126 gave each film a cover and said Dolphin shows it, from KDE's source; its test read the cover back with ffmpeg.
  On the operator's screen no film showed it (2026-12-22 08:37). 1132 was tried in Dolphin itself, in a system of its own under a virtual screen (`debootstrap`, Xvfb): one that passes covers by,
  the tool run with its window open, the film renamed.
* **The one part of a step that is not tried apart is the part that stops the machine** (1081): 927 guarded each
  zone's search, the push's ladder stayed outside, and a missing key in it failed 193's every step for seventeen
  hours, the fleet idle once the blind draw's last law was read. Where a loop saves nothing until it passes, every
  thing it loops over is tried apart, named when it fails and let go after a few tries.
* **A page that says a thing has failed 931 times is read first** (1081): the Dex page said it, with the file and
  the line; the request beside it was about a table's layout. The data in hand is read whole before the work asked.
* **A fix that asks for the same thing again is no fix** (1081): the short size asked for the design's first three
  seeds, which it had, so each step found it short again. What is owed is named by what is missing.
* **A number read once is kept by what it was read from** (1081): a dex write read every law's probes and every
  run's evidence again each time, 75 of its 99 seconds; kept under the artifact and the measurement they came from,
  the next write reads only what is new.

* **The gate reads every page of the build as the build stands** (1082, refused twice): the next build's page named
  a tool the next build would make; a page names a tool only once it exists ("to be named" until then).
* **Nothing else runs while the gate runs** (1082): a study started in the sandbox beside the release made two
  timing tests of the calibration fail; alone they passed. Two cores are the gate's.
* **A number that means "none" to a design can mean "no limit" to the code** (1088): 194's law budget of 0 drew 80
  laws blind at its first start in the sandbox; starting the design once is what showed it.

* **A step that waits behind a list inherits the list's slowest law** (1091): the heal step's 64 laws were put last on a
  push list of two slots, one held for days by a law at a million nodes, and the operator read a working study as
  stuck. Work a step needs is given room of its own, or the step does not ask for it.
* **A plot that stops says why where it stops** (1091): four quantities ended at 64k because the dex never kept them
  above, and the page drew the end as if the law had.
* **A time missing from a page is looked up before it is called missing** (1091): "no time" stood on runs whose own
  measurement held every second of them.
* **A bar is set wider than what it measures varies by itself** (1092): the dashboard's database work was held to 5% over
  one viewer's, and one viewer's minute varies by 12%; the gate refused a whole release on it.
* **A rule's wrong calls are read before the rule is frozen** (1092): 19 of the 24 starts the skip rule got wrong were lines,
  16 of them on three laws at a mean degree near 2.02 whose reach grew less than twice between 1,024 and 4,096: rings with
  shortcuts. One check on the reach took the wrong calls from 24 to 4; on imported laws it was never shown, from 71 to 30.
* **A study that runs another way is looked at on every page before it is sent** (1094): 1093 ran 194 in the sandbox and read
  its tables, and opened neither Home, Top nor a law's page under it. Home read campaign 1 alone, which waits there, and stood
  empty; the operator found it within the hour.
* **An order that ends nothing cannot be timed** (1094): six sizes advanced together over 710 laws and no size was ever done, so
  no time left could be read and no delay seen. One size at a time gives the same runs and a size that ends.
* **A size hidden says whose fault it is** (1094): one start not at rest on one seed hid all eight on the law's page while the
  engine let seven go on; the page and the engine read the same rule now.
* **A question is looked up before it is asked** (1097): the reply to 1097 asked whether a new law that shows nothing should stop at 4,096 with a tenth let
  through. The blind draw has done that since 170; only 194, whose gates note and hold nothing, does not. What a design of one study does is not how the blind
  draw works: the last blind study's design and `docs/HISTORY.md` are read before a question about gates goes out.
* **A page that only grows stops being read** (1098): the roadmap had 255 lines of questions, nearly all answered, above 650 lines of builds already made; the handoff
  said study 193 was running a day after it closed. A new context that reads such a page asks what was answered. What is done leaves the page in the build that does it.
* **What is let in is judged at the door** (1097): the dex took a law in on a score or on a place in a list and never looked at it again, so 139 of
  1,060 laws had nothing left to read and were due to run in every study. A list that is run again needs one test for staying, made at every write.
* **A count on one study's rows is said so** (1097): 38 laws to retire, counted on 194 alone, were 32 once 191 to 193 were read beside it: six had kept
  a lattice there.
* **Two readings are compared at like length or not at all** (1096): dex 193 against dex 194, under the same rules, seemed to say 11 of 80
  laws had moved at N=65,536. Ten of them had run 2 to 32 times shorter before; at like
  length 1 of 43 moved. Anything that compares two studies leaves out what one of them ran twice as long, and says how many.
* **A run is stopped and taken up at every length it can reach** (1096): the floor (1069) took runs past their ceiling, and no test stopped
  one there; in 194 each such run failed for good when its slot was taken. A change to how long a run goes is tested stopped and resumed.
* **At rest at one length is not at rest for good** (1096): in the sandbox `644e9d86` held three lattices without a move for 960
  moves a node at N=1,024, passed twice, and filled up to the cap before 3,840. A larger size that needs a longer run says so first.
* **What a study leaves out is asked, not decided alone** (1093): 1092's design for 194 left the dex out to keep the new
  study from getting stuck, said so in one clause and asked nothing; the operator wanted the dex mended and tested again.
* **"Confirmed" says up to where** (1093): 418 laws of dex 193 stood as confirmed, 181 of them on N=64 alone, since one
  start not at rest had refused the size for all eight and stopped 272 of the 321 laws run again.
* **A claim read on the laws that lasted is said of those laws** (1091): "every line-maker prefers degree 2" was read on
  the dex; over all blind laws more than half do not, and fade.

## From the session of 1074 to 1080

* **A bar is a count of exceptions or the operator's own number, never a guess** (1076; the operator, 2026-12-13
  11:08: "why guess percentages when we can just let the data speak for itself?"): the dex's first gates set 20%, 1%
  and 85% by eye below the dex's own figures; committed again with G2 to G4 failing at their first exception and G1 a
  count. A threshold a reader would have to defend is a sign the bar should be a count.
* **A rule found on a dex is tested on laws it was not built from** (1076): on dex 192, no law with dark twins at
  1,024 grew (0 of 227); on 193's own blind laws, 26 of 636 did. The dex holds laws that survived gates and searches;
  the blind draw does not. The saving the dex promised, half the hours, was 4% on the laws it would meet.
* **A check at the end of a run leaks by every path that ends a run** (1076, 1077): the floor, read where a run passed
  its certificate, missed the runs that never passed, the runs that ended before a longer smaller one existed, the
  push's ladder run all at once, and 66 of its own. Held by the order in which sizes are taken, within a campaign, it
  showed none in the sandbox. A fleet mode takes from its own campaigns only, so an order across campaigns would
  stall it.
* **Price a choice against all the hours, part by part** (1078; the operator, 13:44: a gate saves a quarter or is not
  added): the edge search was 40% of 193's first bundle, 24% of it reading edges again at 16,384, where two in three
  moved. The cheapest-looking cut (stop reading them again) saved under a quarter and left the map wrong.
* **A reading that moves is a result, not noise before an edge** (1078; the operator, 14:31): along 27 of 38 lines of
  steps judged alike, a probe moved past three errors before any start's word changed. The word is coarse; the
  numbers under it answer "which way does this coupling move this reading".
* **The release's own refusals cost a lane each** (1076, 1078): a pin moved without its file named in the notes, the
  notes without the bare `GATE_RESULT` token, and `docs/WHERE_WE_ARE.md` one line over its 90 each stopped a release
  after or before its 33 minutes. Run `tests/contract`, `test_where_we_are_is_current.py`, `test_next_build_is_named.py`
  and the read-first budget before the gate, and name every pin and frozen file the build moved.
* **A worktree lacks what git ignores** (1077): `tools/outputs_of_a_law.py` on a fresh worktree of the build before
  named two outputs moved, both from the calibration table it lacked; with the table copied in, none. Copy
  `calibration/probe_calibration.json` into any clone that reads the instrument.

## From the session of 1068 to 1073

* **The operator's command comes from the Operations page, never from the sandbox's recipe** (1071 and 1072; corrected
  at 1073): two builds' notes told the operator to start 193 with `--var <folder>/var`, the flag that lets this
  session's rehearsals share one tree. Write "What the operator does" from `docs/OPERATIONS.md`, and keep that page's
  paragraph on the next study true in the build that changes it.
* **A done mark that waits must say what it waits for** (1072): 192's zone row waited for every judged law to sit in a
  zone; about three sat in none, the row stood at 99% with nothing left to search, and the class pushes that wait
  on it never began.
  Name what holds a phase open, and stop waiting for what no step will place.
* **Read a gate's let-throughs on a bundle before its share is set** (1072): on 192's bundle, the let-through past
  `nothing_read` bought 61 laws at 65,536 and none scores, while the one past `starts_apart_twice` bought R2's law and
  eight other scoring ones. The same share is waste at one gate and the study's best find at another.
* **A reading's seeds are the seeds it summarizes** (1072): a first cut that counted seeds across a law's campaigns
  would have kept 1,536 of dex 192's 1,540 readings on fewer than three seeds; caught by running it on the dex
  before writing the rule down.

## From the session of 1041 to 1048

* **The repository is attached before the first build, a sixth time.** 1041 to 1048 kept 1040's archive's account
  of GitHub (871 to 927 on `main`, 938 on as archives alone) while `main` held 1034 (#104): the session began from
  the archive and attached the repository only when the operator asked (2026-12-11 08:23). The lesson of the
  session of 1026 to 1034, below, says the same; it lives only on `main`, which an archive's context never reads.
  So the archive's own pages now say it: `docs/agent/NEXT_BUILD.md`, "Starting cold", names `main` first.
* **A column copied from the seed is not the chain's verdict.** Dex 191's chain rows carry `certified`, `refused`
  and `seed_ended` as the seed's verdict, copied to every chain of it; the chain's own is `held_back`. Read as the
  chain's, `certified` made four classed laws look built on uncertified chains (2026-12-10, 1042's reading), and
  the claim went to the operator before it was checked against `held_back`, which showed every word on a certified
  chain. The READMEs of the dex say which columns are whose since 1042; a claim about a column is checked against
  what the README says the column is before it is said.

## From the session of 1026

* **A rehearsal tries the order the operator will use, as well as the harder one.** 1026's rehearsal uploaded dex 187
  during dex 190's check, a harder order than the plan's; on the host 187 came after 190's zones were searched, and the
  fleet's mode, which let the dex campaign run only while the first dex was checked, left 187's runs unclaimed for half
  an hour (1027). Each order a plan names is rehearsed, or its path is held by a test.
* **A price counts a run's whole time.** The record's chain seconds were 3.6 hours of dex 190's read-again; the runs
  took 8.0 (a run's work beside its chains: 2.1 times at N=16,384, 7.9 at 256). A price is the record's seconds times
  what a run here takes against them, once runs here can say it.

* **A plan says how a dex will be read in only after reading whether its laws carry their readings.** The plan of
  1026 to 1040, approved, said dex 190 would be read as recorded, from its science and its host alone; the rehearsal
  read it in as every law, a dex of 1006 carrying no reading of its laws' starts (`register.has_reading`), and 191's
  criterion, committed before the rehearsal began, says "as recorded" in M2. The criterion stays as committed and the
  notes name the clause that will fail; `register.mode_for` and `dex.seeding`'s `recorded` say it in a second.
* **A dex's laws are compared with their record on the record's own seeds.** Dex 190's laws ran on seeds 6 to 8; a
  dex campaign ran every law on 0 to 2, so a chain-by-chain comparison would have found no chain to compare
  (`operations/recorded_seeds.py`). Which seeds a record ran is read before what it is compared against.
* **A change to how the web front answers is run with every test that builds its handler.** The upload read the
  request's verb in `_answering`; a seam test builds a handler with no request line and drives `_answering` by hand,
  and the gate failed on it (5,160 passed, 1 failed, 35 minutes) where the check set had picked tests by name. Pick
  the tests that import the module touched (`grep -rl` on its import path), not those named like the change.
* **A rehearsal uploads through the page.** The upload was tried in a browser on the admin link, as the operator
  will, not by copying into the folder: the page's file input, the admin token and the origin all on the path.

## From the session of 1026 to 1034

* **The repository is attached before the first build, and the archive compared with `main`.** 1026 to 1034 kept
  1025's archive's account of GitHub (871 to 927 on `main`, 938 on as archives alone) while `main` held 1025 (#103),
  a fifth time: the session began from the archive and attached the repository only when the operator asked
  (2026-12-10 08:29), though `main`'s lesson below says to read it first. The first step of a session given an
  archive is to attach the repository and diff the archive against `main`: what differs is taken in before a word
  about GitHub is written.
* **A new tool's name is looked for in `tools/` before it is written.** 1032's compression reading was written over
  936's `tools/class_compression.py`, a different tool of the same name; the gate caught it only because
  `docs/TOOLS.md` then named one tool twice. 936's tool came back as it was and the reading took its own name
  (`tools/class_rules.py`).

## From the session of 1017 to 1025

* **A change to where a campaign runs is checked with the PostgreSQL tests that drive it, before the release.** 1022
  moved a class's zone search into the class's own campaigns; the check set and the unit tests passed, and the gate's
  PostgreSQL lane failed on a test of 918 that read the centre in the shared edges campaign (the tree back at 1021, no
  number spent, 33 minutes gone). The test was right about where the run had been and the build about where it
  belongs: the test was moved with the run, and the notes say so.
* **A test's fixture names a law by its fingerprint.** A record written as a dex and read back keeps only the laws
  whose spec hashes to their name (`dex._fingerprint_ok`): a fixture of laws named `a` to `d` with empty specs read
  back as a dex of none, and a tool's test passed on nothing until its laws were real.
* **The cloud machine can restart under a running release.** It did twice, in 1022's second gate and in 1025's first:
  the release's journal put the tree back at the build before on the next start (`tools/package_release.py`,
  `restore_from_journal`), and the release was run again whole. Nothing that runs detached outlives a restart; a wait
  is a call that is open.
* **The repository is read before the first build, where it can be attached.** 1017 to 1025 kept 1016's archive's
  account of GitHub (871 to 927 on `main`) while `main` held 996, then 1016, a fourth time: the repository was
  attached only when the operator asked (2026-12-09 07:43), so the lesson that says to start from `main` (the
  session of 1008 to 1016, below), written on `main` that morning, could not be read. A session that can attach the repository reads `main`'s pages and lessons before it writes a
  word about GitHub.
* **A short rehearsal reads what a short run makes.** Ten minutes of 190's design made 96 seeds at N=64 and a dex of no
  law, none having scored; the replay's rehearsal took its runs from the folder's own tables, which the dex is made of,
  and said so.

## From the session of 1008 to 1016

* **An archive's lessons about GitHub are on `main`, not in the archive.** 997 to 1016 repeated 996's archive's
  account of GitHub (871 to 927 on `main`) while `main` held 996, for the third time: the lessons that say "read the
  remote before writing about it" and "an archive does not carry what its pull request was corrected with" were on
  `main` alone, so no session from an archive could read them. The pages now say to start from `main`; a session
  that has only an archive reads `main`'s `docs/LESSONS.md` and pages first.
* **A test that waits on the clock fails under load.** 1014's first full lane failed in
  `test_calibration_charges_what_cells_may_still_take.py` (an order kept by a patience of zero, three lanes on two
  cores); alone it passed three times and the second lane passed whole. A failure that the code did not cause is run
  again alone before it is believed, and named in the notes.

## From the session of 996 to 1007

* **A file sent in the chat is checked before it is read.** The dex of 189 sent on 2026-12-08 through a mention arrived
  as text: every byte that is not text replaced by `ef bf bd`, 2,824,008 times in 12 MB, the archive lost; the bundle
  attached beside it arrived whole. Its first bytes say it at once (`50 4b` for a zip, `28 b5 2f fd` for zstd); ask for the file again,
  and read what came whole meanwhile. Sent again inside an archive of its own, it came whole.
* **A number a reading gives must mean the same in the next reading.** Two readings of two bundles of one folder, and
  of its two dexes, gave every one of 189's classes another number (the 68 laws of C1 at 15:53 were C4 at 06:00), the
  words of every law the same: a register's names are carried with its data, or they are not a register.
* **A measure taken at the bundle's instant measures the bundle.** 189's P7 read 422 runs queued and none running at
  05:59:32Z: the bundle had paused the fleet for its reports. Over the 17 hours before, no seed went more than two
  minutes without another ending. Read a fleet over the time before its bundle, from its runs or its seeds' ends.
* **An instant sampled once a minute is not a minute.** 1005 called a minute idle when one instant in it had a run
  queued and none running; with runs of a second or two and a second to lease the next, the instants landed in the
  gaps (1006 reads whole minutes and adds the gaps up).

## From the session of 991 to 996

* **Read the remote before writing about it.** 991 to 996 kept 990's archive's account of GitHub ("871 to 927 on
  `main`") while `main` held 990: the session never looked. `gh auth status` said its token was invalid, yet the REST
  API answered through the session's proxy all along, and a repository attached to the session pushes. A build reads
  `main` before it writes a word about it (`CLAUDE.md`, rule 3).
* **A merged branch is deleted, by the repository.** 99 branches had gathered, one a build, each kept after its pull
  request was merged; the commits live on in `main`, so the names only hide which branch still holds work. A session
  here cannot delete a branch (its proxy refuses, by the API and by git), so GitHub's setting that deletes a pull
  request's branch once merged does it.
* **A page says what was done, after it is done.** #99's pages said the branches were deleted before the deletion
  was tried, and it was refused: they were written ahead of the act, and #100 corrected them.

## From the session of 983 and 984

* **A session that cannot reach GitHub does not repeat its archive's words about it.** 983 and 984 were made where the
  repository could not be read, and their pages kept 970's archive's account (928 to 970 waiting to be merged) after
  `main` held 970. Where the remote cannot be read, the pages say what was last known and when; the first session that
  can read it mends them, as the pages commit on `build-984` did.
* **A fault is ranked by what can reach it.** The review of 970 put the engines' two faults first by their kind; no
  request of this tree's own reaches either (984 tried both on the built libraries), so for a running study they
  weighed less than a login that loses its token.

## From the session of 959 to 970

* **Work that can start is started.** 187's verify waited 4 min 43 s behind three laws it did not depend on,
  because the check asked for it last, and the fleet stood at three workers of sixteen: to the operator that looked
  like the stall it had just been mended of. Before a phase is made to wait for another, say what it needs from it.
* **Where two rules order the same queue, read them together.** A tier decides which campaign is offered, a rank
  inside the tier which run is taken, and a repair resets ranks: moving the verify campaign into the dex's tier
  alone would have put its 1,464 runs ahead of the three laws again. The offer is now split by campaign.
* **A merged number says whose it is.** The fleet ladder took the largest limit of every campaign at a size, and
  the standing controls' four hours became N=64's "96 T". A row merged over campaigns takes the value most of its
  graphs ran under, or says the range.
* **A study is started once in the sandbox before it is handed over.** 187 is the first study on other seeds than
  the record's, and it alone makes the verify campaign. That campaign was on no list of what the fleet may run
  (`modes.ZONE_PARTS`, `work_groups.ZONE_PARTS`, `zone_search.owned`), so on 968 the operator's 187 stood still
  after four laws with 1,464 runs queued and 16 workers idle. Every test passed: none took a run as a worker would
  while the dex was checked. A dry run of the reader is not a run of the study. `main.py run --study <N>` under the
  tree, two workers, the operator's dex in the folder's `import/`, shows in twenty minutes what the host shows
  (`docs/agent/ENVIRONMENT.md`, section 9); the paths a study takes that none before it took are listed first.
* **A letter added to one list is added to every list that reads it.** Part V was given a campaign (935) and never
  a mode, a tier or an owner; three lists of the focus's parts lived in three files. When a kind of campaign is
  made, grep for every place that names its siblings.
* **A prediction is read against what a real folder holds, not only against its wording.** P10 said "every chain
  this folder runs outside the dex's own campaign"; a real 187 has a second campaign on the record's seeds and the
  standing controls, in every folder since 542. The stalled bundle showed it in a minute; the criterion had been
  through three versions without it.
* **Run a criterion's reader on the study before it, before the criterion is committed.** 968's dry run of 187's
  reader on 186's last bundle changed two predictions that could not have told anything: P11 read the dex's edges,
  of which a study finds only about 55% again on the very same seeds, and P3's band (18 to 30, from 184) had already
  failed on 186 (33). A dry run costs a minute; a study judged on a prediction that cannot tell costs the study.
* **A finding is carried to every committed criterion that reads the same thing, the build it is found.** 958 found
  that a dex's mapped zone carries the edges of the study that first mapped it, and mended 186's P5; 187's P11,
  written at 957, went on reading those edges until 968.
* **Where two rows can answer one key, the first is not the answer.** `study_compare.rungs` takes the first reading
  a dex lists of a chain set; a dex can list a reading of a campaign's longer runs under its shorter runs' chains,
  and 8 of 3,197 readings between 186's own two dexes came out "apart" that were not. Compare with each, and say
  how many matched another than the first.
* **A sentence written into a criterion is checked against the data the same hour.** 968's first draft said 186 had
  judged thirteen zones' steps against a shorter reading of their centres; the dex's zones showed those laws are
  members, not what a step is judged against. It was out before the commit because the draft was read against the
  zones before it was pinned.
* **A file can be pinned by more than the freeze.** 964 edited a predictor its own test pins by hash; 965 moved the
  schema past `SHIPPED_SCHEMA_SHA256`. Before editing a file, grep the tests for its name.
* **What looks dead is read by another name first.** 966 set out to archive about fifty tools and found two plainly
  free; the depth worker's state was alive under the push. Say what was found, not what the plan counted on.
* **A number in the notes is measured, and a claim about a log is read from the log.** "About 1,300 lines out" was
  1,160; "the gate's slowest tests are listed" was not so (the log keeps a lane's output only when it fails).
* **After a release the tree holds the wheel's `build/` folder.** Remove it before running tests by hand:
  `tests/contract/test_the_operator_is_they.py` reads every tracked-looking text under the tree.
* **An archive does not carry what its pull request was corrected with.** 959 to 970 were made from 958's archive,
  without the page corrections and the lesson ("Look at the repository before writing what it holds") that 958's
  pull request gained on GitHub; so 970's pages again said builds waited that `main` already held, and none of the
  twelve was pushed until the operator asked. A session from an archive diffs its pages against `main` first, and
  each build goes up when its gate passes.

## From the session of 958

* **Read which dex a study read in before reading it against one.** 186's criterion names the record's dex 185 of the
  3rd; 186 read in the dex of the 4th at 07:55Z, 20 laws and 10 zones larger (`focus.json`, the register's
  `bundle`). The comparison is made with what the study ran, and says so.
* **A mode chosen by which files were given must still read what the criterion names.** With dex 185 given, P5
  compared every zone of two dexes, parked ones too, and then each mapped zone against edges the dex carries from
  the study that first mapped it (178 to 184): 32 of 71 "further than a step" that were never 185's. P5 names the
  zones 186 maps, so it reads those, against 185's own first.
* **A difference is reported with its cause, and the verdict left as the criterion says.** P2 "fails" on 149 starts;
  each has one of three causes and none is unexplained. Both are said; neither replaces the other.
* **Look at the repository before writing what it holds.** 958's pages said 938 to 958 were never pushed; `main`
  held 953 and the branches `build-935` to `build-953` stood on GitHub (`git ls-remote`, `gh api
  repos/Atyzze/GSD/pulls`). A handover says where the code is from what the remote shows that day.
* **A script of your own imports the installed tree.** In this sandbox `python3 -I` resolves the package to the
  release tree, not the clone being edited; a reading script puts the clone first on its path, a tool in `tools/`
  already does.

## From the session of 957

* **A wait is used, not sat out.** With 186 seven hours from its end, its newest bundle was read against 185's at
  once: P4 and P5 hold so far, so the hours went to the next build instead of to a reading that might have failed.
* **A record that cannot be replayed is read as recorded, not counted apart.** The comparison counted a refusal 185
  kept no inputs for as a decision apart; the criterion's own allowances (942's price) are read by the tool, not left
  to the reader.
* **Compare a count with the list it was counted from.** The grouping compared all unread laws with a stored list that
  left out the laws waiting on probes, so it wrote the same event every minute for as long as one waited.
* **A committed criterion is superseded, never edited**, even before its study runs: 187's second criterion is a new
  file, and the first stays as it was committed (`tests/unit/test_committed_readings_do_not_change.py`).

## From the session of 956

* **A frozen file is read, never edited, even for a pure function beside it.** Each start's block went first into
  `observability/two_chains.py`, which the science freeze holds; `tests/contract/test_science_freeze.py` refused it,
  and the block moved to a module of its own that reads the frozen one (`observability/rung_starts.py`).
* **A view is only as full as what writes its rows.** `rung_readings` (947) read per-start blocks no writer ever made,
  and its check passed on zero rows. A check over rows asks for at least one, and a new view is read on a real folder
  before the page that reads it is called done.
* **A campaign beside a study is kept out of the study's lists by what it is, not by a filter in each reader.** The
  campaign of the new starts carries its study under `study_design.beside`, so every list that steers the study,
  matched on `study_design.study`, never sees it; only the dex's readings ask for it by name.

## From the session of 955

* **Reproduce what the record ran, not only its seeds.** 186's read-in ran every law of dex 185 again on its seeds
  and read it on its first chain; 107 of the record's laws hold chains run again longer, and 8 of them read other
  words. A run meant to repeat a record repeats its lengths too (`dex_check.longer_owed`).
* **Match like with like before calling a reading apart.** Paired by their seeds and runs, 86 of 186's rung readings
  looked apart, some only in the folder they were read in; paired on the very same chains, 1,366 of 1,366 were the
  same. An identity field (the folder) is not a reading, and a comparison names what it paired.
* **A tool written before its data is run on the data before it is trusted.** `tools/study_compare.py` found no
  run of 186 in dex 186: the dex folds a run that repeats an earlier one into that row.

## From the session of 954

* **One number, one function.** The law page priced a seed's run from the two sizes below and, in the next column,
  the run plus a probe's price: "about 10 min" beside "13 min left". A time shown twice, or on two pages, is
  computed once and read by both (`push.seed_windows`, read by the law page and the Top page).
* **A chain of work that moves only when a page asks is as slow as the page's poll.** The study's landscape built
  one batch per request while Home backed off to one request in 4 s: 51.6 s for 13 fresh batches. Work that is
  wanted goes on by itself as each step ends (`Scope.batch_done`).
* **Time the empty case.** A fixed cost paid once a unit hides inside full units and shows when they are empty:
  every batch re-derived the calibration's control reference (1 s) with nothing to score against it.
* **No check sees text that runs into its neighbour.** A `white-space: nowrap` line in a table cell overflows
  visibly, which `tests/ui/layout_check.js` does not flag (it flags text cut off where overflow is hidden): campaign
  9's work line ran under the next column's words. Long notes in a narrow column wrap.

## From the session of 936

* **Choose a rule on one dex, judge it on another.** Three paper rules were tried on 184's dex and the best kept;
  its criterion was committed before it read one law 184 does not hold. A rule judged on the data it was chosen on
  is a description, not a prediction.
* **"Kept" is a word about shape, not about energy.** Half of 184's kept lattices are not minima: the law thins them
  to its degree and they still read as the lattice. A gate built on "no move lowers the energy" misses those and
  must say so.

## From the session of 935

* **Change one thing at a time, or the comparison names the wrong cause.** 184 searched again, on the same seeds, the
  edges 178, 181 and 182 had recorded, and found 4 of 20 where they were: the search's scheme had changed between
  them. Had 186 been read against those records, every moved edge would have been put on the seeds.
* **A check against a record runs on the record's own terms.** Moving every campaign to seeds 3 to 5 would have moved
  the dex's sample too, and every zone would have read "no chain to compare". The verification keeps the record's
  seeds in a campaign of its own; what is new runs beside it.
* **The read-first pages are a budget, spent by every build.** 934's first gate failed 1,170 bytes over it: a build
  that adds a paragraph there moves an older one to its one home. 1006's first gate failed 3,435 bytes over it: the
  newest notes are in the set, and they grew by their sandbox after the documents' tests had passed. The notes say
  what changed and what was found; the readings' detail goes where it is read, and the documents' tests run again
  after the last word of the notes.

## From the session of 934

* **Record how a thing was made beside what it made.** The dex held every chain's moves, edges and work, what a run
  again must reproduce, and not the policy, budget and multiplier it was run with: those lived in the folder's
  database alone, so no chain could be run again from the dex. Keep the how from the first run; rebuilding it later
  is guesswork that has to be checked.
* **A rebuild is checked by what it reproduces, and leaves alone what it cannot make.** 184's runs were made again
  from their studies' designs, and the reading to the bit is what says the rebuild was right; a campaign the design
  does not make is left without, never given the nearest guess, so a wrong rebuild can only read otherwise.
* **A conformance test reads data the code under test did not make.** The first test ran the engine to make its
  record and then compared the engine with it; it could not fail. Eight chains the fleet recorded for study 181 are
  the fixture that can.

## From the session of 933

* **Price a step before it is bought, and list what is refused.** The decision engine priced a rung's first chunk;
  the push and the zone search did not, so a seed could pass its budget inside a chunk nobody priced. One function,
  the engine's own, now prices all three, and every refusal is listed with its price for the operator to read.
* **A refusal must not leave a waiter behind.** A size refused on the zone search was first queued as nothing and
  waited for as if it ran; the point is read without it, and bought again it stays refused.

## From the session of 932

* **A number that orders and a number that names are two numbers.** The zones' numbers were their places in the
  search's order, so a name changed whenever the order did. Keep the order as a rank beside a name given once.
* **Count a page's numbers against the data before writing the page.** 184's dex has 111 zones, 103 in 46 classes and
  8 in none; the Top page was checked against that before it was drawn.

## From the session of 931

* **A fallback written for one path is a stall on the next.** The search read a centre from the dex's campaign or
  from the record; a centre read again in the edges' campaign had neither and waited for its wait to be given up.
  No study had reached it, because only another host's dex made such a run. When a new path joins an old one, walk
  every reader of the state it changes.
* **A check that runs once, before the classes move, checks the classes before they moved.** The second size draws
  new zones; a sample taken before it leaves them unread.

## From the session of 930

* **A scroll set back after a redraw lands on the page as it is then, not as it will be.** The law page cleared
  its root, drew what it had, set the scroll and only then received its chains: the page was short at that moment,
  so the scroll fell. Draw off the page, wait for every read, then patch: nothing to put back.
* **Ask what changed before drawing anything.** A revision on every answer made the ten minutes of an open law page
  150 asks and 2 draws; without it every tick is a draw, and every draw a chance to lose a fold or a hover.
* **A closure that holds its element breaks when the element is kept and its twin is thrown away.** A patcher that
  keeps old nodes keeps their handlers: a handler must read its data where it is kept (`LAW_NOW`), or its element
  must be replaced whole when its markup changes.

## From the session of 929

* **A number on a page is read against the limit it was held to, not the one printed beside it.** The ladder drew
  1.72 T against the size's 1.6 T and the first answer to the operator called it an overrun through the first
  chunk; the design gives a longer chain twice the budget, so that seed used 1.72 T of 3.2 T. Read the seed's own
  record (`rung_terminal.work.budget`) before saying a limit was passed, and take the claim back at once when it was.
* **Two counts of one thing on one page will disagree, and the reader cannot tell which.** "3 of 23", "1 of 21" and
  "searching zone 22" were each right by their own count. One ledger, every line reading it, every word saying
  whether it counts laws or zones.
* **A premise of a criterion is a claim to measure before the study starts.** 927 wrote that a dex of 916 holds no
  readings; `register.mode_for` read the dex and took it as recorded, so P1 could not hold. Run the mode the folder
  will take on the dex it will be given, before the criterion is committed.
* **A verifier with nothing to compare must not report agreement.** The zone search noted a recorded centre by its
  print alone and the page said "within the probes' tolerances" where its chains, never compared, were the same to
  the bit; say what was compared, and compare the chains when they are there.

## From the session of 927

* **When a loop stops, look first for the stamp a finished pass writes.** Study 183's bundle looked like a search
  waiting on one reading. Two times every finished step writes (`zone_first.at`, `waits.at`) stood four hours
  behind the bundle while another tick's events went on: the step was not finishing at all. That one comparison
  turns "what is it waiting for" into "what raises", and a wait's deadline that lives inside the failing step
  cannot fire.
* **A fallback nobody has run since the method changed is the next failure.** After the last zone the focus went
  back to "the best free scoring law", the method from before zones, on a state no test had given it. The test
  that ran zones one after another broke out of its loop the moment the last zone was recorded, and its made-up
  study had no scoring law. Run every loop one pass past its end, on a state as full as the host's.
* **The end of a phase is a state, not the absence of work.** "No zone left" was read off three other things being
  empty, in the same pass that also chose what came next, so one could fail and take the other with it. A phase
  that ends is saved as ended before anything is chosen in its place.
* **One exception must not own a pass that does six things.** The step moved every search, chose the next, kept
  the pages' lists and gave up waits, all or nothing. Each part now fails alone, is put back, and says the last
  line of the tree it went through. A failure a page shows and a bundle does not is a failure found a day late:
  what a bundle copies must include the flags beside the state.
* **Two copies of one rule drift, and a claim and a stop that disagree are a loop.** The claim had learned a
  pushed law's limit from the plan; the stop still held the old constant. Nothing rested a stopped seed before
  it was claimed again, so a third of the push's compute went to attempts interrupted while they were still
  rebuilding. Put the rule in one function, and test the two callers against each other at every size.
* **A thing the folder cannot do is a state too.** One law of the dex held a term the design leaves out. It was
  "not read yet" for ever, kept the zoning from ever saying done, and was the one law left to choose. What cannot
  run is said so at the start, with the engine's own reason, and offered to nothing.
* **Measure before promising a change to how work is ordered.** The first report to the operator said idle
  workers would be given small blind runs. The bundle's own core-hours showed the fleet full until the stall,
  every idle hour the stall's. It also said the dex would be read in as recorded, before anyone had read whether
  that dex records anything to carry: it does not. Both were corrected within the hour; both cost nothing to
  check first.
* **Replay the host's build, not the tree's.** `git archive` of the commit the host runs, the bundle's chains
  standing in for the database, a stand-in repository that raises on anything not given to it: the step ran to
  the same central law the host had committed, which is how the replay was known to be faithful.

## From the session of 926

* **Try a harness at the length it will run, not at two sweeps.** 923's first lesson was written two builds ago:
  make every ending happen once, small. Every pair was tried for two sweeps and passed; at 250 one law's damaged
  lattice filled without end and the pass was stopped a third of the way in. A sample at the full length would
  have shown it in a minute.
* **"As a job calls it" means its cap and its budget too.** The criterion promised the engine called as a job
  calls it and the harness called it bare. The fleet never runs a chain without a cap of mean degree and a
  budget of work; a harness that does can meet a chain the fleet never would.
* **Change the order of a plan when what a build stands on is unproven, and say so first.** The keepers'
  screen was approved as the build after the push's remainder. The remainder stands on 925, which has run on no
  host; the screen stands on nothing unproven. It went first and its notes open with that.
* **A word in a dex is a reading, not a mechanism.** "Keeps" was read as "holds". Run against a damage it
  means "does not leave what is perfect": 134 of 175 untouched when whole, 161 of 175 spreading or collapsing
  when not.

## From the session of 925

* **Read every bound a number meets before promising it on a page.** The push's table priced a size against the
  host's reach and said it fit; the worker stops every seed at a quarter of the host, a different bound in a
  different file, and no page said so. The fault was found only because this build had to say where a push
  breaks. Before a page says "fits", follow the seed from its queue to its stop.
* **Pass a new argument only when it is on.** Admission's helpers are stood in for by a dozen tests with their
  old signatures. Calling them with the new keyword always broke three; calling them with it only while the
  override is on leaves every old call the call it was, which is also the claim the notes make.
* **A build is the part of its plan that is whole, again.** The plan had the room, the reserves, the refusal, a
  size between rungs, a seed read at once and a zone verified from the ground up. The first three are one
  thing and went out; the notes say first what of the acceptance is not met.

## From the session of 924

* **Set a band from the smallest move the mechanism has, not from the trials' largest number.** D1 allowed a
  whole torus 2 differing edges at 1,024 because the trials showed none or one. The smallest move that keeps
  every degree is a swap, which moves four edges at once, and 923's own page describes it. Two seeds of five were
  caught mid-swap and the prediction fails on a torus the law kept.
* **A prediction's reference is the thing itself, at the size it is asked.** D8 took a whole torus's end for the
  plain torus within 1 of its half-volume radius. A trial at 4,096 had shown one extra edge move the radius by
  0.75, and the band was widened to 1 without asking what one edge does at 16,384: 2.2.
* **What a table lists is decided before the runs too.** "What is mended" listed the start with every edge
  rewired as ending nearer, a handful of its edges being the torus's by chance. It was mended after the runs and
  the notes say so; a table that can only say something true by its construction needs no such note.
* **Commit, then run, held this time**, and the first two lessons of 923 with it: the harness's endings were
  made to happen small and both engines were held to one reading before the criterion's seeds were spent.

## From the session of 923

* **Make every ending a harness can have happen once, small, before a criterion's seeds are spent on it.** The
  planted control was tried at 64 on other seeds, where no run comes near the budget. The first run that reached
  it, at 1,024, read a finished run's keys from a stopped one and took the pool down; the mended harness then
  counted a stopped run's moves wrongly. Two passes of two cores went on bookkeeping. A budget of a few steps at
  64 shows the stop in a second, and is now a test.
* **Read what a run did from the run's own record.** The moves of a stopped run were first made up from the
  step's start and the stop's count. The chain's block held them exactly, and more that was not being asked: the
  last move that lowered the energy, which is the move the graph came whole, and which proposal put each edge in,
  which is the finding.
* **What a budget counts is read where it is spent.** A seed's budget is shared by its two chains
  (`chains.run_chains`); the harness first set the chain from empty alone against it and said 2.3% where 4.6% was
  spent, and a recovery at 1,024 that seemed to have room has none.
* **Commit a criterion, then start its runs.** The file was written before the first run and committed a minute
  after it began. The notes say so; the order costs nothing to get right.
* **Read the clock before reasoning about a wait.** The sandbox moves only while a call is open: runs thought to
  be forty minutes in were fourteen, and a plan to restart them was made on the wrong number.
* **Say what a control's target lets it mean before reading its result.** A labelled target costs a lottery over
  pairs by construction: passing it does not say a law can make a geometry, failing it would not have said it
  cannot. The judged page carries that under its tables.

## From the session of 920

* **A build is the part of its plan that is whole.** 920's plan held the push followed on the law page and the
  page's four tabs. The first was a day's pain of the operator's and stands alone; the second reroutes every
  section of a page of two thousand lines. The first went out as 920 with the second named as 921, the numbers
  after it moved by one in the same pull request, and the notes say so first.
* **Draw only the states the data holds.** The operator asked for a colour for freezing; the database has no
  state between running and stored. The page draws what it can tell (a run taking up its saved state) and the
  notes say what it cannot.

## From the session of 919

One build of pages, made the hour 918 was merged (2026-12-01). Each with its case:

* **A phase that takes longest must not look smallest.** The Dex page gave the two-hour check a bar across the
  screen and the sixteen-hour zoning a strip an inch wide. A page's proportions are a claim about the work; draw
  each phase as wide as its time.
* **Two clocks are two units.** The record holds a chain's seconds, the page counts a seed's wall time, and at
  N=64 they differ forty times (a seed there is all start-up). An estimate made from one for the other needs the
  ratio measured where it is used, size by size, and says so until it has it.
* **Split a page's text by its first match and the rest is not the row.** A check that cut the work list at a
  law's label read the link's own title, not its cells; search the whole table for what one row must hold.

## From the session of 918

One build on study 183's first bundle (2026-12-01). What went wrong or nearly did, each with its case:

* **A reading is taken when everything it is made of has ended.** The check judged a law when its simulations were
  done and the grouping read it in the same pass, while the probes of its last seeds were still queued; the
  reading was a mean over the seeds read so far and was never taken again. 49 laws of study 183 then "read
  otherwise" on chains the same to the bit, and at least 10 were classed from one seed of three. The zone search
  had waited on the analysis queue since 910 (`run_whole`); the check did not. When a step waits for a thing to be
  whole, grep for every other reader of the same thing.
* **A number that cannot differ, and does, is a fault to find before anything is built on it.** The probes are
  seeded by the seed, the size and the start; the same graph reads the same. The page had said "49 read otherwise
  than the dex recorded" since 909 and it was read as a property of the laws.
* **A count from a reconstruction is not said of the reading.** The first test of the cause rebuilt each law's
  reading from report 28's means and found 90 laws differing; 39 of those were the rebuild's own (the report holds
  a probe's mean where the reading says nothing, a probe read on half the seeds or fewer). What held was what
  needed no rebuild: a number with no standard error has one seed behind it.
* **A list sent mid-build is answered at once, each point with its build.** The operator sent eight points while
  918 was half made. Two had their cause in a minute's reading of the code (the two empty cells of the fleet
  ladder; the seed a design draws); one changed the build (one bar, not two); the rest took a build number.
* **A sandbox on another CPU reads the table's last digit otherwise.** The bundled OpenBLAS picks its kernel by
  the CPU; on a Sapphire Rapids Xeon one cell's standard error differs from the host's in the 16th digit and
  `tests/unit/test_the_d_s_margins_are_measured.py` fails on the untouched tree. `OPENBLAS_CORETYPE=SkylakeX` in
  the prefix file gives the host's digits (`docs/agent/ENVIRONMENT.md`, section 9). It is also why the register
  compares a chain to the bit and a probe's reading within its tolerance.
* **Run the contracts before the pages are written, not after.** The check made once only first set a held
  law's state itself and set it back to run it again; `tests/contract/test_one_decision_mechanism.py` allows three
  callers to move a law's state and refused both, an hour of pages later. The mend was the better design: a held
  law stays held, and a reading of it is bought whole where a zone's steps are bought. A contract test is read
  with the plan, and run with the first code.
* **Carrying a record carries its faults.** Taken as recorded, dex 183's ten readings of one seed would have been
  ten classes of the new study. What marks a partial reading in the record itself (no standard error on any
  number) decides whether it is taken; what cannot be told from the record is said as a limit.
* **Say which input a number came from.** "103 zones" was the register of dex 183 made with its folder's grouping;
  the tool on the file alone prints 244, and a folder carrying it on, 98. Each is right of its own input, and a
  page that gives one says which.
* **A default taken on an open question is not a licence to build on it.** Study 184 was designed in 918 on the
  recommendation while the question stood; the answer was to wait for 183's last data, and its design, criterion,
  reader and tests came out again. Taking a default is for what the build needs to go on; a study is theirs to ask for.
* **Run the lane on the untouched tree before the first change**, alone: it found the cell above and one timeout
  that was only the load of a bundle read beside it.
* **The digest the plan page carried until 917**, kept here whole. Twice a thing was said of the code before the code
  was read. A turn was ended on a request to go on. Print a key's or a diff's size before its value; grep code files
  only. Wait inside a call: the sandbox runs only while a call is open, a detached lane included. Grep for every reader
  of what a step removes. A file created as root in the tree or under `/dev/shm/gsd-claude` stops the PostgreSQL lane
  run as `claude`; `chown -R claude:claude` both before a lane. Edit in a clone while a lane runs in the tree. A page's
  test goes through the path the page reads. The code carries no docstring either, a test included, and every `zip` says
  `strict=` (821 and 828 each failed their release lane on one). Make each build's changes on the
  tree it delivers. 806: a clock hides in more places than the engine: grep for every reader of time, and for every
  rule that reads what is in flight. 807: a confirmation must do work. 809: the fast lane runs in one process; when it
  touches most of the tree the full lane is faster on two cores. 884: `tools/package_release.py` leaves out a file git
  does not track (its log says "left out"): `git add` a new file before the release. The PostgreSQL lane runs only as
  `claude` (`runuser -u claude -- bash -c 'source /home/claude/prefix.sh && ...'`); as root it is skipped. The operator
  is "they" in every tracked text (`tests/contract/test_the_operator_is_they.py`), and no code or test line carries a
  rule with its author and date.
* **Read the standing decisions on a page before changing it** (839, 840). 839 planned a mouse-over on the fleet ladder's cells before reading 787's rule (headers only): read the standing
  decisions on a page before changing it. 840's plan named `stop_at_move`, which the engines no longer have: a name
  in a plan is checked against the code. 840's notes said no top scorer had a cut seed, read from an earlier score;
  841's replay of the whole design found 7 scoring laws a stopping cut gate would lose: a gate is replayed on a
  bundle's decisions under the whole design (`tools/design_on_a_bundle.py`) before it is called safe.

## From the session of 917

A build of pages, made while study 183 ran its first hour.

1. **Hand over what was not found as plainly as what was.** Three things were looked for and not found (a wait's
   cause, three plots' missing points, one seed against three). Each is named where the next context will meet
   it, with what was ruled out, so it is not found missing a second time.
2. **Write the next builds with their acceptance, not their titles.** "The dex's new form" is a title; "a dex
   written and read back with each reading's size and whether it was run here" can be met or missed.
3. **An answer given once belongs in the pages.** What the degree cap does, what a cut is, which size to search
   at: each cost a reading of the code. The handover lists them so the next context does not pay again.

## From the session of 916

One build on the plan and on what the operator saw on their pages that afternoon (2026-11-29), the third of four.

1. **A release run is half an hour: run every test near the change first.** 915's first gate failed on two lint
   findings and one fixture, each a second's work to find with the tests beside the files touched. The neighbours
   by name (`-k`) take a minute.
2. **A name given before a thing exists goes stale.** A central law was named by its hex when made and by its G
   code once run; four places kept the first name. A label that can improve is looked up again, not stored.
3. **Work the controller cannot afford in one pass is done a second at a time.** The paper's word for 250 laws is
   twelve minutes of one core; inside a focus step it would have held every search. A budget a pass and a flag of
   what is read made it an hour in the background.
4. **A rule the tests encode may be the rule that changed.** Four push tests failed because a law pushed by hand
   now goes first; they were right about the old rule. Read a failing test for what it asserts before mending it.

5. **Read a study's own data for what it assumed before designing the next.** 182 classed laws at 4,096 and no one
   had asked how often that class is the class one size up: 24% on the laws it read at both. One script over a
   bundle (every law's start states by size) changed the design more than any idea did.
6. **A wait needs a name and an end where it is made.** A search waited 32 hours on a reading whose runs had all
   ended; the page said "probes are being read" and the bundle carried no queue to say which. The cause is still
   not found. A wait that cannot say what it waits on cannot be mended from outside.
7. **Say what a build will not make before it is released, not after.** The design put to the operator promised
   six campaigns, a dex verified once and the dex's new form. Reading the code showed a search needs its centre's
   own runs, and the rest was a build of its own. It is in the notes under "What it does not do" and told to them.
8. **A count on a page must know the states that end it.** "42 of 48" could never reach 48: five zones were settled
   on paper or passed over, and the count called them waiting.

## From the session of 915

One build on two bundles replayed with no run (2026-11-29), the second of four made in one go.

1. **Compare two things with each other, not each with a line.** 913's judge gave each start a word by a threshold
   and called two laws different where the words differed: a start 0.016 past the line made an edge. Asking instead
   whether the two laws' numbers are apart by more than their seeds account for found none of those edges and kept
   the real ones. A threshold is for naming; a difference is for judging.
2. **The plainer forecaster told more.** Carrying each number on along its trend in log N was the planned forecast;
   on both bundles "the state stays" told more starts at every size. Both stayed as named parts and the table says
   which is in force; a plan's guess goes into the registry beside its rival, not into the loop.
3. **A registry earns its keep at the first comparison.** With the judges, readers and scores as named parts the
   replay of a bundle under five schemes was one loop, and the thinned tesseract's two rules one word apart.
4. **A key read by the wrong name fails silently on a page.** 914's law page asked a law's conditions for `at_n`;
   they carry `n`, and the line was simply shorter. A page's test should assert the line that carries each field.

## From the session of 914

One build on study 182's first bundle, 19 minutes after its check (2026-11-29), the first of four made in one go.

1. **A loop's idle time is in its waits, and a bundle's timestamps say which.** 182's first zone used 54% of its
   core-hours. Its events, laid in a row, showed two waits of a minute where nothing was run, each stage buying
   only after the one before was read, and a quarter hour of nine long runs with nothing beside them. None of it was
   the scheduler. Read a search's `put_utc` and `read_utc` and the events before changing how work is shared out.
2. **A fallback takes what the main path has not finished.** With a search aside and no zone left to begin, the
   ring method took a law of the zone still being read, and the rule chose one of its members as the next centre.
   Anything a state "in between" holds has to be named to every chooser (`dex_check.searched`, `focus._chosen`).
3. **A test whose readings come at once never sees a wait.** The stepping test read every run the moment it was
   bought, so a search could not be caught stepping aside; holding the 16,384 readings back for a few steps showed
   both faults above.
4. **A summary of what someone said is not their words.** What the operator said aloud over 182's pages reached this
   build as another model's summary; the notes say so and quote only what they typed.

## From the session of 913

One build on study 181's bundle and the handover written on it (2026-11-29). What went wrong on the way, each with
its case:

* **A number that sorts cases is read against the cluster it cuts.** The handover called a lattice kept when the
  middle of its probes sat within a quarter of its whole dimension. The 29 thinned tesseracts of the laws of 27 read
  4.15 to 4.5: that rule put 19 one side and 10 the other, one behaviour in two classes. Against what the
  calibration table reads on an untouched tesseract of that size all 29 are 0.40 or more away, one side.
  Before a threshold is set, list the cases within a step of it; if they are one cluster, the number is in the
  wrong place or on the wrong quantity.
* **A judge is no finer than its data holds.** The first judge of 913 compared what was done to a start as well as
  what it reads (thinned against rewired at 5% of degree, breaking at a giant piece of 0.9). Replayed on 181's
  edges, 13 of 40 held at 16,384: the words flip with N. The judged word became the state alone (full, empty, kept,
  a line, another, dark), and of the 14 edges it finds 12 hold. Replay a new judge on the last bundle's steps and
  edges before any study runs under it.
* **A count from a scratch script is read again by the module before it is built on.** The handover's 165 keepers,
  41 classes and 29 zones became 139, 47 and 42 under the rule it had itself asked for; study 182's bands are the
  module's (`tools/conditions_reading.py`), with the handover's beside and why they differ.
* **What one step of a pass writes, the next must read in that order.** Since 910 the check chose the first zone in
  the pass before the dex was grouped; harmless while grouping only ordered zones, wrong once it parks them (the
  last laws judged would not have been classed). Found reading the controller's pass, held by an integration test.
* **Taking a path away sends its traffic to the fallback.** With the keepers out of the zone choice, the focus
  "takes the best free scoring law as before" and drew rings around a keeper of 27. The test that asked for the
  focus at rest after the last zone found it; the ring method now takes no law the dex's zones hold.

## From the session of 908 to 912

Five builds in one evening on the operator's bundles of studies 179 and 180 (2026-11-28). What went wrong, each with
its case:

* **A prediction is written with its reader.** Study 181's P3, a step read a median of three minutes after it is
  bought, could not be read from any bundle: 910's steps kept no time, and its search's campaign makes no decisions
  to time them by (found at 911, an hour after 181 started). Before a criterion is committed, write the function that
  reads each prediction from a bundle's files and run it on the newest bundle there is; a prediction it cannot read
  is not one. 182's criterion says so in its `read_on`; `study_181_reading.py` was such a reader (last in GSD1097).
* **A claim about a study that is running is read from its data first.** 910's notes and its delivery said study
  180's confirmation would stand for hours as 179's had. The cause found for 179 was real (its confirmation ran as
  leftovers behind 908's pass) but 909 had removed that pass, and in the zone search the blind draw does not run:
  180's confirmation was 102 of 135 runs done in five minutes. A mechanism read from the code says what can happen;
  only the bundle says what did. Say "can", and what would show it.
* **The whole unit lane before the gate.** 911's second column on the Dex page passed its own checks and the page's
  smoke, and made the table 364 px too wide at 1,024 px: only `tests/unit/test_layout_check.py` draws the pages in a
  browser at the widths they are read. The targeted tests are for the minutes while writing; the whole of
  `tests/unit` and `tests/contract` (16 minutes) is run before every gate (27).
* **A clone lacks what git ignores.** `tools/outputs_of_a_law.py --write` in a fresh clone of 909 read 25 outputs
  differently from the tree: the clone had no `calibration/probe_calibration.json`. Copy the table in before writing a
  record; a record's size that differs from the last build's is the tell.
* **A page that redraws must remember what the reader opened.** 909's list of "laws alone" folded back within a second
  of being opened: the page is drawn again on every event, and that `details` kept no state where its neighbours did
  (180). Every `details` a page draws again has its open state read before the redraw; the smoke draws it twice.
* **What a label says must be what runs.** "now on: the blind draw" stood on the Dex page for 95 minutes while the
  fleet, in the zone search, ran none of its 591 queued runs: the order line was computed from the queues and knew
  nothing of the mode (180). A line that names the work in hand is computed from what may run, not from what waits.
* **An older rule outlives its reason quietly.** Every zone's centre ran on six seeds to 16,384 before its search
  began, on a rule of 2026-11-25 for the ring method, while the search read its centre itself on three; the operator
  saw the idle fleet before any page said why (180). When a new loop replaces an old one, list what the old one still
  does on every law and ask of each whether the new one reads it.
* **The dex is read before it is mapped.** Three builds (908 to 910) built scoring, fingerprints and a search on the
  dex's 230 laws before anyone asked what they were; a reader of an hour (`tools/dex_patterns.py`) showed that all
  their light above d 1 is a lattice a law left standing. Describe the data a loop will run on, by its plainest
  pattern, before optimising the loop.
* **The operator's words are quoted from the message.** A summary of an earlier turn carries their words with gaps; a
  quotation is copied only where the words are contiguous in what the context holds, and a gap is written `[...]`.

## Environments and sandboxes

The recipes are `docs/agent/ENVIRONMENT.md`.

* Try the bring-up before calling a lane impossible: one so recorded needed only host binaries for a blocked registry.
* Detach anything long and wait inside a call, never polling in quick succession: a background job dies with its call.
* The engine needs Python 3.12 and a current Rust; match `uv.lock` before comparing numbers (pip resolves older numpy
  and scipy, and a borderline fit is where it bites).
* A test that skips without host state never ran there: run the instrument tests where the table is.
* A script that starts the calibration's workers carries `if __name__ == "__main__":`; without it each worker runs the
  script again and the pool breaks (766).
* A keypress is rehearsed on a terminal that answers it: a script started detached hands "ignore Ctrl-C" down to all it
  runs, so the first rehearsal of 767's command ran on through its Ctrl-C with no word of why. On a pseudo-terminal,
  the default is put back before the command starts (`docs/agent/ENVIRONMENT.md`, section 9).
* The sandbox's tests stop at about 65,536 nodes (the operator, 2026-11-12 22:01): a million nodes is the host's. The
  suite's admission cannot place a million-node cell in the sandbox's 7.8 GiB at all (767: one priced 8.7 GiB from its
  family's smaller cells).
* Read a file's outline before the file (`grep -n "^def "`, `sed -n` a range): 771 printed four whole test files, 30
  KB, to read ten lines of each.
* Grep code, not committed readings: a version number grepped across every `.json` printed 846 KB of a reading whose
  digits held it (782); name the files a pin lives in, or add `--include=*.py` and `| head`.
* Read the gate's exit from the gate, not from `tail` (append `EXIT $?` to the log); stop a run by the PID it wrote
  (`pkill -f` can match its own shell); after an interrupted lane, check `pgrep -x btop`.
* The bundled PostgreSQL refuses root ("refusing root execution"): where the shell is root, the gate and every
  database test run as the folder's own user with the prefix file (`runuser -u <user> -- bash -c '. <prefix>; ...'`).
  Run as root they skip as "folder-local PostgreSQL is unavailable", which `GSD_REQUIRE_NATIVE_POSTGRES_TESTS=1`
  turns into a failure (900).

## Releases

* A page build fails on one word: `tests/contract/test_the_operator_is_they.py` reads every page for a gendered pronoun,
  of anyone, a reader the operator quotes included (856's ROADMAP failed its gate on one).
* A change to what the landscape carries moves its inputs' contract (`landscape_inputs.CONTRACT`), or a finished
  campaign, whose tables no longer move, keeps the landscape it had (859); a flag the landscape reads goes into
  `WATCHED_FLAGS`, or an idle folder's landscape never sees it move (857).
* The fast lane is not fast for a build that spends a number: `BUILD_NUMBER`, `pyproject.toml` and `uv.lock` count
  as changed, so it takes nearly every test file (456 at 855, with the PostgreSQL slices). Time it as the full lane.
* Two contexts on one repository spend the same number: whoever's pull request is merged second renumbers and runs
  the gate again (`CLAUDE.md`, 855).
* Only `package_release.py` makes an archive; write the notes for the number it assigns.
* The release spends the number itself: a build is made with `BUILD_NUMBER` at the last release. Set by hand to the
  new number, 900's first gate ran as 901 and failed on its own pages, 25 minutes spent.
* A test never quotes the operator either: who decided a rule and when lives in `docs/HISTORY.md` and the notes, and
  `tests/contract/test_the_operator_s_words_live_in_the_documents.py` reads every test's strings (900's first gate
  failed on one assertion's message).
* A page fixed after the gate, when `main` moved under its pull request (900, 901), moves
  `tests/fixtures/build_files.json`: write it again (`tools/test_suite.write_build_files`) and run the page tests.
  The archive is the gate's tree; the pull request adds the page commit and its description says so.
* A build made on an open pull request is opened against `main` and says to merge the one under it first; until then
  its diff shows both (899 on 898).
* A killed release is recovered by the next run's journal, never by editing `BUILD_NUMBER`.
* The first PostgreSQL bootstrap after a sandbox idles fails every lane started together, so the lanes warm it alone
  first (`tools/test_suite.warm_postgres`, one integration test, twice at most; 738). Before 738 it was a step by hand.
* A patch is not a delivery: it passes no gate and carries no number. When the gate will not run, fix what stops it.

## Host state

* With a simulation on every hardware thread the API waits for CPU and Home goes stale (2026-11-24 18:26: 32 of 32
  slots, the round trip 463 s, the status route answering 503). A faster refresh asks more of the process that is
  starved; CPUs kept for the system free it (856's Workload panel).
* One key over every probe makes every probe change a full recalibration (the table's 2,584 cells, 7 h 10 min on 31
  workers): a reading is keyed by the code that made it, by group, and filed once (`calibration/ledger.py`, 855).
* The clean start is three paths, together, or a folder locks itself out of its database and the next move destroys a
  campaign.
* The calibration table and the compiler are host state: an orphaned table is an invisible recompute; rustup's
  toolchain is the project's own, since a host package can break and show only in a new folder.
* A tree reads nothing outside itself (`tests/unit/test_a_tree_reads_nothing_outside_itself.py`): check a path rule
  against the operator's paths, not the sandbox's.
* A derived file says what it came from (`tests/unit/test_derived_files_say_what_they_came_from.py`).
* `schema.sql` is applied once and checksummed whole: no in-place upgrade; a new campaign status strands every
  database.
* Know a process, or a study, by what it holds or stamped (`GSD_CHILD_KIND`, `GSD_PROJECT_ROOT`;
  `operations/study_record.py`), never by a path or a name match; name it by `/proc/<pid>/exe` before explaining it
  (the bundled database runs as `gsd-postgres`).

## Where defects cluster

* Paint paths: execute the renderer and assert what it draws; a render test that renders nothing, or a source-text
  assertion, covers nothing.
* SQL only the database rejects: test a repository method on a live database, a per-tick query at the operator's scale
  (`tests/integration/test_overview_scales_postgres.py`).
* Fields nobody writes or reads: a key storage never held reads as nulls that look like nothing to say.
* A clean-up's rule knows every campaign that buys past its spec: a start read the N-push's probes beyond its copied
  spec's 8 seeds as a crash's leftovers and cancelled 8 of G73's 16 at 262,144 (897).
* Bought is not grown: the fleet ladder counted a seed bought as a graph grown, so 1,048,576 read 64 with none
  finished, and a seed's rough time divided by 3 seeds where 16 had run (898).
* A lever built at both ends works once it runs through the middle
  (`tests/unit/test_the_given_chain_starts_at_the_answer.py`).
* One idea, one name, one function, one rate, one number in one place: fold a second mechanism into the first with a
  knob (`decisions/gates.py`); check a new name against those in use.
* An action reported as done must have done it: a recorded decision carries the count of what it changed.
* A value something sets while a study runs has one reader function, and every page and report takes it (798): 796
  made the windows live for the decider and job creation, and nine readers kept building the policy from the design,
  showing the priors while the seeds ran on the live windows. When a value
  becomes live, grep every reader of the old one in the same build, and test them all against a moved value.
* An order a mapping got from its evidence is no order: what is stored comes back with its keys sorted, so a reason
  joined in arrival order does not replay; name things in a declared order (745, `starts_rule.in_start_order`).
* A hook outside its function runs once, an edit in the wrong block moves an event: anchor on a block's end, read it.
* A limit is checked on its own stride, sized by time, where nothing else happens; bound the work, not only the loop.
* Waiting by design is not stuck: count held beside stranded (`held_sql`), and set-aside work as waiting, or a short
  backoff reads as an empty queue.
* Bound the rows a pass is for, after the filter that decides relevance, not the first rows.
* A resume must reach the work where it stands, not only at boundaries.
* Read no history under a lock and put no minutes-long work between two readings of the clock: work the lock does not
  protect times out the claims behind it (`tests/integration/test_claim_lock_postgres.py`).
* A sweep that retries its head never reaches its tail: walk a cursor.
* A rule change and its `RULES_REVISION` go in one commit.
* A guard is as wide as the predicate, not the case behind it; a gate never run on the README's host is untested
  there.
* Assert the rule true now: a negative ratchet goes the second time its subject changes, named in the notes.
* Delete a compatibility shim with the rename it covered, and test producer and consumer by name.
* A renaming is held by what the code puts out, not by its diff: two names folded into one overwrote a field of the
  same record with every test green, and only the outputs of the build before, read through the map of names, showed
  it (756, `tools/outputs_of_a_law.py --against`). A word with several senses is renamed by the list of its uses,
  never by the word. A name can be part of a draw or a key of a committed file: the let-through hashes its gate's name
  and the committed salt ledger is keyed by it, so a renamed gate would have let other laws through and lost its record
  (773). Read what a name feeds before renaming it.
* Every check runs in the lane (`tests/scientific/test_instrument_reads_known_objects.py`); a check removed is named
  in the notes; a tool's tests run the tool, its `main` included.
* An argument list is a contract: run the subprocess both ways and count the bytes; seed a config from the user's own.
* Number or drawing? Test for absence before coercing (`+null` and `+''` are 0), run the formatter in the test, and
  make a collector ask the thing it names.
* Do not score a thing whose answer is known, or read a calibration table as a prediction (the operator: "the scoring
  mechanism is meant to surface interesting cases within a unknown group of graphs"; "the atlas just says how our
  probes behave on known objects").
* A criterion that fires where its premise fails generates findings, and a threshold is a measurement or a comment
  (`fit_ds`'s AICc margin is set from null families, `tools/calibrate_margins.py`).
* A report describes the arithmetic it publishes: a replaced contract's prose is part of the replacement.
* A list of files typed by hand beside a closure goes stale. At 758 the instrument's fingerprint named five files and
  lacked the box-covering probe, so a change to it would have left the committed response looking current; three tests
  each typed the calibration key's files again. Derive the list, or hold it by one test that says why each file is in
  it.

## Evidence

* Say where a number was measured before saying what it shows: 856's context credited SMT's gain to the work
  unit's fit, which is 288 seeds of the sandbox and never read SMT; the gain was measured by running 173 on 16, 23 and
  32 slots (843), and the operator decided by it (2026-11-22 15:38).
* A probe that reads the spectrum alone cannot see where the eigenvectors sit (855): `d_s` reads the Sierpinski
  gasket and a uniform random tree as 1.37 and 1.29, and a quantum walk does not spread on either (its return
  exponent 0.00 to 0.03), while the two agree on the ring and the square torus. A space that diffuses need not carry
  a wave.
* Starts that agree on d and the mean degree are not yet one state (2026-11-24, H31 at 4,096, seed 1, its own 63
  sweeps): from empty and from the cubic torus the mean degree is 22.4 and 22.7, but the triangles a node 6.5 and
  12.6 and the squares a node 50 and 142, the cubic start still remembered. Both are within four steps of the whole
  graph, as a random graph of the same degrees is (balls of 24, 450, 3,701 against 24, 480, 3,800), and a quantum
  walk reads them as it reads that random graph. Compare a law's state with a degree-matched random graph before
  reading a dimension in it.
* Ask for a bundle, never a query: look in `tools/` for a collector; write one, naming its command, only for live
  processes a quiet report cannot see.
* Find the code that writes a log line's exact text before naming its statement.
* A log where the failure is cannot describe it: console lines go to the folder's disk; a failed write is only
  counted.
* A reading to be compared later is code, its output kept in `docs/readings/`: a comparison needs the same arithmetic
  twice, and a determinism is known only once a rerun is compared.
* Two trees' outputs are held to each other value for value; a comparer that renames one side only shows a name both
  keep as moved (774: sixteen certificate failures in report 23, which neither tree had changed).
* A handover is evidence, not instruction: check the build number and what launches the process; read it cold first.
* A promise about the next bundle is checked in a bundle the tree can read, or its field is added in the same build.
* Every build that reads data or states a claim has a second reader before the gate, an agent that did not write it; a
  claim about one law is checked against every reading of it, its marks included.
* Do not state a reason that was not computed: name a stop by its own record's numbers (in the bundle first); a cause
  read from the one code path that could produce it is "the signature of" until the row's own error says.
* The supervisor's log is part of a bundle's reading (`tools/fleet_reading.py`), so rates are per hour the fleet ran.
* A verdict has three answers: with no outcome or laws on one side there is nothing to measure; an outcome on one side
  only is a ratio past any bound, not an undefined one.
* A bundle's host load is the pause that made it, not the running state (2026-11-06: 54 GB read as other programs).
* Do not project a pace from two bundles' states: count the decisions between them by name, and the attempts an hour
  (2026-11-06: "seven finished" was seven reached, two decided).
* What the code does is said after it is read, one reading a claim. On 2026-11-10 two things were said of a running study
  before the code was read and taken back the same evening; on 2026-11-11 two files were named as read by the decision engine, one
  had been read, and the other, read afterwards, feeds a report only. A sentence that makes two claims needs two
  readings.

* **Read the code before the plan.** A plan's sentence about the code is a claim like any other: 774's plan said the
  chain from empty keeps snapshots "since 5.2 reads none", and the activity's late edge Jaccard, which classes a rung
  frozen and reaches a decision, reads the last one (775 kept them). The same plan took a stream's label for something
  that changes with the engines anyway; a new label draws every chain again. Before a step of a plan, grep for every
  reader of what it removes or renames.
* **A new name in the engine's loop is checked against its closures.** 780 named the late change's first move
  `late_from` inside `engine.run_chain`, where the move accounting's `tally` closure already read a `late_from` of its
  own; every late count moved, and only `tools/outputs_of_a_law.py --against` showed it, before any test. Run
  `--against` after each engine step, not at the end.
* A test that builds an envelope by hand pins the envelope's layout, not what it tests: 775 changed the layout and
  touched 47 test files, most of them through such builders. Build test envelopes through one helper
  (`tests/support/chains.py`) and read them through `domain/chain_list.py`.

* **A structural word is a number first** (853): 851 called the laws that grow from the twins "loops carrying trees"
  while the same bundle's rungs table said every node of the loops was in the 2-core. Before naming a structure
  (tree, loop, string, clique, small world), read the number that says it: the 2-core share, the extra edges over a
  ring, the clustering, the reach against a random graph's of the same degree.
* **Starts that agree may only have forgotten** (854): H31 was read for two days as starts agreeing on d 3.4 to 3.5;
  its reach grew from 3 to 4 steps over sixteen times the nodes, a small world's. Read how distances grow with N before
  calling an agreement a space.
* **A positive control that starts at its answer says nothing of the search** (854): the controls' criterion expected
  "from empty no finite dimension", and the roadmap said such a study "cannot tell a search that finds none from one
  that cannot get there", yet the survey ran on; an outside review measured the trap in a day (P1 at 68% to 81% of its
  lattice's energy). Run every positive control from the start the survey judges by, and measure how far it gets.
* **A criterion that fails is reported as failed, even when its rule is adopted** (854): the score of 848, the starts'
  reading (8 of 11) and the structure rule are each in use by the operator's decision and each failed by its own rule;
  the paper lists them as fails.
* **An early call is as safe as its kind** (854): the still call held on every chain in both baseline bundles; the
  frozen call stopped short of a law that changed at 16,384 (de7ab4a85198). Judge each kind's early call on its own.
* **A report that does not reproduce is made visible, not argued** (853): a stale admin link said to work was tried on
  a real fleet stopped three ways and refused every time; the build then made the page say which link it holds, and
  the gate holds the restart.

## Documents

* Name a planned build by what it makes, and give it its number when it is made: two builds made in between in one
  evening (858, 859) each moved every number of the plan on five pages.
* Give each fact one home (`docs/agent/HANDOFF.md` names them); the read-first set has a budget
  (`tests/unit/test_the_read_first_set_is_small.py`), and the newest notes are in it: 771's first notes carried 9 KB of
  file lists and broke it. A list goes to the file that holds it (a test's own list) and the notes point there.
* A build that removes code keeps the words a decision records and a report prints until the build whose pilot may
  differ by names (771 kept two reasons and a gate's description for 773), and keeps a guard that names nothing it
  removes, saying so (771 kept two refusals its page had listed).
* Documents drift invisibly between consolidations: consolidate about every ten builds, when the work allows.
* What lives only in a reply is lost at the next summary: write an open item into `docs/ROADMAP.md` in the same turn.
* A number said or written is a copy of its reading: copy it from its file that turn, never memory, and hold it by a
  check the gate runs (`tools/verify_claims.py`, `research/claim_ledger.py`,
  `tests/unit/test_the_findings_manifest.py`), naming its home exactly. A number shown answers the question asked now,
  and gives way when the question changes.
* Describe the operator's work from their account, say where a description comes from, name a thing for what it does.

## Scale, processes and predicates

* A process group is not a family: after a Ctrl-C, children in their own sessions can compute for hours.
* A keypress reaches every process of the foreground group, so each worker of a pool answers Ctrl-C with a traceback
  of its own unless it is born deaf to it: block the signal in the thread that spawns the workers, after Python's
  resource tracker is running, since the tracker's first start unblocks SIGINT and SIGTERM in the thread that starts
  it (767, `docs/TOOLS.md`, `tools/probe_calibration.py`).
* A worker of Python's process pool never learns that its parent is gone: a run that a signal can end ends its own
  workers on the way out (767: two workers idle ten minutes after their run was killed).
* A process is ready when it can take the next thing it is sent, not when it has started: PID 1 of a namespace drops
  a signal it has no handler for, and a detached lane inherits SIGINT ignored. A test's stand-in says it is up only
  after its handler stands (750: one failure in the full lane, 10 of 11 runs under load).
* An order that serves the cheapest first starves the scarcest, and a large request never fits a pool small ones keep
  filling: reserve for what the general order will not reach, and hold room until it fits, with a limit.
* A cap is not a share: a declared division is what the scheduler converges on; a rank is one line for every campaign,
  and in a study a blank share is an equal part.
* A request the proxy abandoned is still running: time the server's phases.
* A cache shorter than its poll is a rebuild per poll; reports skew wall-clock windows, so they wait for a quiet
  fleet.
* Do not read a list once at boot and call it live.
* Schedule the next run from when the last one ended, not from a `now` read before the work.
* A paused fleet tests a background loop: what burns CPU then is overhead; idle loops back off
  (`cadence.idle_backoff`).
* Fixed points held across batches only if a group is closed in every batch: within one batch a later number means
  the earlier ones are drawn, across batches it does not (831's study-wide counters fed a group a slower batch had not
  finished drawing, and kept the ledger when members joined; the second reader found it before delivery, 832 fixed it).
* Test a switch on the campaigns it is for: 829's auto extend was tested on a bounded campaign and hooked to the
  completion step, which a study's batches, continuous campaigns, never reach, so on 171 it could not act; read from
  171's bundle (`api_samples/campaigns.json`, `"mode": "continuous"`) and made at 830 to read the page's **done**,
  tested on the batch spec a study design makes (`study_design.campaign_spec`).
* A cache that expires on its age rebuilds an idle folder for ever: the dashboard's landscape was built again every
  16 s while a tab stayed open on a study finished hours before, a core at 100% for 10 to 13 s a batch (829, the
  operator's btop). A cache is rebuilt when what it reads was written (`services/api/landscape_inputs.py`), and the
  test that names what it reads runs the build.
* Check where a controller starts against where it aims; measure the operating point; give back once, then wait.
* A phase that says finished is not a process that has: wait for the artifact the next step reads, with a limit.
* Test a mechanism in the regime it runs in, with the settings the fleet gives it, and compare candidates there.
* A threaded process cannot join a user namespace, and BLAS starts threads in C: count `/proc/self/task`; join first,
  import after.
* psutil's `cpu_percent(interval=None)` counts from this thread's last call: the sampler keeps its own window
  (`observability/host_resources.cpu_percent_sampled`).
* A test that sets a clock owns every state compared with it (`observability/kappa_seconds._LAST_SCAN`,
  `tests/integration/test_kappa_seconds_postgres.py`).

## Diagnosis

* Before fixing, find the observation only one cause can produce: run the same thing on each side of the boundary.
* Disproving evidence reads as noise: start from why the working case worked; a component names its own conditions
  (`why_no_watts`).
* State the mechanism you measured: its folklore version points at the same fix and survives nothing else.
* A reading with no age is not a reading: a cached value is withdrawn on its own age.
* A fix that removes a retry can uncover what the retry was hiding.
* A test that fails only in the detached lane is asked how the lane was started (985): a shell without job control
  starts `&` with signal 2 ignored, every child inherits it, and a fleet a test stops with that signal never hears
  it. Alone and in the foreground it passed, which is why 928 left it unexplained; `SigIgn` in `/proc/self/status`,
  read on both sides, showed it in a minute.
* A wait meant to slow a guesser is counted against the threads it sleeps on (985): a second a wrong token, on a
  server that answers on 16 threads, stops the server before it slows anyone. One waits, and the rest are not judged.

## The search space and its grid

* A term set is not an orthogonal basis: `sum_v (d_v - k)^2 = sum_v d_v^2 - 4kE + Nk^2` and `wedge = 1/2 sum_v d_v^2 -
  E`, so `degree_anchor` and `wedge_count` are each `degree_square_sum + edge_count` (`effective_basis` reduces both;
  state the reduction). `degree_anchor` is the operator's first Hamiltonian less its edge term: ask what they built.
* Most operators cannot carry a law alone: admission asks the real drawer (`blind_law`, `effective_basis`).
* Rewarding `sum_v d_v^2` is the degenerate two-star model (Strauss 1986; Park and Newman 2004), near-empty or
  near-complete: want the penalty sign; `blind._bounded_below` does not cover the bistable regime.
* An admission check runs against every campaign the folder holds: on a frozen field it is a creation-time check
  (`_whitelist_problems(spec, stored=)`) or none.
* A grid bounds a campaign as firmly as its term set: ask what bounded an empty search (a narrow space, `surveyed`, is
  a result), and whether a limit that matches your configuration's shape is the physics' at all.
* Ask how big the space is, not whether a draw succeeds or a ratio: Good-Turing coverage counts laws seen once
  (`space_advice`).
* Log-spacing is the default: a linear draw over `[0.01, 100]` puts 99.99% of its mass above a hundredth of the range;
  a range per term is `grid.per_term`.
* Ask why a law works at all: `beta*c*(4<d> + 2) = ln(N/<d>)`, so the mean degree drifts up the ladder unless a
  positive `edge_count` on `log_N` holds it.
* A deterministic outcome with a poor fit lacks a function nobody wrote down, not data: the energy per node predicted
  the mean degree at R^2 0.99 where a fitted model reached 0.56.

## Pages, controls and settings

* A box added to a row of fixed height takes its height from the boxes already there: 857 put the Filters panel in
  the landscape's row and the plot lost 88 to 198 px at its bottom, on the operator's screen. The stylesheet's checks
  did their arithmetic without the new box; a page is measured where it is drawn (`tests/ui/hero_check.js`, 859).
* A rule that keeps a long list short hides what a short one holds: the Top 100 took a law that reads nothing from
  empty only if it scored, and left out two of the standing controls' five (859). Fill a list's empty places.
* A field added to every point is added where every kind of point is made: the lattice starts' points were made apart
  from the list `marked` walked, and read "not read yet" (859).
* A switch that decides whether half an experiment runs lives on the campaign's row, not in an environment variable.
* One state, one name; one word, one subject; one meaning a setting (it loses the rest one at a time and keeps its
  name), read in one place.
* A slow operation that says nothing reads as a broken one: say what it preserves.
* No display state decides a permission (`_controls`).
* Do not call the operator's own decision a warning, or draw a control that cannot be pressed.
* Do not keep a column that says the same on every row, or one the next column prints in full.
* A table that negotiates its widths cuts its headers: declare a `colgroup` with `table-layout:fixed`, no column below
  its words (`tests/ui/layout_check.js`).
* A page built for one kind of campaign makes the next look wrong: check a recipe against the drawer first.
* A setting replaced is lost to every reader of it: `grep` each and give it the new source (`study_design.axes_of`).
* A page's number read on a path that runs only while work is live vanishes when the fleet ends, and a finished fleet
  is what the operator reads: 770's ladder read the runs' durations only while a law was alive, so a finished pilot's
  ladder lost 135.6 hours of evolution and showed ptime 100% (776). Test a page on a fleet with nothing left alive.
* A list drawn from one view's rows inherits that view's filter: the top list was built from the landscape's points,
  which are the chain from empty's, and hid 26 of 29 scored laws, all 24 at zero temperature among them (776). Rank a
  list from what scores it, and say on a chart which chain it draws.
* A cell with no value is a dash, never a zero: `Number(null)` is 0 in JavaScript, so a missing band read "0.0s" (776).
* A refusal's remedy is one the code performs: 634's told the operator to stop a fleet whose holder no stop ever
  ended, and they had (778). Test the remedy a message names, not only that the message is said.
* A redraw on a timer closes whatever the pointer rests on: the ladder, the lists and the cards were drawn again every
  four seconds and took their tooltips with them, while two panels already waited (781). Every panel redrawn on a tick
  waits for the pointer to move (`deferrableRedraw`); a new panel joins it.
* A test fixture that leaves out what the rule reads passes the rule by accident: the given chain of the tests' pairs
  had no random start, so no pair had twins until 781 gave it one (`tests/support/chains.pair`).
* A class a script selects by is a contract: the header clock of 929 carried `live-clock` for its looks, and every
  page that loads `app.js` rewrote it four times a second as an elapsed time with no start, "0.0s", while the law
  page, which does not load it, kept the clock (938). A ticker selects what carries its own data, and a test runs the
  ticker beside the element it must leave alone.
* A share is the share of work the phase itself does: 929's class phase averaged its two sizes and read 50% before
  it began, its first size classed from the readings in (938). A phase not begun has no share; what is already known
  is said in its note.
* A state is whole when what reads it has read it: 920's push table called a seed whole when its chains ended, and
  the operator looked for its size on the plots, which gain it only when the probes end (939). Show each stage a
  thing passes through on its way to the page, with its time and what is left.
* A name tested as a substring matches the folder that holds it: `step_parts.place_of` took any path holding
  `graph_scale_dynamics` for the package's, and a tree unpacked as `graph_scale_dynamics_build_<N>` read the test's
  own frame as a line of the tree (938). Test a path by its segment (`/graph_scale_dynamics/`).

## Diagrams and exports (the operator's rules)

`tools/check_svg.py` checks them, and `tests/unit/test_svg_portability.py` runs it on every SVG under `docs/`. Valid
is not portable: Qt and Gwenview are roughly SVG Tiny 1.2 and skip in silence what they do not support. An SVG that
must work outside a browser:

* is strict XML (every tag closed, `<br/>`; `xml.dom.minidom.parse` passes): a viewer stops at the first error;
* has no `<foreignObject>` (browsers only; in Mermaid 11, `htmlLabels: false` goes at the top of the configuration,
  not under `flowchart` alone), no scripts and no markers (arrowheads as paths);
* has one `<text>` per line with numeric `x`, `y` and a `text-anchor`, anchored at its centre since fonts are
  substituted (Qt ignores `tspan` x and y, `dy` chains, `em` offsets and `dominant-baseline`), or paths;
* sets `fill`, `stroke`, `font-family` and `font-size` on each element: CSS outside browsers is partial.

Render it in Qt with `tools/check_svg.py <file> --render out.png`; `tools/diagrams/export_mermaid.js` makes such a
file from Mermaid (`docs/diagrams/rung_flow.svg`).

## Memory, and what outlives its owner

* A budget is set against what it protects (available memory less a floor), not a prediction; growth is measured from
  what is held now, and a reservation already spent is not charged again.
* Count a row by what it holds, not by its status: admission read every leased seed as a running child, the one being
  admitted among them, so a seed paid for itself twice; and a refusal that ends the worker's turn idles it while work
  that fits waits behind (747).
* A process meant to outlive its owner needs a way to be found, a rule for when it is unwanted, and a report: it
  writes only into its own folder and dies with its run, the next start looks for what a gone folder left
  (`operations/leftovers.py`), and a loop that makes its own directory brings a deleted folder back.
* Do not keep in RAM what has no ceiling: bound the scratch, overflow to disk, check room before writing, write inside
  the `try` that gives work back, and give infrastructure failure its own class (`no_space_left`, exit 74).
* A path is part of a test's input: a check that excludes paths with a word fails under a directory so named.
* Price from the whole measurement and reserve for the peaks that can coincide, not for all (a cell peaks in its last
  fifth); charge what was measured, and convert in place rather than copy (`sanitize_json_in_place`).
* When prediction cannot be exact, make being wrong cheap: admit on the likely case and pause the youngest climbing
  cell; a policy chosen on a simulation is chosen on its inputs (`tests/support/pacing_sim.py`).
* Weigh a one-time measurement against how often it is paid (the operator: "I see it as an investment").
* One host, one scheduler: cells on the operator's host run through the suite's workers, priced from what they hold.
* A forked child copies every page its collector walks: `gc.freeze()` first, and build the reports that read every
  measurement before the fork (`BUILT_BEFORE_THE_CHILDREN`).
* A state read back is not the state written: JSON gives a list where the engine keeps a tuple, and an object of its
  own for every number, so a resumed seed's checkpoint held about 1.4 times the engine's own; the child also kept it
  for the whole run beside the engine's graph. A resumed seed held about twice a fresh one's memory from 873 to 900:
  decode as the engine keeps it, and let go of what was handed in once it is used (901).
* Frozen code bounds where a fix goes: the run (`scaleflow/`) holds its `resume` for its whole call, so the caller,
  which is not frozen, empties what it handed in (901).

## Counting what could be judged

* Do not count an interruption as a failure: what the fleet ended (pauses, shutdowns, the memory floor, fenced leases,
  dead workers, a full disk) is given back once per rung and says nothing about the law.
* A missing reading is not a failed one: a rule built on "not X" inherits every way X can be absent
  (`decisions/engine._looks`).
* A rule's second chance must be something that happens: say how often on a live campaign.
* A threshold for "stopped" needs a scale the process cannot outrun: rest is measured against the chain's own descent.
* Count what runs, not what has not been collected yet; a fake ends the way the real thing does.
* A step that makes what is missing remembers what the operator deleted.
* Keep what the readers read, and record what they read (`tools/report_audit.py`).

## References, readings and criteria

* Known answers that only confirm pass a rule that cannot fail: the score's margins were judged on structures whose
  probes all agree, so it gave a strip 32 nodes wide a dimension its reach does not grow by, and settled seeds still
  relaxing at their cap (845, read on 174's laws). Build the cases that should fool a rule (strips, tubes, subdivided
  trees, a giant piece of half the graph) beside the ones it should pass, and commit what each must read first.
* A prediction about a fooling case is itself a claim about the case, and can be the thing that is wrong: criterion 4
  said no strip may settle, and a strip 16 wide at 65,536 nodes is a line, which the probes read and the reach agrees
  with; criterion 5 said no tree is a ring, and a random tree's spectral dimension is 4/3 (846). Work out what the
  structure is at the sizes read before writing what it must read; a miss is kept as it was judged either way, and
  the rule it gates stays out of force until a criterion written fresh passes.
* A reading that mends how data is read replays every decision unchanged: the faults found in 845 were all in what
  reads the instrument, none in what it collects (the operator, 2026-11-23 11:21), so a build that changes a reading
  says which outputs moved and that no decision did.

* A flat zero or a flat all in a reading is a question: could it have been predicted? A pilot reported "none the honeycomb"
  for several builds before the operator asked why that start (2026-11-10 19:54), and the answer was a calculation of
  minutes: no term tells the honeycomb from a random 3-regular graph. Ask it when the zero is first read, and offer it
  in a line.
* Read a reference through the same rule on the same rungs first (a shape change reads as an exponent), and say with
  numbers what a new reference object moves.
* A build's changes are made on the tree it delivers (797): a branch kept outside the tree could not be handed on, and
  the stable build was made again on 796 from its description.
* A criterion is written after the sandbox, before the fleet (`before_any_fleet_run`), and never revised after its run;
  pass the whole lane before committing it (a lint fix moves its hash). Controls are made only where a study is.
* Before taking a law as a control, list what else has the answer's energy, and build and read those shapes.
* A start at a degree the law does not hold tests something else: the given chain starts at the degree held.
* A change that leaves a law alone can still move every run: retake a criterion's readings on the shipped code; a shape
  read once is a sample (read three seeds near a balance).
* A count resting on one reading of a dimension counts its errors: a chain from empty holds where gap and walk agree.
* A model built from a paper's words is checked against what the paper's space cannot do.
* A probe's ceiling draws a shape: draw what it can read at that N first, and a ceiling only
  where 100 laws or more read (`reporting/study_explorer.CEILING_MIN_LAWS`).
* A threshold counts its near side: say how much lies just past it. A judgement says first how many predictions the run
  answers, then what held.
* A fit says what it rests on: 30 readings, 10 a coefficient, 5% of the axis, drawn over the middle 90%.
* Try a reading on what fools it, its exact answers and its null on as many laws as it will meet
  (`starts_known_answers_criterion.json`), before it ranks or a criterion rests on it; a rule changed until its known answers
  pass is run on seeds and a size it was not changed on, its misses kept.
* A criterion's own design is tried before it is committed, on a seed it will not use: a coupling set by its energy's
  spread put five laws' whole weight on one graph, where a count reads nothing (753,
  `boltzmann_known_answers_criterion.json`); a criterion that cannot read a cell is kept as read and followed by one
  that can, committed before its run.
* A let-through is a price only once its next size runs: read the queue a plan waits in (report 25's ladder).
* Dividing the fleet divides every queue between a seed and its reading: a share must serve what arrives in each.
* A rule's tie-break is part of every decision it took: the replay reads the decision's revision
  (`every_chain.STRONGER_FIRST_FROM`), and an order that decides is stored as a list (`inputs.chain_order`).
* Name what a class reads before what it means: a fate is a shape only where the shape's measures are read against the
  start's at the same sizes. One size is no space, and a group is not a piece: read a geometry across two sizes, one
  piece first.
* Ask what the energy says of the shape before reading a hold as a preference: an energy equal on many wirings holds at
  zero temperature until the moves wander off, a finding about the run.
* Ask what a term can see change before what it does; a comparison against an exact zero is decided by rounding.
* Test what the physics guarantees, not only engine agreement: relabelling, an energy's zero and a coupling's scale
  against the temperature are symmetries, and an exactly neutral move is taken at zero temperature
  (`tests/scientific/test_engine_exact_neutral.py`).
* A search for what was missed covers every axis on data it did not see: control false discoveries over all, keep what
  the other half of the campaigns repeats, and write the new as predictions first (`tools/pattern_scan.py`,
  `tools/sample_reading.py`).
* A test against theory is as good as its tolerance: one widened until the probe passes tells nothing. The calibration
  table held d_B within 1.15 of 3 on a cubic lattice, so a reading of 1.9 was "confirmed" (759). Set a tolerance by a
  rule written before the number is seen, and let the probe refuse where it cannot meet it.
* Read every probe on every structure a study is given, at every size, before the study: the body-centred and
  face-centred cubic starts were built two builds before any probe but d_s had read them, and the first reading found
  one at 0.22 (759).
* A judged set that holds only the easy refusals passes a probe that reads the hard ones. 760's held random graphs of
  mean degree 3 and 4 from 4,096 nodes, every one refused, while the mended d_B read a binary tree and random graphs of
  mean degree 2 as a dimension near 2: 20 of 168 graphs of the calibration table's own families, found by the table's
  gate after the judgement. Put every family the instrument must refuse into the judged set, at its sparsest and its
  smallest.
* A probe confirmed on lattices is confirmed on lattices. d_s read every lattice and Sierpinski fractal right for the
  whole project and reads a random geometric graph in the plane as 1.44 (761): its window is the calmest third of its
  running slope, a lattice's slope is flat, and where a slope dips and climbs the calmest stretch is the bottom of the
  dip. Judge every probe on irregular graphs of known dimension before anything else is built on it, since what a law
  grows is irregular.
* A window that ends where a curve is steepest reads the short scale of anything thicker than a line. d_V's window ends
  at the steepest radius, exact on a torus, where the slope climbs to its value and falls only at saturation; on a strip
  four around the steepest radius is the second and nothing is read, on a slab four thick d_V reads 2.50, on a random
  geometric plane 2.10 to 2.15 from 10 to 21 of its 64 radii (762). Hold a probe to structures whose slope comes down to
  its value as well as up: a strip, a slab, an open patch.
* A rule keyed to a symptom refuses what merely shares it. "No probe reads where the balls cannot be tested" took a
  window too short to test as its sign and refused a plain strip, whose window is short because of where it is cut;
  keyed to what was meant, a graph whose balls hold most of it within four steps, it refuses the wrong readings it was
  made for and no line (762).
* Two populations that touch have no threshold between them. The rise of the balls' exponent across the window separates
  a lattice with shortcuts seven spacings across (0.35 or more on every design draw) from every geometry of the design
  set (0.32 at most), and not one five or six spacings across (0.31 to 0.36): the limit, a third, was set where no
  geometry is lost, and what it lets through is said (762).
* A median of slopes lands on one side of a curve that alternates (the kagome lattice's ball, 761), and a window cut at
  an extreme of a noisy curve moves with the sample. Fit a line through a window set by what the curve is, not by where
  it is calmest or steepest.
* Whether a graph has a dimension is asked of its balls, once, and not of each probe's own curve: over the few radii a
  cover has, the boxes of a sparse random graph fall like a power, and the balls, with more radii and no cover's noise,
  do not (760).
* A dimension is the same from every node. A tree with hubs passed every test made on its mean ball, whose bend at
  saturation reads as a power, and was read by three probes at 65,536 nodes; the spread of the sources' own balls parts
  it from every geometry tried (763). Before fitting a curve averaged over sources, ask whether the sources agree.
* Hold a reading to what its own window gives on the exact curve, not to the answer at infinity. d_w on the 4D start at
  65,536 nodes read 1.85 and was counted a miss for 2 in 762; the simple walk's exact mean square distance, read through
  the probe's own window of five times, gives 1.89 (763): the criterion was wrong about the scale. Where every node is
  alike the exact curve costs seconds; compute it before a band is set.
* An error from a bootstrap that keeps a window the data chose understates wherever that window moves. d_V's bootstrap
  resampled its sources and kept the window; on the fractals, where the window's end moves with the sources, the seeds
  lay two to four times further apart than the error said (763). Every replicate makes every choice the reading made.
* A target written before a design is a guess, and the notes say which were met. 762's page asked that every lattice
  stay within 0.001 and the carpet no worse than 1.80; 763 met neither and its notes hold the table.
* Ask at what size a claim can be made before trying to make it at every size. A random recursive tree of 1,024 nodes
  was read on one draw of three (763). Thirty draws of every kind then showed that at 1,024 nodes a hyperbolic geometric
  graph is read on 24, no measure of its six to ten radii parting it from a geometry, and at 4,096 on none from 128
  sources (764). The operator set the limit there, at the last size every law runs. A limit said plainly is worth more
  than a threshold tuned at its edge.
* A verdict made from few draws moves with them. From 24 sources a hyperbolic geometric graph of 4,096 nodes was read on
  four draws of thirty, from 128 on none (764). Where more draws cost nothing, take them before a limit is tuned.
* A rule that no cell may pass four of its errors fails by the count of cells alone. Of 388 cells held, three passed it
  by 2% to 4% (763); on sixteen draws each error was its draws' spread (764). Say what a rule gives by chance over the
  cells it is put to, before the reading.

* A cost is said with its unit. "The last table took the host 51 hours" was the sum over its cells, core-hours; on the
  clock, with 31 workers, it was 1 hour 42 minutes, and the operator was told days where it is hours (765). Read the
  run's own record (`runs` in the table) before quoting a total.
* A cost carried over from older code is checked against one cell measured under the new. 767 told the operator the
  whole table would take about 61 core-hours and two to three hours; it took 163.6 and 7 hours 12 minutes. The 61 came
  from the last table's cells, measured under analysis 5.1; the one million-node cell 767 had measured under 5.3 took 28
  minutes, and the 134 cells of that size alone are 62 core-hours at that rate. The number that would have caught it was
  in the same notes (768).
* A list that several parts read is changed for all of them or for none. The table's families are read by the gate, by
  the stability score as its controls, by two reports' histograms, by the census memory and by the classifier; six
  families added for the gate changed three of those until each was read (765). Before a name joins a shared list, find
  every reader of the list.
* A band typed by hand is wide where the instrument was once wrong. The table held a cubic lattice's d_B within 1.15 and
  a tree's d_w within 1.2 because the probes of their day read that far off, and nothing ever tightened them. A band
  comes from a judged reading by a rule committed first, or the cell is shown and not held (765).
* A check nothing can run hides its own defects. The starts' check could not run from 755 to 765, having no
  references; when a rehearsal gave it some it missed two known answers of eleven, by the names in its criterion and
  not by a reading: the renaming of 756 reached the criterion's keys and not the labels inside its lists (766). When a
  debt makes a check skip, run it once on a rehearsal's data before the debt is paid on the host.
* The tree's boundary tests are read before code is placed, not after. The table's code may import neither the
  research nor a score, and nothing reaches into `calibration/` past its package
  (`tests/contract/test_boundaries.py`, `test_known_objects_are_not_scored.py`); 766 wrote the references across
  three of those lines first and moved them after (766).

## Cite the paper with the claim, and read its figures

* Cite the paper by its arXiv id and the version read (`docs/RESEARCH_METHOD.md`, "The papers read"), never a copy in
  the tree, which is public; check a claim against its page and figure, not a web tool's text: a figure is often a
  paper's only data.
* A paper's figure fixes its claim; its schedule may not be printed: predict from the figure, run the harness's own,
  and on a miss try a fixed set committed first, reporting every one (719, 721).
* Sample the measure a paper defines (checked by enumeration) and run what it printed beside it: which one the numbers
  follow is a finding, not a quiet choice.
* A low-discrepancy sequence does not survive a rejection sampler: keep Sobol on coordinates no rule rejects, draw the
  rest independently with an acceptance that keeps the measure exact, and measure the gain first (717).

## Sources and settings

* A fingerprinted source is an input: ask what its fingerprint keys (`calibration/fingerprint.py`);
  the freeze re-anchors, a fingerprint does not; an engine's source changes only with a new engine version.
* How a job ended is the job's, not its last part's (`rung_terminal`).
* A default that names an old behaviour is a fault waiting: a rung ended at the cap had its certificate counted as
  analysis 4.0 counts it for five analyses, because its health was read with no analysis named (759). One behaviour, no
  switch, no default to fall back on.
* A wall-clock window is shorter the busier the host (one worker a physical core): a recommendation that trades a
  measured cost for throughput states the cost first.
* A load that checks on its return whether what it was asked still holds asks by the rule it began with: the Explorer
  read "every batch" from its scope menu when it began and from the home view as well when its data came, so the home
  view's All batches threw every load away without a word (779). One function says what was asked; a page that stops
  says why.
* What is written and never read still costs and still raises questions: the chain from empty wrote copies of its
  graph at 55%, 70% and 85% of its moves and only the last was read (779). Find every reader of a thing before
  explaining it, and keep what is read.
* A page is tested through the path the page reads: 789's gates box was fed one batch's landscape, passed, and showed
  nothing in the study view, whose merge kept no ledger (790). A test of a view that merges several sources goes
  through the merge, and holds that the merge keeps every key a source has.
* A resource freed only when it is empty is never freed: a stopped folder's scratch held a few small files, so its
  holder lived on and its whole size stayed reserved against every new folder (778 to 790). Free it after a grace,
  moving what it holds to where it survives. Better, free it where the stop is: the grace of ten minutes was itself what the operator saw as left hanging (1145).
* **What takes a slot away and what gives it must ask the same question** (1065, 1116, 1145: 42,326 runs, then 25,431, stopped seconds after they began for work no worker could take). Two lists of what waits, one for the claim and one for the
  yield, drift apart at every new clause: share the clause, and count what was given and not taken. It came back the same day in the videos, which had a third list (199's went round every second): whoever gives a place notes it, and gives it again only once something has taken one.
* **A rule of order that waits for the last one waits for the slowest one**: "a size opens once every law is through" was right while a budget ended every chain. Whoever takes a limit away looks for everything that leaned on it (1144, 1145).
* **Two parts that ask the same question by two rules will answer it differently in front of the operator** (1145). A run and its film each had a rule for when a chain has ended; the film's was the more patient, so the picture showed a lattice where the record said
  "not at rest". One thing decides, the other shows what it decided.
* **What was measured is shown, with what is wrong with it said beside it** (1145). A page that hides a refused start's mean degree reads as an error of the instrument.
* **Read the list of frozen trees before the first edit, not the import closure one has in mind** (1145: the whole `engine/` package is frozen, not only what the calibration imports; an edit to it was taken back before it was committed). What a study needs changed there can
  usually be chosen in the layer around it.
* **Whoever takes a thing out must follow it to everything it started** (1146: a file taken out of `import/` let its laws go and left 312 of their runs in the line). A test of taking out counts what still waits, not what the list says.
* **A test sets a state the way the program comes to it, not by hand** (1147: the tests of how long runs share wrote `attempts=2`; a worker that gives its slot up leaves 0, and the rule read 0 as never run, so 14 runs held the fleet for an hour and a half). And **a fleet that is busy is not a fleet that gets on**: sixteen workers of sixteen were active the whole time; the runs that ended an hour said it.
* **What a viewer may not press is shown greyed, with why, and not left out** (1147: "make the log" was drawn for an admin alone, and in a tab that had lost its link the operator read it as removed).
* **A press is told what will happen, and a label is read by someone who did not write it** (1146: "▷ 3" was seed number 3 and was read as three seeds; "+" asked for seed 3 while 0 to 2 waited). A number on a button says of what.
* **Where a run may be cut it must be cut everywhere** (1146): the quiet engine's draws are keyed by the state and not by a stream, and its sums do not depend on their order, so that a stop, a save, a film and a run whole are one run. Sums of floating numbers did depend on it, and one test of cuts at random places found it.
* **Each bar of a study is followed to its reading, at every size it names, before the study is released** (1153: 204's H4 asks for a sheet at N=4,096, and the program named none above 1,024, so it would have failed whatever came). And **a new engine is tried where a study would use it**: 1152's was left out wherever a run has a limit of work, which every run of a study has, and none by itself.
