# Build 1033: the early gate, replayed and measured

**Type: a reading, at the plan of 2026-12-09 21:16** (`docs/agent/PLAN_1031.md`, its third row; the operator at
20:03, "after enough hits, we should try and make a dynamic gate for those kind of chains to see if there is to gain
from pre filtering them without filtering out the potential others, can we refine the detail on the branch without
making it bigger"). Made on 1032. No engine, no schema, no frozen source, no decision changes; no output of a law
moves; nothing the fleet runs changes (a reading kept at each write of the folder's dex). Decision 3 of 21:16: the
gate holds laws in 192 only if its replay misses nothing; the one setting that missed nothing was found by looking at
both replays, so 192 runs it measured and tests it on laws neither replay saw.

## What changed

- **The early gate** (`research/early_gate.py`, `tools/early_gate.py`): a law's eight words at N=1,024 are its
  pattern, or the words at 256 and 1,024, or those in its term set (which terms it has and whether it runs at zero
  temperature). Laws are taken in the order their 4,096 reading came. Once a pattern has been followed to 4,096 by
  enough laws (20 or 50), all or nearly all reading the same there (97%, 98% or all), the gate would hold a law that
  shows it and not run it on. Its let-through is the one rule of `decisions/gates.py`, read and not edited: a tenth of
  such laws go on all the same, drawn by the one die (`gates.die`, gate `early_word`), a hundredth once a hundred in a
  row read as told, a tenth again after one reads otherwise. The gate learns only from laws it let on. A held law
  whose 4,096 word is not the one told is a miss; a word that only held laws show, never one let on, is hidden.
- **Measured only**: nothing is held. At every write of the folder's dex, `dex_written` carries `early_gate`, read
  over the dex's own laws (its readings at 256, 1,024 and 4,096), and the Dex page says it under the compression
  ("The early gate, measured"): each setting's laws held, hours spared, misses and hidden words, and the laws the
  chosen setting would have missed.
- **The chosen setting** (`early_gate.CHOSEN`): the words at 256 and 1,024 in the term set, 50 laws all alike. It is
  the one that missed nothing on both replays below.

## The replay on 190 and 191

Every law of each bundle read at both N=1,024 and N=4,096 (`class_prediction.words_of_bundle`); hours are the wall
seconds of every run at 4,096 and above (`tables/runs.ndjson.gz`). 190's bundle of 07:21:32Z: 2,936 laws, 175.3 hours.
191's of 18:56:03Z: 948 laws, 58.8 hours.

| pattern | laws to settle, alike | 190: held | 190: hours spared | 190: missed (hidden) | 191: held | 191: missed (hidden) |
|---|---|---|---|---|---|---|
| words at 1,024 | 20, 97% | 1,762 (60%) | 81.6 (47%) | 60 (11) | 154 (16%) | 17 (4) |
| words at 1,024 | 50, 98% | 957 (33%) | 46.3 (26%) | 29 (5) | 31 (3%) | 7 (0) |
| words at 1,024 | 50, all | 52 (2%) | 1.0 (1%) | 2 (0) | 0 | 0 |
| at 256 and 1,024 | 20, 97% | 1,554 (53%) | 76.3 (43%) | 52 (13) | 135 (14%) | 6 (3) |
| at 256 and 1,024 | 50, 98% | 1,303 (44%) | 68.9 (39%) | 43 (9) | 40 (4%) | 2 (0) |
| at 256 and 1,024 | 50, all | 34 (1%) | 0.4 (0%) | 2 (0) | 18 (2%) | 0 |
| at 256 and 1,024, in its term set | 20, 97% | 297 (10%) | 8.0 (5%) | 11 (0) | 85 (9%) | 1 (1) |
| at 256 and 1,024, in its term set | 50, 98% | 131 (4%) | 2.9 (2%) | 3 (0) | 21 (2%) | 0 |
| **at 256 and 1,024, in its term set** | **50, all** | **94 (3%)** | **1.8 (1%)** | **0** | **18 (2%)** | **0** |

On dex 191 itself (257 laws read at 256, 1,024 and 4,096, `tools/early_gate.py dex_191v4_...`), no setting misses:
the dex holds zones' laws, read on the same seeds, which turn less.

What it says:

- **There is a lot to gain, and it is not free.** In 190, holding at 1,024 every law whose pattern 50 laws had shown
  98% alike spares 39% of the hours at 4,096 and above, and misses 43 of the 1,303 laws held (3.3%), 9 of their 4,096
  words seen in no law let on: those behaviours would not have been seen at all. Most misses are laws dark on every
  start at 1,024 that at 4,096 fill the graph from empty or random; some make a line.
- **A finer pattern does not make the gate cleaner, only smaller.** Adding the words at 256 and the term set cuts the
  misses (43 to 3) by cutting what is held (1,303 to 131): misses per law held stay near 3% (2.3 to 3.7% wherever
  enough are held to count). A law's turn between
  1,024 and 4,096 is not told by its early words or its terms; it is what the size itself shows.
- **What missed nothing holds little.** The one setting with no miss on either replay spares 1.8 of 190's 175.3 hours
  (1%). It was chosen by looking at both, so it is a hypothesis, not a result: 192 measures it on its own laws.

## The tests

- `tests/unit/test_the_early_gate_says_what_it_would_have_held_and_missed.py`: a pattern is not held before its
  hits; a settled pattern is held save the laws the one die lets through; a law that turns after its pattern settled
  is a miss and its word hidden unless a turned law was let on; the finer pattern and the term set split what the
  coarse one holds together; the share falls once a pattern holds and rises after it turns; the reading is measured
  only and says so.
- `tests/ui/dashboard_smoke.js`: the early gate drawn on the Dex page; the PostgreSQL test of a folder's write: the
  flag carries it, measured.

## Verification

5191 passed, 41 skipped in 1507.44s (3 lanes at once)
