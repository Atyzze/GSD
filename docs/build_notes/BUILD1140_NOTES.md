**Type: how a law ends told from its terms before it runs, in shadow; which terms make each class and each end, and which were never seen to. Nothing is decided by either. No reading moves.**

# Build 1140: ends told, and the terms that make them

The operator, 2026-12-22 20:03: "did we ever specifically look yet if we can predict from the law terms/coupling-ratios which favor what out come ... what terms are able to make this class and what terms have
never been seen to make this?" The eighth of the ten builds. No schema change; it goes over a running folder.

## What changed

- **A law's page tells how each start will end, before it runs**: the row "told", under "on paper". Where every single move costs energy at zero temperature it is certain. Otherwise it is what most of the nine classed laws
  nearest to it ended as, and the mouse-over names them. Once the start has ended, the row says whether it came as told.
- **Each class's page says what makes it**: the terms every one of its laws holds, the ones it holds oftener than chance, and the ones never seen in it, each with how many chance would give.
- **Under the classes on the Dex page two lists open**: every term with the ends it makes and never made; and how often the telling is right, start by start.
- **A folder keeps the count by itself.** Each time it writes its dex, the laws classed since the last one are told by the laws that one held and set beside what they did.

- **A folder's own archive is its log** (the operator, 2026-12-23 11:49: "log and dex, dex and log, short, catchy"). The part of the System page that said "This study, as it ran" is **Log**, its button **make the log**, its file
  `log_<study>_<time>.zip`. What a folder did on its machine is in its log; what is known of the laws is in the dex. The numbered studies keep their name, and older `study_...` archives still read and stay listed.
- **Study 196 is read and closed** (`docs/agent/past/STUDY_196_READING.md`): Q1 to Q6 hold, no law grew more than a line from nothing, and the seeds of a start end the same way in all but 0.4% of the starts at N=4,096, so classes ask
  for no new rule.

## Measured on dex 195

Every law with a class (921) was told from the laws of **other terms** than its own. The starts that were not read are left out.

| | right |
|---|---|
| all starts | 5,026 of 6,105, 82% |
| always saying each start's commonest word | about 46% |
| where it is certain | 697 of 697 |
| where nine tenths of the nearest laws say one word | 2,905 of 3,111, 93% |
| all of a law's starts | 481 of 921 |
| all starts, laws of the same terms allowed | 5,401 of 6,105, 88% |

By start it goes from 72% (fcc) to 95% (empty). The outliers of the study of dex 195 are told worse, as they should be: the laws that never rest at 39 of 75 starts, the ones far from every other law at 144 of 249; the 13 late endings at 17 of 19.
How near two laws are was set on these same laws, so the count a folder keeps on new ones is the test that matters.

**The terms and the ends**, by sets of terms (397 of them; laws of one set are near copies):

- The triangular lattice stays where induced squares cost: 52 of the 57 sets that keep it, 11 by chance.
- Bcc stays where squares are paid for (39 of 93, 14 by chance), and never where induced squares cost (0, 16 by chance).
- The random start hits the cap where unequal neighbours cost: 15 of 22, 4 by chance. Fcc does where overlapping squares are paid for: 28 of 44, 5 by chance.
- A cost on being far from a degree all but bars an empty end from the random start: 2 of 134, 32 by chance.
- Of the 182 classes 6 have a term said for or against them; the rest have too few sets of terms. What makes an end is told by many more laws than what makes one class.

**The locality and the share of swaps told nothing more** about the end once the terms and the temperature were known, by this measure. That is no proof that they do not matter: another study changed only the moves of 190 laws and 176 behaved otherwise.

## Code

- `research/ends_told.py`, `classes/links.py`, `operations/ends_shadow.py`, `tools/ends_told.py` (new). `classes/pages.py`: `gsd-class-pages-4`. `operations/dex.py`, `operations/law_place.py`: they are kept and shown.
- `resources/ui/classes.js`, `resources/ui/candidate.html`; `resources/ui/index.html`, `resources/ui/app.js` and `reporting/study_bundle.py` for the log.
- `resources/readings/studies.json`: 196 closed; `tests/fixtures/committed_readings.json` moved with it.
- Tests: `test_how_a_law_ends_is_told_from_its_terms_before_it_runs.py`, `test_which_terms_make_an_end_and_which_were_never_seen_to.py`, page checks named 1140.

## What the operator decides

Nothing new. It comes with 1141 and 1142, in one pull request.

## Verification

It had no gate of its own: it is released inside 1142, whose gate ran on 1140, 1141 and 1142 together (`docs/build_notes/BUILD1142_NOTES.md`).
