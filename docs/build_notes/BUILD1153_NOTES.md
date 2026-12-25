**Type: a mend of what study 204 reads, a new line on a law's page, and which dex goes first. No study's runs change; a run that ends above 1,024 nodes from this build on says which surface it is.**

# Build 1153: a sheet is named at any size, and a law's page says what its runs became

## Study 204 needs this build

- **What was wrong in 1152**: a run's last graph was read for a closed sheet to 1,024 nodes only. A run of 204 that ended at 4,096 would have said "not read", and the reader would have counted a perfect sheet there as none: H4 could never hold.
- **Now there is no limit** (the operator, 2026-12-25 09:50: "Why even have a limit?"). One was needed for Klein bottles only: their shortest way round was looked for from every node. One pass over the graph tells it now:

| one ended run | torus, before | torus, now | Klein bottle, before | Klein bottle, now |
|---|---|---|---|---|
| 4,096 nodes | 0.2 s | 0.1 s | 36 s | 0.1 s |
| 32,761 nodes | 2.0 s | 0.7 s | about 40 min (worked out) | 0.7 s |
| 1,048,576 nodes | 76 s, 3.6 GiB | 34 s, 1.8 GiB | weeks (worked out) | 30 s, 1.8 GiB |

- **The same answers**: 1,584 small graphs, 1,060 of them tori or Klein bottles, straight and slanted, read both ways, none apart. The old way stays in the tests as the check.
- **204's design and bars are untouched**; none of its runs had been made. A folder begun on 1152 takes this build over it. Only runs that ended at 4,096 before that stay "not read".

## What a law's runs became, on its page (the operator, 2026-12-24 21:31)

Under the law's class there is a line **surfaces**: for each size, how many ended runs are closed sheets, and which: tori, Klein bottles, others, several sheets apart, none, each with its Betti numbers. Pointing at one says from which starts, and how many steps round and long. On a trial folder with `a283415b`:

| nodes | ended | what they are |
|---|---|---|
| 64 | 24 | 22 tori, 2 Klein bottles |
| 256 | 5 | 2 tori, 3 times two sheets apart |

It is told from the links alone, for studies 202, 203 and 204, whose runs write that report. It has no vote in a class or a score. The dex's own page and its classes do not have the words yet.

## A dex you put in goes first, at once (pull request 189)

The operator, 2026-12-25 01:05, asked whether the newest dex should go first: "hmm ,yes that is what leads to most responsiveness". A dex put into `import/` while another is being checked waited for that check to end. It is read in at the next look now, and its laws go first; the other's runs are saved and go on after them. The first zone is chosen once every dex is checked, so a second dex puts that off. It takes the place of one dex at a time (1027).

## What moved

- New: `operations/surfaces.py`, two test files. Changed: `research/closed_sheets.py`, `operations/run_window.py` (the page of a run under way names its surface above 1,024 nodes too, where it draws no graph), `services/api/focus_route.py`, `resources/ui/candidate.html`; from 189 `operations/dex.py`, `operations/dex_check.py`, `resources/ui/map.js`.
- No science source, pin, schema or committed reading.

## Verification

6061 passed in 2651.60s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.77s (0:03:03)
