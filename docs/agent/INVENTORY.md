# The inventory: every primitive and name in use at 944

Written at 944 for the overhaul the operator asked for on 2026-12-03 (`docs/agent/NEXT_BUILD.md`, "Where to begin").
It lists what the code holds today and where, so a design can map each one to a new home or retire it. It is not
read first; read it before you design.

## The rows the database holds

`graph_scale_dynamics/resources/schema/schema.sql` makes about fifty tables. The ones the science runs on:

| table | one row is | written by |
|---|---|---|
| `campaigns` | a campaign: its spec (ladder, policy, sampling contract, budgets, design) and status | `operations/campaign_control.py` |
| `candidate_specs` | a law: its canonical spec, hashed to its id (`dsl/dsl.py`, `fingerprint`) | `db/repo_candidates.py` |
| `campaign_candidates` | a law in one campaign, its state there (`domain/model.py`, `CandidateState`) | the decider, `push_ladder._held` |
| `candidate_state_history` | a law's state changing in one campaign | `db/repo_candidates.py` |
| `jobs` | one seed of one law at one N in one campaign, **all its starts' chains**; kind `simulate` or `analyze` | `scheduling/job_creation.py` |
| `attempts` | one try of a job: its worker, peak memory, seconds, exit | the worker |
| `artifacts` | a blob a job wrote (the envelope with every chain's graph) | `artifact_store/` |
| `analysis_queue`, `analysis_attempts` | the probes of one job's graphs | the analyzer |
| `measurements` | one seed of one law at one N in one campaign, read: its metrics JSON | the analyzer |
| `rung_summaries` | one law at one N in one campaign, its seeds summed | the evidence rebuild |
| `engine_decisions`, `engine_decisions_latest` | the decider's word on one law at one size: rule, gate, facts, inputs | `decisions/` |
| `proposal_draws`, `proposal_exposures`, `proposal_assessments` | how the blind search drew a law | `db/draw_ledger.py` |
| `four_rung_phenotypes` | a law's reading over the base block | the evidence rebuild |
| `events`, `campaign_events` | what happened, for the pages and the reports | many |
| `control` | named flags: one JSON value a key (the focus state, the fleet mode, worker counts, ...) | many |

**What no table holds.** A chain (one start of one seed) is not a row: the eight chains of a seed live inside its
job's envelope blob, and their facts reach a table only in a study bundle's `tables/chains.ndjson.gz`
(`reporting/study_tables.py`). The study itself is not a row either: the focus state is one JSON flag in `control`
(`operations/focus.py`, `load` and `save`) with about 45 keys: `study`, `plan`, `campaigns` (the part letters to
campaign ids), `contenders`, `current`, `aside`, `zones`, `regions`, `names`, `pushed`, `pushed_done`, `push_side`,
`depth_now`, `events`, `scouts`, `seeds`, `types`, `universality` and the rest.

## The words for one thing

**A law's behaviour has seven names.** The page and the code call it:

| word | what it is | where |
|---|---|---|
| phenotype | a law's kind, name, form and type at its highest reading | `observability/law_status.py` |
| kind, form, type | parts of the phenotype (`ring`, `line`, `settled`, ...) | `observability/law_status.py`, `law_kind` |
| class | the eight starts' conditions as letters (F, e, K, L, A, ·) and a name; a K-code | `operations/dex_groups.py`, `law_place.class_of` |
| zone | a region of the law space around a central law, its edges found by stepping each parameter | `operations/zone_search.py`, `docs/agent/ZONE_MAP.md` |
| region ("GG region") | the zone a law is placed in on the map | `operations/focus.py`, `place_of`; state `regions` |
| four-rung phenotype | a law's base-block reading | table `four_rung_phenotypes` |
| scores | "recorded" (probes that settle between sizes) and "makes" (what the law makes or changes) | `observability/law_score.py`, `law_place.scores_of` |

The operator's word for all of it is **class** (2026-12-03): a class of behaviour, its laws its members.

**A set of laws run together has four names**: study (a numbered run of the fleet, `operations/study_design.py`),
campaign (a row of `campaigns`), part (a letter of the focus: N neighbourhoods, S more seeds, E edges, D depth,
P the push, V a dex verified; `focus.campaign_specs`) and batch (the blind search's four campaigns). A campaign is at
once a set of laws, the rules they run under (its spec) and a unit the fleet's mode lets run or not
(`operations/modes.py`). The operator's word is **batch**.

**A law's identity is split by campaign.** The same law id is a row of `campaign_candidates` in every campaign it is in,
with a state in each (it can be `DONE` in one and `EXTENDING` in another) and its own measurements in each. The pages
join them when they are read: `services/api/law_elsewhere.py` draws each size from the campaign with the most seeds, and
since 944 joins the campaigns that ran the same chains; `operations/kept_runs.py` counts a seed run elsewhere toward a
push. That a seed number in two campaigns is the same chains (the random streams are keyed by engine, law, N and seed,
`engine/engine.py`, `stream_context`) is nowhere modelled: 944 compares job specs to find it.

**Its names.** A law is shown as `S185-C2-G1822` (study, campaign, the ordinal of its first graph there,
`operations/law_code.py`), as `S185-Z33-G0` (its zone and place in it), by its hash, and in the dex by its source.

## The run of one seed

A job runs **every start's chain of one seed in one process**, one after another, keeping each finished graph until
the seed ends (`engine/chains.py`, `run_chains`). The starts are `empty`, `given` (shown as random: a graph at a mean
degree drawn for the law under the cap, `measurements/random_starts.py`) and the lattices square, triangular, cubic,
bcc, fcc and tesseract (`measurements/starts.py`; honeycomb declared, not run). **The chains are tied**:

* when the empty chain reaches the mean-degree cap, the chains after it are skipped (`run_chains`, `ended_by`);
* the twin certificate (`scaleflow/one_shot.py` with `scaleflow/equilibration.py`) decides for every chain
  of the seed at once whether the seed runs twice as long (the sweeps multiplier, up to its cap);
* the work budget is counted over the seed's chains together (`run_chains`, `spent_so_far`).

The operator's direction (2026-12-03 14:21): each start its own island under the same rules, the twins compared
afterwards as a reading, not a control.

**What a seed costs.** Its memory is the process's peak, all eight graphs held (`attempts.peak_rss_bytes`); its time
is kept a chain (`timing.chain_seconds` in the envelope); its work in units of `scheduling/limits.py`. In 185's bundle
at N=65,536 the largest start's graph was about 28% of the eight together, fcc and triangular about 6 and 4.3 edges a
node against square's 2.3, and fcc about 34 s a seed against empty's 12 s.

## Who decides what runs

| layer | decides | where |
|---|---|---|
| the decider | a law's next size in a campaign: extend, hold, stop; its gates | `decisions/engine.py`, `decisions/gates.py`, `db/decision_store.py` |
| the focus | the study's parts, the zone in focus, the push list | `operations/focus.py` (about 1,900 lines), `zone_search.py`, `push.py` |
| the push ladder | a pushed law's rungs, three seeds each, in part P | `operations/push_ladder.py` |
| the fleet's mode | which campaigns may run now: push, zone or blind | `operations/modes.py` |
| lanes, shares, work groups | the order inside a mode | `scheduling/work_groups.py`, `services/worker/main.py` |
| yields | a run stopped, saved, for the mode, a lane or a press | `db/lane_yield.py`, `scheduling/pressed.py` |
| memory | what fits beside what: claims, holds, the push's room and reserves | `scheduling/memory.py`, `memory_hold.py`, `operations/push_reach.py` |

## The folders

`operations` (83 modules, about 22,700 lines) and `research` (93, about 17,000) are where the appending went;
`observability` (45), `scheduling` (26), `decisions` (18) and `measurements` (21) follow. The frozen science sources
(`tests/fixtures/science_freeze.json`, 78 files) are what changes a reading; the rest is how the fleet runs and shows it.

## What 185 is, as a reference

Study 185 ran on 942 and 943: four blind batches, the zone search, the depth part, a dex verified and the push. Its
bundles (`study_185_2026-12-03T10-22-15Z`, `dex_185_2026-12-03T09-20-22Z`) hold every decision, chain, draw, law and
rung as tables (`tables/README.json` in a study bundle), and `tools/replay_bundle.py` replays every decision from them.
A new design reads them to set the numbers 186 must reproduce.
