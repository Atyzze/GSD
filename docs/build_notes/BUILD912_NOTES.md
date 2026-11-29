# Build 912: the handover of the session that made 908 to 912

**Type: a handover, asked for by the operator on 2026-11-28 at 23:16** ("the second build make it a handover build
that is ready to be received by a new agent who will then also get the latest study bundle of 910 with the 912
handover built archive"), made on 911. No behaviour of a study changes: no score, kind, gate, decision, probe
reading, search or fingerprint (`tools/outputs_of_a_law.py --against` 911's record: 0 outputs changed); one reader is
added and one function nothing called is removed.

## For the context that opens this archive

Read `docs/WHERE_WE_ARE.md`, then `docs/agent/HANDOFF.md`, "In five minutes", then `docs/agent/NEXT_BUILD.md`. With
study 181's bundle beside it, run first:

    python3 tools/study_181_reading.py <bundle>
    python3 tools/dex_patterns.py <bundle>

and say in one plain sentence how 181 stands. 181 ran on 910; 911 and 912 change nothing a search or a fingerprint
does, so the tree you hold is the loop the bundle ran, with three differences that are 911's (`BUILD911_NOTES.md`):
the order a dex is read in, three seeds for the law in focus, and a step's times kept.

## What the session was (2026-11-28, one evening, the operator's bundles of studies 179 and 180)

| build | what it did | read from |
| --- | --- | --- |
| 908 | each dex law's claim read again at the size its score was recorded; the Dex page | 179, 16:13Z |
| 909 | zones first: 908's pass removed, the dex grouped by fingerprint, study 180 | 179, 17:41Z |
| 910 | the fingerprint a trend on all eight starts; the search buying its points whole; study 181 | 179, 20:22Z |
| 911 | the dex best first and its scores on Home; a step's times; the dex studied; study 182 | 180, 22:01Z |
| 912 | this handover | none new |

**What it learned that outlasts the builds** (911's notes, the study): the dex's 230 laws are six ring-makers and
lattices left standing; nothing reads above d 1.44 from empty or random. The zone map as it runs maps where a lattice
is not moved. The five questions this puts are the operator's (`docs/ROADMAP.md`, "Questions for the operator").

**What it got wrong** (`docs/LESSONS.md`, "From the session of 908 to 912"): 908 read every score again in the order
of the laws' ids (removed at 909); 910 predicted a step's minutes that no bundle can be read for, and said study 180
would stall where it did not; 911's first table was too wide at 1,024 px, caught by the whole unit lane.

## What changed

1. **`tools/study_181_reading.py`** (`gsd-study-181-reading-1`): study 181's criterion on a bundle, P1 to P6, each
   prediction with whether it holds, what was read and how (directly, by proxy, not in a bundle); and for study
   182's P1 and P2, where the dex's best laws were judged and which seeds the seeds campaign ran. On study 180's
   bundle, which ran 909's loop, P1 and P2 hold and P3 to P5 fail, as they should: 40.0 minutes of steps, 313
   decisions in the search's campaign, 8 of 8 edge laws in the zone campaign.
2. **`docs/agent/HANDOFF.md`** opens with "In five minutes": what is asked, how a study goes now, what runs, the
   first commands, what the data said, what to build, what went wrong. Its lists of builds 871 to 911 are one
   paragraph; each build's notes hold the rest. The page is 30 kB where it was 40.
3. **`docs/agent/NEXT_BUILD.md`** is 913's: the bundle first, the three things 910's loop is most likely to get wrong
   on a host it has never run on, then the search made faster in the order of what each step buys.
4. **`docs/LESSONS.md`**, "From the session of 908 to 912": nine lessons, each with its case.
5. **`focus.depth_line`** removed: called by nothing since the depth worker's own law was retired (893).
6. **`docs/ROADMAP.md`**, "What still carries the past": the ring method, the focus's three campaigns, a claim's size
   and a timing's machine, the two judges of a step; each with where it lives and when it can go.

## What the zones-first loop no longer uses, and why each stays

| what | what still reaches it | when it can go |
| --- | --- | --- |
| the ring method (`focus.neighbours`, rings, halved boundary lines, the Dex page's "focus's settings") | a law taken by its score, not by the zone rule: a folder with no dex, or the zones run out | when the zone rule takes every law |
| the focus's campaigns N, S and D | N a zone's central law; S the lattice control; D nothing since 893 | with the ring method |
| `focus.zone_first` (the zone campaign's other runs put behind) | the ring method's neighbours only, since a search's runs are its own campaign's (910) | with the ring method |
| `dex_claims` (908), `hosts` (908) | written into every dex; read by nothing | kept: the dex's record for scores read again and for pricing a seed by machine |
| the curves as a step's judge (`likeness`) beside the fingerprint | every step | one of the two, after 181 and 182 (`judges`) |
| the search's look-ahead (`zone_search._look_ahead`, 893) | two points ahead of a line's step | replaced by a line bought in one round (913) |
| the standing controls (a campaign of five laws in every study) | made at every start | the operator's question of 864, still open |

## What it does not do

* **Read study 181**: no bundle of it has been sent; the reader is tested on made-up bundles of 910's and 911's
  shape and run on 180's.
* **Change the search**: 913, on evidence (`docs/agent/NEXT_BUILD.md`).
* **Remove the ring method**: it is the path of a folder with no dex.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| 181's criterion read directly where a bundle keeps a step's times, by proxy where it does not; the old loop told by its decisions and its edge laws; 182's two own predictions reported | `tests/unit/test_the_study_181_reading.py` |
| the pages read first name the build, fit their size and resolve every section they name | `tests/unit/test_where_we_are_is_current.py`, `test_the_read_first_set_is_small.py`, `test_doc_cross_references_resolve.py`, `test_next_build_is_named.py` |
| every tool has its section | `tests/unit/test_the_pages_say_what_the_code_does.py` |
| the full lane green | the Verification below |

## Verification

4344 passed, 41 skipped in 1568.45s (3 lanes at once)
