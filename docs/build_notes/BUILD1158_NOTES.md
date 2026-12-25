**Type: pages. No run, reading or class moves, and no engine: nothing a worker computes for a study is changed.**

# Build 1158: when a run decides next, on a bar of its own

## The next decision (209)

The operator, 2026-12-25 16:53. A run's page has a bar over its whole width that fills from the last decision to the next one and moves every second. Over it stands how long that still takes, at what hour, and give or take how much; under it the time so far, how many of the settled looks in a row the run has, and where it goes on to. A small bar beside it tells when the next picture comes, since the graph and the curves only change when the run saves itself. A run that waits or is paused has a hatched bar that stands still and names no hour. The rows "next decision" and "to finish" of the table are gone, since the bar says both.

**How sure it is**: on one stretch of two runs of babe at N=1,024, about 26 minutes that had no part in making it, the hour told was inside its give or take at 451 of 482 looks. When the machine gets busier or quieter on the way the hour moves with it. Sixteen workers, other sizes and other laws were not tried (`docs/ARCHITECTURE.md`, "When a run decides next").

**Mended while joining**: the api's words about a run ended in the bare name of a text in place of the text. No page shows them; a test holds it now.

## What moved

- Changed: `operations/run_window.py`, `resources/ui/run.html`. New: `operations/next_decision.py`, two test files.
- No schema, no pin, no committed reading, no frozen source.

## Verification

GATE_RESULT
