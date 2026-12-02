# Build 937: a consolidation and a handover

**Type: a page build, the plan of 2026-12-02 10:08 (936 there, 937 since the operator's words of 16:03 put the
compression first).** Made on 936. No source changed: pages and lessons only.

## What was asked, and what was not done

* **Asked**: what 929 to 936 learned into `docs/LESSONS.md`, the read-first pages rewritten, no behaviour changed.
  **Acceptance**: the read-first set under its limit with room for a build's notes; each lesson of 929 to 936 in one
  place; the gate green with no source changed.
* **Not made here**: `docs/agent/ZONE_MAP.md` keeps its sections as they are; its numbers stop at 184's first bundle.

## What changed

* `docs/agent/HANDOFF.md`, "In five minutes", written again at 937 for a cold start: what is asked, where it stands
  (184 mapped to its end; 185 and 186 designed), how a dex and a bundle are read, what is not yet known.
* `docs/agent/NEXT_BUILD.md` names 938, the first bundles of 185 and 186 read, and 939, the paper's keepers as a gate
  if their criterion holds; the lines 929 to 936 left are one paragraph, and in `docs/ROADMAP.md`.
* `docs/LESSONS.md`: 933's session, which had none; two lines in "What not to do, in short" from 929, 935 and 936.
* `docs/WHERE_WE_ARE.md` and `docs/ROADMAP.md` brought to 937.

## What moves

* Nothing a folder runs, reads or writes.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the read-first set under 120,000 bytes, with more than a 934-sized build's notes to spare (113,665 at 936's notes) | `tests/unit/test_the_read_first_set_is_small.py` |
| every page's commands name options their tools take | `tests/unit/test_the_pages_say_what_the_code_does.py` |
| no source changed | `git diff --stat build-936` lists pages only |
| the full lane green | the Verification below |

## Verification

4554 passed, 41 skipped in 1423.43s (3 lanes at once)
