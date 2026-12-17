# The cleaning road, after the numbers are locked

Status: not built; waits on study 192's numbers being locked (`docs/agent/past/PLAN_1049.md`, decision 5); not built; moved from `docs/ROADMAP.md` at 1050

The operator, 2026-12-10 17:58: "Ill want to do a deep deep extreme clean later on, but not before we've locked in
all the science numbers on our latest dex in a clean study, only then, can we start to optimize/clean the hell out of
it as our core functionality will be self validating afterwards"; and at 18:27, of a claim that held four hours:
"stuff for on the cleaning road map". Found so far, each to be measured before it is changed:

* **One claim with liveness for every claim.** The dex's write named its process only from 1039; the merge of dexes
  (`dex_press`, still a thread of the API process), the study's report runner (`quiet_report`, its own `_alive`) and
  the folder's pid files each keep their own; four `_alive` helpers (`folder_guard`, `quiet_report`, `leftovers`,
  `dex_writer`) do one thing.
* **No heavy work in the API process**: the merge press, and any other work a thread of the API does at length.
* **What a study holds per campaign**: a report cycle and a bundle part for each of 191's 221 empty campaigns; each
  campaign's evidence fetched again; the per-law campaigns 1014 to 1038 made.
* **The controller's loop**: what it does inline each pass at hundreds of campaigns (the dex's write left it at 1039).
* **The files at their limits**: `focus.py` at the 100 KB ratchet, the API's `build_handler` near its bound.
* **The P0's last items** (`docs/agent/CERTIFIED_READINGS.md`): C9's trend panel; dex v4's whole end-of-run record per
  seed and sizing path, the rule in its manifest, its heal words; the raw values of refused seeds in the per-seed
  readings table; T1 pressed on the host.
* **The jobs at the smallest sizes** (the bundle of 2026-12-11T09:22:44Z): at N=64 and 256, 33,678 jobs spent 16.4 of
  their 20.9 wall-hours outside the chains, about 1.4 seconds a job for 0.05 to 0.07 seconds of chain.

**Measured at 1087, on 193's bundle of 2026-12-15 09:26Z, nothing changed by it:**

* **The jobs at the smallest sizes**: at N=64, 39,790 jobs took 26.65 wall-hours, 10.04 of them in their chains
  (2.41 s a job against 0.91 s of chain); at N=256, 32,362 jobs took 21.39 wall-hours, 9.35 in their chains (2.38 s
  against 1.04 s). About 28.6 hours of 193's 546.9 core-hours (5.2%) are spent around the chains at these two sizes:
  the start of a job, its reading and its record, not its moves.
* **What a study holds per campaign**: 58 campaigns, 26 of which never held a job; each still has a report cycle and
  a bundle part.
* **The `_alive` helpers**: three remain (`folder_guard`, `quiet_report`, `leftovers`; `dex_writer`'s is gone), and
  they do three different things: a signal 0 that counts a process it may not signal as alive; a signal 0 that reaps
  its own child and counts a zombie as gone; a read of `/proc` that counts a zombie as gone. One helper would need
  their callers to agree first on what a zombie and a foreign process are.

