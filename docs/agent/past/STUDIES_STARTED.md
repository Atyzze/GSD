# How studies 173 to 193 were started

Moved here unchanged from `docs/OPERATIONS.md` at 1098: what each study was, the command that started it and what to expect of it.
All of them are closed. A reader named here that is not in `tools/` is in `docs/agent/TOOLS_ARCHIVED.md`.

**Study 175 is the perturbation side study (847)**, in a folder of its own (the operator, 2026-11-23 11:21): the 35
drawn laws of 174's first bundle that the score of 848 and the one before it both settle, each run again as it is and
perturbed at random at four radii, four laws a radius: 1e-9, which only gives the law new random numbers, then 0.001,
0.01 and 0.1. 595 laws in one campaign on 174's ladder, starts and fact gates; starts_alike and nothing_read record, so
no variant is stopped on a judgment its holder passed. About 600 core-hours (400 to 900): about a day and a half on 16
workers, or beside 174 on part of them (System, Workers, in each folder). Its criterion, `study_175_criterion.json`,
commits the verdict a holder (a stream, a point, or a region to a radius); `tools/perturb_reading.py <bundle>` reads it,
a holder open while its unread variants could still decide it (849), with each holder kept or made beside it, and
`tools/top_laws_alike.py <bundle>` what the top laws share.

**Study 174 is the stable trial (844)**, in a folder of its own on 844, run for days (the operator, 2026-11-22 15:50):
173's design on ten new search seeds, a batch of 1,000 laws each, so that study A is it ten times over. The gates are
173's but two: `nothing_read` acts only from 16,384 (`engine.gate_from`), its verdict below recorded and the law let on,
and `starts_apart_by_history` records only (the operator, 15:38); the three fact gates and starts_alike stop a law, a
tenth let through. The host runs 16 workers, one a physical core, with no `--workers`: SMT was measured on 173 (16, 23
and 32 slots, the same decisions; 32 about 1.12 times faster) and decided against (15:38). Predicted from 173's
decisions replayed under it: about 1,270 core-hours (900 to 1,700), about three and a half days, 56% of it at 65,536;
its criterion is `study_174_criterion.json`. A bundle at any time reads it so far; the batches read **done** one by
one, and the study at the last.

**Study 173 is the gated pilot (841)**, started on 841 in a new folder once 172's last bundle is read and shows
nothing new for it (the operator, 2026-11-21 20:01): 172's design on a search seed of its own, 2,500 laws in one batch,
172's ladder and budgets, and six gates stopping a law, a tenth let through past each at every size, confirmed or not:
the three fact gates as in 172, starts_alike, starts_apart_by_history and nothing_read (its piece 0.9 of the graph at
4,096). The cut gate records its verdict on every law with a seed cut at its budget and lets it on (the operator,
21:03, "Record only"); every other gate records, as in 172. A longer chain is priced on twice its size's budget; the
ledger counts the verdicts of a law stopped over_budget; a frozen lattice scores 1. Predicted from 172's decisions
replayed under it (`tools/design_on_a_bundle.py`): about 150 core-hours (100 to 260), about half a day on 16 workers,
and none of 172's 22 scoring laws stopped. Its criterion is `study_173_criterion.json`, committed before any start, read by `tools/study_173_reading.py`. It runs
on 841 from 2026-11-21 about 22:30 local; then again on 841 in a new folder with `--workers 32` (the operator, 22:57),
the same seed, to test the replay and what SMT gains, read by `tools/two_runs.py <first> <second>`. On 841
`--workers 32` only set where the ramp started (its floor 1), so the rerun ran at about 23 slots; it ran 80 minutes and
found seeds stopped for memory on a guessed grant (843). 843 holds an explicit count, so its own run with
`--workers 32` is the SMT measurement.

**Five designs are in the tree, study 169's (813), 170's (820), 171's (827, revised on 828 before any start),
172's (835) and 173's (841)**, and no older one (the operator, 2026-11-18 16:43: "ALL old data we want GONE"); 169 and 170 have run
and been read (821, 827). **Study 172 runs on 835** (the operator, 2026-11-21 04:23: "now 172 runs on 1 build, 835 and
thats it"), the bigger baseline asked for at 02:59: 171's design at 2,500 laws in one batch with one random pick a law
a size read by every gate (`engine.one_die`), so a law two of the three gates would hold back goes on at the share and
not at its square; only the empty, too dense and disconnected gates act, each on three sizes in a row and so from
1,024, with the learned let-through (10% of what a gate would withhold goes on, 1% after 100 in a row withheld again a
size up); the budget stops a law whose next size will not fit, and every other law runs to 65,536, its budgets four
times 170's at 4,096 and 16,384 (1.6e12 and 8.0e12 units; "The budgets in work"). It is drawn from one search seed
its design carries (so every start prints the same one and `--search-seed` is refused), without the curvature term
(`terms_left_out`), every coefficient a plain number. About 880 core-hours, two to three days on the host's 16
workers (650 to 1,300), from 171's progress bundle. **Study 171**, the baseline of 1,000 laws (the operator,
2026-11-20 10:09), was stopped for it at 04:23 after running on 829 to 834; its progress bundle of 01:32Z is its
reading unless a later one was made.

**172's bundle, with every chain's peak**: a bundle carries `tables/chains.ndjson.gz` (each seed's chains, their peak
degree) from 836 on. To have it in 172's bundle while every law still runs on 835: once its batch reads **done**,
untick auto extend, stop, apply 836 or later, start and make the bundle; nothing 836 changes is read by the fleet.
Made on 835, the bundle has no chains table, and `tools/cap_reading.py` reads each chain's final degree instead.

**Starting study 176**: `uv run python main.py run --study 176` in a new folder: ten blind batches and the map, which
begins with the 125 points of its first ten (`study_176_first_ten.json`). The map's progress is the bundle's `map.json`
(each region mapping or known, its points, its kind, the size it is spotted at, its boundaries); the controller's
log writes `study_map` when the map adds points or takes a new law into the ten.

**Starting study 177** (881): `uv run python main.py run --allow-host <host> --study 177` in a new folder, every
other fleet on the host stopped and the folder's `import/` left empty: ten blind batches, the focus begun at the start
and an empty seeded campaign. Nothing to press: the focus's step (once a minute) takes the first law that scores here,
the zone worker runs its neighbours, its terms switched off and its seeds (group N; since 1014 in the two campaigns
of the law's class, made when the focus first takes one of its laws, the law kept where it was found), and on 881
the depth worker took
it first, one seed at a time, up to half the host's memory (group D; since 893 a law goes deeper only on the push
list, in the N-push). The Map page's first line says what each does, in
amber if the focus's step fails. Seeding it from a bundle is the step after it runs on its own; a bundle of 176 made on
870 or later reads its science (f5c045e195fdb4d2).

**Starting study 179** (907; the operator, 2026-11-28 15:35): stop study 178's fleet, then in a new folder `uv run
python main.py run --allow-host <host> --study 179`, and put 178's newest dex (`export/dex_178_*.tar.zst` of its
folder) into the new folder's `import/`, before or after the start. Four blind batches and the focus begin at once;
within a minute the dex is read in as its own campaign and every law of it runs again and is checked chain by chain.
Then P1's zone, then each zone the dex carries, its centre searched again with its recorded edges read first, each
central law pushed to 1,048,576 while the next zone is searched. A zone read in passes no law over: the Map page's
zones are those this folder mapped, each line "as recorded" where its recorded edge still held. Its criterion:
`graph_scale_dynamics/resources/readings/study_179_criterion.json`.

**Starting study 180** (909; the operator, 2026-11-28 20:07, "every new build can start a new study"): stop study
179's fleet, then in a new folder `uv run python main.py run --allow-host <host> --study 180`, with the newest dex
(`export/dex_179_*.tar.zst` or 178's) in the new folder's `import/`. The Dex page (at `/dex`) opens on the sync:
every law run again to N=4,096 and compared (179 took 50 minutes), each grouped as it is compared; under it Working
now in two kinds (confirming what the dex brought, scouting), then the dex's candidate zones, each with its light.
No score is read again and no law pushed for it. Its log says `dex_grouped` and, once, `host_noted`. Its criterion:
`graph_scale_dynamics/resources/readings/study_180_criterion.json`. 909 is not applied to study 179's folder.

**Starting study 181** (910; the operator, 2026-11-28 21:37, "lets make it fast as well now"): stop the fleet of the
study before it, then in a new folder `uv run python main.py run --allow-host <host> --study 181`, with the newest
dex (`export/dex_180_*.tar.zst`, or 179's or 178's) in the new folder's `import/`. The Dex page opens on the sync as
in 180; a law's light now marks each probe's trend over N=256, 1,024 and 4,096 (plain steady, an arrow rising or
falling, `+` read on fewer than three sizes). Then the search: a step's twelve runs (four sizes, three seeds) are
queued at once, and each edge's confirmation at 16,384 runs in the search's own campaign (named "its zones' edges,
each step bought whole"), in front, with nothing below run again; no decision is made in that campaign, by design.
Its log says `dex_grouped` as before. Its criterion:
`graph_scale_dynamics/resources/readings/study_181_criterion.json`. 910 is not applied to study 179's or 180's
folder: a search kept under the earlier contract has its confirmation in the zone campaign.

**Starting study 182** (913; the operator, 2026-11-29 08:19): stop study 181's fleet, then in a new folder `uv run
python main.py run --allow-host <host> --study 182`, with `dex_181_*.tar.zst` in the new folder's `import/`. It
replaces 911's design of that number, never started. What to expect: the check as in 181 (best recorded score first,
about 50 minutes for 249 laws). As laws are read the Dex page's sync says how many are parked and how many zones are
offered; when the check ends, about 140 of the 230 older laws are parked in ten classes of keepers ("keeps
triangular", "keeps bcc", ...) and about 42 zones are offered, where 181 had 112. The lattice control P1 runs its 15
runs, classes "keeps square" and is parked with no step. Then the zones the dex carries whose centre is not parked
are searched again, then the offered zones in the order of their classes; each search has lines on the couplings
only and its steps say which start changed ("the tesseract start is another on one and dark on the other"). The Top
page's push list gets a central law only from a zone that was searched. When no zone is left the Dex page says so
and the blind draw starts. Its criterion: `graph_scale_dynamics/resources/readings/study_182_criterion.json`, read by
`python3 tools/study_182_reading.py <bundle>`; a bundle sent before no zone is left is a progress reading. 913 is
not applied to study 181's folder.

**Starting study 183** (916; the operator, 2026-12-01 12:28): stop study 182's fleet when its pushes have given what
is wanted, take its bundle and dex, then in a new folder `uv run python main.py run --allow-host <host> --study 183`,
with `dex_182_*.tar.zst` in the new folder's `import/`. What to expect: the check as in 182 (about an hour for 289
laws); then the Dex page says "every law that is not parked is read at N=16,384 on 1 seed before a zone is chosen",
a count that rises for a few hours; then the zones, fewer than 182's, each named by what holds ("keeps bcc; the
rest another dimension"), each search's laws named for its zone (`S183-Z7-G0` its central law). A search that waits
on something neither queued nor running says what, and gives it up after two hours. When the choice has nothing
left the Dex page says the zoning is done; the push then runs two laws side by side and the blind draw takes the
other workers; blind laws that make or change something go to 16,384 and, if their words hold, to 65,536; any law
that reads above a line from empty or random is listed as a lucky hit. Its criterion:
`graph_scale_dynamics/resources/readings/study_183_criterion.json`, read by `python3 tools/study_183_reading.py
<bundle>`. 916 is not applied to study 182's folder: its searches are 913's and its zone names would not match.

**Starting study 184** (927; the operator, 2026-12-02 05:08): end study 183 when its pushes have given what is
wanted and take its last dex; then in a new folder on 927 `uv run python main.py run --allow-host <host> --study
184`, with `dex_183_*.tar.zst` in the new folder's `import/`. What to expect: the check, every law run again and
compared chain by chain with what 916 recorded (1 h 44 min on 183; a dex of 916 holds no readings to take as
recorded); the Dex page names S176-C15-G7 as "cannot run here" from the start, with the engine's reason; then
the second size, then the zones, those the dex records searched again from their recorded edges. When no zone is
left the Dex page says the zoning is done and the focus takes nothing; the push runs two laws side by side and
the blind draw takes the other workers. A step of the focus that fails, or a part of one, is an error in red at
the top of Home with the file and line it failed at, and is carried in the bundle. Its criterion:
`graph_scale_dynamics/resources/readings/study_184_criterion.json`, read by `python3 tools/study_184_reading.py
<bundle>`; the bundle to send is the first after the zoning says it is done. 927 is not applied to study 183's
folder: nothing there would be read again, and its stall is the record of what 927 mends.

**Starting study 185** (931): once study 184's Dex page says the zoning is done, send its bundle and take its
last dex; then in a new folder on 931 `uv run python main.py run --allow-host <host> --study 185`, with
`dex_184_*.tar.zst` in the new folder's `import/`. What to expect: the dex taken **as recorded** (184's readings,
this host model), then one law of every zone (about 100) run again to 4,096 on the record's seeds in the edges'
campaign and compared chain by chain, the Dex page's verify phase priced from the record's timings; then the second
size, a zone it draws apart read here too, then the zones. A zone whose reading differs is "read otherwise" on the
Dex and Top pages, never an error. A tick of the controller that fails (the push's ladder, the paper's shadow, the
scouts, the dex pass) is in red on Home with its place and carried in the bundle. Its criterion:
`graph_scale_dynamics/resources/readings/study_185_criterion.json`, read by `python3 tools/study_185_reading.py
<bundle>`.

**Starting study 186** (952): the overhaul's proof run, 185 read again on 185's own seeds. In a new folder on 952
or later (the ledger refuses a database from before 950), with dex 185 (`dex_185_2026-12-03T14-46-25Z.tar.zst`) in
its `import/`, `uv run python main.py run --allow-host <host> --study 186`. What to expect: every law of the dex run
again here to 4,096 on the record's seeds 0 to 2 (the plan asks for every law, so nothing is taken as recorded), then
at 16,384 on seed 0, then the zoning as 185's; the blind batches draw 185's laws again on its four search seeds.
Its criterion: `graph_scale_dynamics/resources/readings/study_186_criterion.json`, read by `python3
tools/study_compare.py <186's bundle> --dex <186's dex> --was <185's bundle> --was-dex <dex 185>`. Read at 955 on its
bundle of 2026-12-04 10:35Z and dex alone (`--was` and `--was-dex` left out: the dex's runs of every other study are
the record): P1 and P2 hold, P3's 8 laws read on shorter chains than the record holds. The operator's 186 read in
**dex 185 of 2026-12-04 07:55Z** (335 laws, 138 zones; `focus.json`'s register names it), not the record's of the 3rd:
`--was-dex` takes that one (958). The criterion is `study_186_criterion_3.json` since 952's third.

**Starting study 187** (935's design, renumbered 187 at 952; the stabilization study since the cleaning round, 961
to 967): 185's design on chains from seed 3. In a **new folder** on **969 or later** (the schema moved at 965 and
966; on 968 a 187 stands still after four laws, its verify campaign's runs never taken), with a **dex of 186** in its
`import/` (`dex_186_2026-12-05T00-16-12Z`, taken before the presses, or the last, of 09:49Z, which holds the same
and two blind laws more), `uv run python main.py run --allow-host <host> --study 187`. Its fourth criterion
(`study_187_criterion_4.json`, committed at 969 before it runs) reads first whether the cleaning moved anything on
the runs 187 shares with 186 (S1 to S3: chains to the bit, rung readings to 12 digits, a law's words), then 185's
predictions and the zone-edge question (P11: of the edges 186 found itself, how many are found again on seeds 3 to
5). What to expect on a host that takes the dex as recorded: the dex's campaign runs the few laws the dex holds no
chains for (four), and the verify campaign ("the dex's zones read again on the record's own seeds", made only where
the edges run on other seeds) runs one law of each zone on seeds 0 to 2, about 125 laws, every worker busy: at once
from 970, the dex's own laws taken first and the verify's law by law (on 969 the verify waited for the four, about
five minutes on three workers); then the second size, read in the edges campaign on seed 3; then the zone search, every step on seeds
3 to 5, and the blind draw on four new search seeds. No depth campaign (967), no ladder and ring (962); a zone's
centre read on seeds 3 to 5 is not compared with the record's print. Send a bundle and the dex once the verify and
the second size are done (a progress reading), then the first bundle and dex after the zoning says it is done, or
16 hours after the second size began (the one judged). Read by `python3 tools/study_187_reading.py <bundle>
--recorded <the dex of 186 it read in> --dex <187's dex> --control <186's last bundle, of 2026-12-05 11:57Z>`; how to read what it says, and to judge it: `docs/agent/past/STUDY_187_READING.md`.

**The new starts beside a read-in and the one recompute** (956, 957) are gone since 962 (the operator, 2026-12-05
12:17): the ladder and the ring added almost nothing to a class (960's notes), and the recompute was never pressed. A
study's last bundle and dex are taken once its own plan is done.

**Study 193, 192's draw at a run length that does not fall** (1066, committed again at 1071 and a third time at
1072, `docs/agent/past/STUDY_193_DESIGN.md`). Start it on 1072 or later, in a new folder, with 192's newest dex
(`dex_192_2026-12-12T16-42-03Z.tar.zst` or one after it) alone in its `import/` before the first start:
`uv run python main.py run --allow-host <host> --study 193`. Stop 192 first (its folder kept). It draws blind on 192's
design as one campaign of 10,000 laws on one new search seed; from N=1,024 a seed of a law runs no shorter than the
law's smaller sizes did (`limits.run_length_floor_from`), and the dex's laws are read again under that rule to
N=16,384 on their record's seeds. Three seeds to classify, six on every class's central law from 1,024 and on a pushed
law from 4,096; R2's law pushed by the design to 65,536; in the blind draw a law that read nothing through 4,096 stops
there and a let-through lasts one size; its dex holds no reading on fewer than three seeds. Send a bundle about 12
hours in and the folder's dex beside it; `python3 tools/study_193_reading.py <bundle> --before <the dex put in its
import/> --before-bundle <192's last bundle>` reads R1 to R7, committed before any start (`study_193_criterion.json`).
Started on the host on 2026-12-12 at about 21:25Z with `dex_192_2026-12-12T20-50-24Z` in its `import/`; closed at 1092
on its dex of 2026-12-16 09:14Z, its heal steps and the last 64 laws of its push list not run. Beside R1 to
R7, `python3 tools/early_gate.py <bundle folder> <the folder's dex> --leave-out dex_192_2026-12-12T20-50-24Z.tar.zst`
reads the dex's gates, committed at 1074 before any of its bundles was read and again at 1076 at the operator's word
before its first bundle was opened (`study_193_dex_gates_criterion.json`, G1 to G4; the first kept as `_1`). Its first
bundle (2026-12-13 09:39Z) is read in `docs/build_notes/BUILD1076_NOTES.md`.

**Study 192, the default explore from empty** (1034, `docs/agent/past/PLAN_1035.md`). With 191 stopped, in a new folder:
`uv run python main.py run --allow-host <host> --study 192`. It draws blind on 190's design and four new search seeds,
nothing in `import/` at the start, so the register starts empty and its classes are the folder's own. Upload
`dex_191v4_2026-12-09T18-49-34Z.tar.zst` on the Dex page when you choose (advised: 12 hours into the blind draw or
later): it is read in as recorded, the same science on this host model, one reading a zone run again on the record's
own seeds and compared chain by chain, and read again to N=16,384, its price said on the Dex page as it is read.
Before the upload, `python3 tools/study_192_reading.py <bundle> --uploaded <dex 191>` says what the folder has already
found of dex 191 by itself, class by class and since when. Send a bundle and the folder's newest dex
(`export/dex_192_*.tar.zst`) just before the upload, about an hour after it, and once dex 191's laws have read to
N=16,384 (the judged one). Its criterion (`study_192_criterion.json`, E1 to E7) was committed before any start.
From 1038 the Campaigns page shows a class the focus has left as completed once its laws are decided and nothing
of it is queued: at rest, not ended. A press on one of its laws, or the focus taking the class again, sets it active
at once; nothing is asked of you, and its laws stay in the study bundle and the dex.

**Study 191, the merge** (1026, moment 1 of `docs/agent/past/PLAN_1026.md`). On 1026, with study 190 stopped, in a new
folder: `uv run python main.py run --allow-host <host> --study 191`. It draws blind on 190's design and four new search
seeds; nothing in `import/` at the start. At about 30 minutes upload `dex_190_2026-12-09T07-20-07Z.tar.zst` on the Dex
page: its 106 laws are read as every law (a dex of 1006 carries no reading of its laws' starts), run again on seeds 6
to 8 to N=16,384 and compared chain by chain: on the host 61 minutes and 8.0 hours of workers' time, all 106
confirmed, the blind draw waiting behind them. Once the Dex page says 190's check has ended, upload `dex_187_2026-12-06T21-43-59Z.tar.zst`
the same way: 376 laws as unverified prior, each run again on its record's seeds and read beside the record, about 71
core-hours by its record's seconds, about 158 and 10 hours on 16 workers at the host's own ratio. On 1026 its laws were
queued and never run once 190's zones had been searched: apply 1027 to the folder (stop 191, apply, start it again);
they start within a minute. A class's central law put on the push list once the zoning is done waits there while a
dex's laws are read again (1028). Send a bundle and the folder's newest dex (`export/dex_191_*.tar.zst`) about an
hour after 187's upload (a progress reading), and again once dex 187's laws have read to N=16,384 (the judged one).
Read by `python3 tools/study_191_reading.py <bundle> --dex <the folder's dex> --recorded <dex 190> --record <dex
187>`. Its criterion (`study_191_criterion.json`, M1 to M6) was committed before any start; M2 reads failing on its
words "dex 190 as recorded" (1026's notes).
