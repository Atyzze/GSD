# Build 918: the register of zones, the check made once only, a law read whole

**Type: a feature build, on the operator's word of 2026-12-01 14:41** ("I basically want there to only be zones")
and of 14:56 ("next build please", with study 183's first bundle and dex, of 13:53Z and 13:45Z). Made on 917. No
frozen source is touched: no score, kind, gate, decision or probe reading of any law moves
(`tools/outputs_of_a_law.py --against` on 917's outputs: nothing changed). Study 183 runs on 916 and is not touched.

## What study 183's first bundle showed

By its criterion it is **not judged yet**: 0 of 8 hold, 0 fail, 8 not yet (`tools/study_183_reading.py`; the bundle
is 68 minutes into the run, the second size just bought).

| what | number |
|---|---|
| the check | 289 laws, 27,642 chains run again, every one the same to the bit, 0 differ; 63 minutes, 16.1 core-hours |
| what the dex gained from it | nothing: 46,174 chains before, 46,174 after |
| "read otherwise than the dex recorded" | 49 of 288 laws, on chains that are the same to the bit |
| laws classed from one seed of three | at least 10 (no standard error on any of their numbers) |
| the classes found (below) | 2,304 start readings, 2,049 settled, 26 outcomes, 6 of them holding 94% |

**The fault behind the 49.** A probe's reading of a graph is fixed by the graph, the seed, the size and the start,
so the same chains cannot read otherwise. They did because `dex_groups.group` took a law's reading the moment its
chains were compared (`dex_check.keep`: its simulations done), while the probes of its last seeds were still
queued, and never took it again. Ten laws carry numbers with no standard error: one seed. For some of the 49 the
whole reading in the bundle is what dex 182 recorded (183's reading was the partial one), for others it is what
183 holds (182's was). Mended in 3.

## What changed

**1. The dex is a register of zones** (`operations/register.py`, contract `gsd-register-1`; the file is
`gsd-dex-2`). `dex.json` holds `zones` and nothing beside them: no law list, no top hundred, no regions, no lucky
list. A zone is one record: its status (mapped, not mapped, parked, or one reading: a lucky hit or a law alone),
its class as the scheme in force named it and the class found for it (5), its term set, its centre, its central
law, its edges at each size, whether a run in this folder read it as recorded, its readings counted by size, and
its laws, each with its make-up and its role (centre, central, member). A zone's central law is one of its laws.
`readings.ndjson.gz` replaces the rungs table: one row a zone, law, size, source and campaign, with its seeds, its
starts, its hosts, what the probes read, and `here` or, where imported, the folder that ran it and the file it came
in by. Two folders of one study are told apart by the folder's own id, not its name. Dex 183 with its folder's
grouping (916's, the central laws classed as laws of their own): 103 zones (45 mapped, 5 not mapped, 48 parked, 5
of one reading) holding 289 laws, 11,412 readings, the 7 at N=1,048,576 and their 168 chains kept; written and
read back, every law, chain and reading is the same. Carried on by a folder on 918, each central law inside its
zone: 98 zones. A dex of `gsd-dex-1` is read as before. `python3 tools/dex.py register <dex>` prints either form.

**2. Written when it changes, and kept 24, 7 and 1** (`dex.keep`, `news`, `prune`). A new register when a zone is
mapped, a push ends, a class is added, a law or a zone is verified here or a lucky hit is listed, at most every ten
minutes; with nothing new, once a day where it was once an hour. In `export/` this study's own copies are kept as
the newest of each of the last 24 hours, of each of the last 7 days, and the last of the month before; another
study's files are never touched.

**3. A law is read when the probes of every seed have ended** (`dex_groups.busy`, `group`; `dex_check.keep`). A law
is judged, and read, only when nothing of it is queued or leased in the analysis queue or the evidence rebuilds. A
reading carries `whole`; one without it (any folder of 916 or before) is taken again once, keeping what was read
one size up. Applied to a running folder this reads its laws again and may move a class.

**4. The check made once only** (`register.mode_for`, `hold`, `one_seed`; `study_seed.seed`). How a dex read in is
taken is decided by what it carries:

| the dex | taken | what runs |
|---|---|---|
| the same science, every host it names this host model, its laws' readings recorded | **as recorded** | nothing; a zone's centre when the zone is chosen |
| the same science, another host or none named | **one reading a zone** | one law of each zone to 4,096, compared with the record |
| another science, or no reading recorded (an older dex) | **every law** | as before |

A recorded reading made from one seed (no number of any start carries a standard error; 10 of dex 183's 282) is
not taken: its law is run again and read whole, with the laws the record holds no reading of (7). So of dex 183's
289 laws 272 are held and 17 run, minutes where the check took 63.

A law taken as recorded is held in the dex's campaign and never proposed to the fleet (its verdict "carried"); its
class comes from the record. `zone_search.advance` no longer needs the centre's own runs in the dex's campaign: it
stands on the record, buys the centre with its steps in the edges' campaign as it always did, and notes whether
that reading matches the record (`register.note`). **Verified here** is a chain the same to the bit or, where bits
may differ, each probe within its tolerance of the calibration table; a reading that does not match is one more
reading of the zone's range, listed with where it differs, and nothing recorded is rewritten. The Dex page's
**verify again** buys one reading of every zone not yet read here, whole, in the campaign the zones' steps run in;
no law's state is moved for it. The central laws of the zones a register
brings are readings inside their zones: not classed, not offered as zones of their own. The plan's `search.check`
forces any of the three.

**5. Classes found, not named beforehand** (`operations/universality.py`: `found`, contract
`gsd-classes-found-1`; criterion `resources/readings/classes_found_criterion.json`). The observables are fixed: what
a start ends as, and d_s, d_V, d_w. Two readings are one **outcome** when the word is the same and each exponent
is read on both or neither and within the calibration's tolerance or three standard errors. A start counts only
where its word holds at its two largest sizes; the rest is unsettled and in no outcome. A zone's class is the
outcomes its settled starts reach. On the calibration table, criterion first, the rule finds one outcome a
dimension (the ring; the three 2D lattices; four 3D; three 4D) and the carpet and the tree apart. On dex 183:

| outcome | readings |
|---|---|
| a graph no probe reads | 1,268 |
| nothing left | 226 |
| a lattice kept at (2.89, 2.98, -) | 180 |
| a lattice kept at (1.99, 2.06, 2.03) | 103 |
| a line at (0.97, 1.00, 2.00) | 84 |
| full, at the cap | 70 |
| 20 more, changed lattices and a 4D lattice kept at 18 | 118 |
| unsettled | 255 |

The 102 zones reach them in 43 combinations, 71 if which start reaches which also counts. It is recorded in the
register and shown on the Dex page; **nothing acts on it**: the zones are chosen by scheme 916's classes as before.

**6. The two read-outs missing at N=16,384.** The controller's loop passes over the push campaign and the edges'
campaign before the engine's pass, and `kappa_seconds.scan`, which fills both the curvature's timing and "most
used", ran only inside that pass (`services/controller/main.py`). It now runs for those campaigns too. This is
also why study 182's curvature timings stopped at 16,384.

**7. The Dex page.** One bar where there were two (the grouping costs no run and always followed the check); how
the dex was read in, how many zones were read again here and how they read, the button; the register's counts;
the outcomes and classes found.

**8. Home's empty size** (asked 16:39). A row of Now researching that had ended kept the place that names its
size while it folded away, so the row still running under it showed none; a folding row no longer counts.

## What it does not do

- **No ETA from the record's own timings**: the record holds each chain's seconds on the host; 919.
- **The Top page still lists this folder's own runs**; the deepest recorded, verified and read otherwise is 919.
- **The fleet ladder's budget and most used stay two columns**; one column of 5/50/95/max/limit is 919.
- **A zone's search steps are not in the register**: its edges and box are, the laws its lines ran stay in the
  study's bundle (15,000 in study 182).
- **A found class steers nothing.** A class is the outcomes a zone's starts reach, whichever start (the
  operator, 16:27, of the two put to them).
- **A zone searched again from its own central law** (one on dex 183) is kept as a region alone beside the zone
  its central law belongs to, not as that zone's second search.
- **Nothing on a host has run it.** The check made once only is tested on a real database with the controller's
  own pass, not on 289 laws.

## For the operator

- **Study 183**: let it run out on 916. Applying 918 to its folder reads its 288 laws again from whole data, may
  move a few classes mid-zoning, and from then on writes the register.
- **The next study, 184, is not designed here** (2026-12-01 16:27: "no rush for study 184 [...] ill send the
  final dex"): it is designed from 183's last bundle and dex. On 918 a folder with a dex of your host in `import/`
  reads it in as recorded: no check but the few laws above, the second size bought only for laws the dex holds no
  reading of at 16,384, then the zones. A design that names no seed draws one for each blind batch at its start.

## Acceptance, line by line

`R` is `tests/integration/test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres.py`,
`U` is `tests/unit/test_the_register_holds_zones_only_each_with_every_reading_by_its_size.py`.

| what | where it is held |
|---|---|
| a dex written and read back, each reading with its size and whether it was run here | `U`; `tests/integration/test_the_zones_are_searched_one_after_another_and_carried_in_the_dex_postgres.py` |
| a dex of this host and science read in with no law run again, a zone still searched, verify again | `R` |
| another host: one reading a zone; a reading of one seed run again; an older dex read as before | `R`, `U` |
| a law read only when its probes have ended, an earlier reading taken again | `tests/integration/test_a_law_is_read_only_when_the_probes_of_every_seed_have_ended_postgres.py` |
| written when it changes, kept 24, 7 and 1 | `tests/integration/test_a_dex_is_read_again_law_by_law_to_its_level_postgres.py` |
| classes found, on the table's known answers first | `tests/unit/test_classes_are_found_by_what_the_instrument_cannot_tell_apart.py` |
| the timings of a campaign no engine pass runs on | `tests/integration/test_kappa_seconds_postgres.py` |
| the Dex page, Home's sizes | `tests/ui/dashboard_smoke.js` |
| no score, kind, gate or decision of any law moved | the gate's science freeze; `tools/outputs_of_a_law.py --against` |
| the full lane green | the Verification below |

## Verification

4447 passed, 41 skipped in 1176.36s (3 lanes at once)
