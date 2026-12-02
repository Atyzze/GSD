# Build 936: the classes compressed, and the keepers read on paper

**Type: a reading build, on the operator's words of 2026-12-02 16:03** ("I do think we should try to compress the
(universality?) classes/zones as best as possible [...] or instead focus more on analysing what predictive patterns
there are to find that can be applied in the blind search as a kind of gate?") and their go of 10:08. Made on 935.
Two tools that read a dex and one criterion committed before either reads a law outside 184's dex. Nothing a folder
does moves: no source a study runs, no frozen source, score, gate, reading or decision.

## What was asked, and what was not done

* **Compress the classes**: a zone named by its role and the lattices it keeps; every unread start named.
* **A predictive pattern for a gate**: which lattices a law keeps, read from its energy with no run, scored on 184's
  dex and judged on laws it was not chosen on.
* **Not made here**: a gate. The criterion is judged on the first dex of study 185 or 186; a gate comes after a
  pass, with a share let through. The consolidation planned as 936 is now 937.

## What changed

* **Compressed classes** (`operations/compressed_classes.py`, `tools/class_compression.py`): a zone's role from its
  central law's start words that hold at the two largest sizes: makes a line, changes a lattice, turns a lattice into
  a line, keeps a lattice, keeps nothing; and the lattices it keeps. An unread start is a random graph at its degree
  (one piece, its reach within 1.5 times a random graph's), in pieces, or unread otherwise.
* **The keepers on paper** (`operations/paper_keepers.py`, `tools/paper_keepers.py`): every move a law proposes from
  one node of each lattice priced by the engine's own energy model; at zero temperature a lattice no move lowers or
  holds is a strict minimum, kept for ever. Three rules, each scored against the dex's recorded states.
* **The criterion** (`paper_keepers_criterion.json`, Q1 to Q3), judged by `tools/paper_keepers.py --new-since`.

## What 184's dex reads

| reading | 184's dex of 14:11Z |
|---|---|
| zones, groups of role and kept lattices, register classes | 116, 30, 44 |
| by role | keeps a lattice 69, changes a lattice 26, makes a line 11, turns a lattice into a line 6, keeps nothing 4 |
| unread starts | 1,433: a random graph at its degree 1,032 (72%), in pieces 254, otherwise 147 |
| strict minimum on paper, kept on the fleet | 122 of 123 (99.2%), finding 38% of 323 kept |
| no add or swap downhill or level | 178 of 183 (97.3%), finding 55% |

The kept lattices the paper does not call are kept while the law thins or thickens them to its degree ("thinned",
"thickened" in the record): a lattice a law dilutes still reads as itself. The one strict minimum the fleet did not
keep, 55b19e8f84b8 on bcc, emptied.

## What moves

* `tests/fixtures/committed_readings.json` gains one line, the hash of `paper_keepers_criterion.json`.
* No source a folder runs.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a lattice no move lowers or holds is a strict minimum; a move downhill or level is said; a move the mix never proposes is not priced; above zero temperature nothing is called kept | `tests/unit/test_a_lattice_is_kept_on_paper_where_no_move_lowers_its_energy.py` |
| each rule scored against the record; the criterion's bands are the tool's | the same file |
| a zone's role and kept lattices from the words that hold at two sizes; an unread start named | the same file |
| the full lane green | the Verification below |

## Verification

4554 passed, 41 skipped in 1444.49s (3 lanes at once)
