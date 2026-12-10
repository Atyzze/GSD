# Build 1030: a seed runs once, whichever campaign asks

**Type: where a run is made, at the plan of 1026 (its fifth row; 1025's 1026)**. Made on 1029. No engine, no schema,
no frozen source (nothing under `decisions/` moves); no output of a law moves: a kept run is its twin's run, the same
artifact read by the same measurement ("the seed makes the chain, not the campaign": two campaigns of one law on the
same seeds read to the bit). It changes where a law's runs are made, so its PostgreSQL tests came first and it was
started in the sandbox.

## Why

In 190's last bundle 466 seeds were asked for by two campaigns; 447 ran the very same chains twice (the same moves,
final edges, multiplier and work units), 19 were longer chains; 417 were asked after the first had ended, 49 while it
was queued or running; 3.2 of 273 hours. Most were a blind batch's laws bought again by the zone's edges (campaign 7)
and on more seeds (6). In 191's first bundle: the push and a class's campaign (15), two edges campaigns (10), a blind
batch and the edges (4). The push alone counted a law's seeds run elsewhere (`kept_runs`, 944).

## What changed

- **A seed is run once, whichever campaign asks** (`kept_runs.keep`, `JobStore.keep_job`): at the one place runs
  are made (`job_creation.enqueue_simulation_rung`), a run whose twin (the same law, size, seed and replicate on the
  same chains, `kept_runs.chains_key` as the push compares them) is done and measured in another campaign is written
  into the campaign that asks as its own: its job done with the twin's artifact (its spec naming `kept_from`), its
  chains, its measurement and evidence audit, its analysis done and its evidence rebuild queued. No engine runs, and
  the analysis is not run again (the analyzer evicts a run's raw body once measured). A kept run counts as made, so
  the decider goes on as after a run.
- **A run asked while its twin is in flight waits for it** (`kept_runs.asked`, `JobStore.wait_for_twin`, the job's
  `next_attempt_utc` ten minutes ahead, renewed): while its twin runs, or is done and not yet measured, and, of two
  twins only queued, the one the fleet's order serves later (`modes.here`'s campaigns, then the older first), for at
  most two hours, so a leading campaign never stalls on another's queue. The controller's tick "the kept runs"
  (`kept_runs.sweep`, once a minute) keeps every queued run whose twin is measured and renews the waits; only a queued
  job is ever changed, so a run a worker has taken runs on.
- **How often each seed ran**: `kept_runs.runs_of` (its jobs, its runs by a successful attempt, those kept, the
  campaigns that asked).
- **A law is put into a campaign one way** (`campaign_laws.put`): `register.hold`, `standing_controls`,
  `push_ladder._held`, `study_design`, `study_map._insert`. The proposer's three keep their own: it admits the laws it
  draws as drawn, with their lineage and audit sample, and normalizing them again could move an id.

## The rehearsal

Study 191 on this tree in a schema of its own, two workers; seven to eight minutes in, a second campaign, a copy of
batch 1's spec, was given the laws batch 1 had begun (32). **The first start** (17:17Z, the twin kept when done and
measured, a queued twin kept by the sweep): by 17:56Z 108 seeds asked by both campaigns, 93 kept, all 31 laws at the
same latest decision in both, but **15 ran twice**: longer chains both campaigns had asked within a minute, both
queued for 24 minutes and taken by the two workers 10 to 20 seconds apart, before the first was measured. Hence the
wait of a run whose twin is in flight. **The second start** (18:26Z, this build): by 19:00Z
111 seeds asked by both campaigns, **111 kept, none run more than once**; the 15 longer chains both had asked again
ran once, in batch 1, while the second campaign's waited for them and were kept; its 90 runs at N=256 were waiting for
their twins, queued in batch 1; all 32 laws at the same latest decision in both campaigns.

## Left

- The push still reads a seed in flight elsewhere where it runs (`kept_runs.elsewhere`); with the kept runs a done
  twin is now written into the push's campaign too. Folding the two is left for when the push is next touched.
- A run whose twin has only been queued for two hours, in a campaign the fleet serves first, is let go and may run
  beside it. The numbering race of `insert_candidate` (two writers at once, `candidate_number` taken twice) met
  while rehearsing is the repository's own and is left as it stands.

## The tests

- `tests/integration/test_a_seed_runs_once_whichever_campaign_asks_postgres.py`: a seed done and measured in one
  campaign is kept in the next that asks (no attempt, its measurement, chains and analysis its own, its rebuild
  queued), one whose twin is not yet measured is kept by the sweep once it is, and each seed asked by two campaigns ran
  once; a run on other chains, or one a worker has taken, is not kept.
- `tests/unit/test_a_law_is_put_into_a_campaign_one_way.py`.
- Every PostgreSQL test that drives where runs are made (50 files, 127 tests) passes unchanged.

## Duplicates folded

Five ways of putting a law into a campaign, now `campaign_laws.put`; the push's counting of seeds run elsewhere made
the rule of every campaign.

## Verification

5178 passed, 41 skipped in 1570.48s (3 lanes at once)
