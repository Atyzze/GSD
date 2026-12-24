**Type: a new study, 202, of one law alone, and what a run says of its own end. No older study's run, reading or class moves.**

# Build 1148: study 202, `a283415b` alone

The operator, 2026-12-24 15:45: "focusing on the babe law for the coming study, instead of relying on the dex [...] mainly interested in gathering way more seeds of babe-law"; 17:49: "for the next study/build [...] we are going to only import the babe law and let the dex automatically map that one, see what happens, and meanwhile we do optimization rounds
on speeding up that process as best as possible, which the logs should be able to fully report back on".

## The study

- **To start it**: a new, empty folder on 1148, the file `a283415b`'s page saves as the only thing in `import/`, then `uv run python main.py run --allow-host <host> --study 202`. Without that file it does not start, and says which one is missing.
- **One law, no draw.** The blind campaign is paused at its start, so no worker is taken by another law. A law made on the Custom page still runs when it is asked for.
- **64 seeds from every start at N=64 and 256**, in eight batches of eight, and the first three on to N=1,024. The batches go on by themselves, so one slow seed keeps no other batch waiting.
- **Its rules are 201's**: each seed one run to its own end, no refused moves made, none ended for standing still above the lowest energy.
- **What it costs**: at N=64 minutes; at 256 about 6 hours of sixteen workers, between 4 and 9 (three pilots took 7, 13 and 16 minutes of a sandbox core); at 1,024 some 6 to 13 days of a core for each of 21 runs, so one to two weeks of all sixteen workers, told from the growth and never run to its end. Those come last and give way to everything else, so the study can be stopped once 256 is through.

## What each run now says of its end

- **Which closed sheet it is**, told from its links in the worker that holds the last graph: torus, Klein bottle or sphere, how many steps round and how long, and its Betti numbers. That answers "a real torus or a render artefact" (17:42) from the graph and not from the picture. For a graph that is no closed sheet: how many links and nodes are off.
- **From which sweep on it stood there**, and how far above the lowest energy its law allows.
- **What it cost**: seconds of a core and changes made, by engine and by build. So when a faster engine comes in, the log shows it on the operator's own machine.
- None of this has a vote in a gate, a score or a class.
- **At N=64 a faster engine will show less than its own speed**: the quiet engine is about half of such a run's time, the probes read on the way a quarter. At N=256 it was 77% of the one run measured.

**The lowest energy of the operator's own law, `ad81c988`**, is found now (-11 a node), but only in a run whose design asks for it, as 202's do. A run of an older study ends as it always did.

## Its bars, committed before any run on its seeds

B1 no run is recorded before its end. B2 the law ran alone and every run says what it ended as. **B3** at N=64 at least 95 in 100 seeds end as one closed sheet of squares. **B4** at N=64 half of them stand on it by sweep 5 million and 95 in 100 by 100 million. **B5** at N=256 half by sweep 10 billion, 90 in 100 by 100 billion. The square start is a sheet
already and is counted apart. `tools/study_202_reading.py <log>` prints them; a bar is left open while the runs still under way could turn it. The law still gets no class: a class is read at N=4,096.

What they rest on: 121 seeds at N=64 run before, 119 of which ended as one sheet and two as two sheets apart; B5 on four runs only, so it is a guess.

## A trial start here

Two workers, an empty folder, that one file, after the criterion was committed. In 13 minutes 54 runs at N=64 had ended, all of this law. Of the 44 not from the square start, all 44 ended as one closed sheet: 35 tori and 9 Klein bottles, from 5 steps round and 12.8 long to 8 by 8. The middle one stood there by sweep 4.4 million, nine in ten by 35 million, the last
by 75 million. A run took 10 seconds of a core in the middle and 31 in the slowest tenth. B1 and B2 held; the others were open, since 404 runs had not ended. These are seeds of the study itself: the operator's folder will make the same ones again.

## Who merges

The operator, 20:10: "Will you merge all pull requests for me as well please?" The session that makes the builds merges them from now on, each after its whole gate; no other session merges anything (`CLAUDE.md`, item 2). 1147 (174) and the plan with its five briefs (175) were merged so at 20:25. Four of the five builders have a conversation of their own since 19:05.

## Checked

- **Nothing older moves**: eight runs of `a283415b`, of the triangle law and of two warm laws, made on 1147's code and on this one's, end at the same sweep after the same moves. A design that names no ladder of its own gives the campaigns it gave; no job of 201 asks for a report.
- A start without the law's file, which ended in a program's error on the builder's branch, is refused in words, nothing is made and the empty `import/` stands there. The Dex page no longer tells such a list as steps to N=65,536 (`behaviour_list.reads_to_the_largest`). A test for each.
- The sheets' Betti numbers against known surfaces; the lowest energy with chords against random graphs; each bar of the reader on made-up rows; a reader that fails costs the run nothing.
- 1,257 tests that name a file the study changed (1,080 and two mended after, 175 on PostgreSQL), then the whole gate below.

## What moved

- `operations/study.py` (`without_its_laws`), `operations/behaviour_list.py`, `operations/study_design.py` (`ladder_of`, `bought_to`, a listed law taken from `import/`), `services/worker/quiet_phase.py` (`report`, `Effort`), `services/worker/child.py`, `reporting/study_tables.py` (`run_report`), `research/closed_sheets.py` (`gsd-closed-sheets-2`), `research/degree_screen.py` (`floor_with_chords`), `tools/study_202_reading.py`.
- New committed readings, in `tests/fixtures/committed_readings.json`: `study_202_design.json`, `study_202_criterion.json`; `studies.json` has 202's line. The reader is held by the freeze (`domain/science_identity.py`, `READER_FILES`). No frozen source, no schema and no cell of the table changed.

## Verification

5651 passed in 2791.74s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.01s (0:03:03)
