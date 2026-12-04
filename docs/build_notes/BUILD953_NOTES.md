# Build 953: the overhaul's handover

**Type: consolidation, the overhaul's handover** on the operator's word of 2026-12-03 18:30 (every recommendation of
`docs/agent/OVERHAUL.md`). No file of behaviour moves (`tests/unit/test_build_cadence.py`); no frozen source.

## What changed

- **`docs/agent/OVERHAUL.md`, "What was made"**: each of 945 to 953 against its acceptance, what it left and why, and
  what the overhaul found beside what it made (185's own decisions do not replay whole on 944 nor on 952: 61
  decision sequences give `stop` where 185 ran on, 942's price against 944's; 934's zone benchmark paired a seed run
  twice with the other run's chains, fixed at 952).
- **The read-first pages for the next session**: `docs/WHERE_WE_ARE.md` (what comes next: 186, then 187, then what
  945 to 952 left), `docs/agent/HANDOFF.md` ("In five minutes" with the overhaul made), `docs/agent/NEXT_BUILD.md`
  (954 waits on the operator's word; read 186 first if it has come), `docs/ROADMAP.md`.

## Tests

None new: a consolidation moves no code. The read-first set stays under 30,000 tokens
(`tests/unit/test_the_read_first_set_is_small.py`).

## For the operator

- **Start 186** in a new folder on 953 with dex 185 in its `import/` (`docs/OPERATIONS.md`, "Starting study 186");
  send its bundle and dex when it is done.

## Verification

4650 passed, 41 skipped in 1876.59s (3 lanes at once)
