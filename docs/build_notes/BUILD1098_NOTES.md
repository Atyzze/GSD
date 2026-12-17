# Build 1098: the pages a new context reads first say what holds now; what is finished is moved out of their way

**Type: a cleanup and a handover.** Made on 1097 while study 194 runs. **Nothing a study runs, reads or shows changes**, so it need not be unpacked over 194's
folder: 1097 is what 194 takes.

The operator, 2026-12-17 20:12: "so while we're waiting for 194 to finish ... perhaps we can do cleanup work meanwhile? or a handover build for the next clean/cold
agent context". And at 19:10, to a question that had been answered long before: "when will things ever be settled omg". The second is what the first had to
cure: that question came from pages where answered and open stood side by side.

## The handover

| page | before | now | what it holds |
|---|---|---|---|
| `docs/agent/HANDOFF.md` | 438 lines | 222 | where things stand, what the data says, **what is settled and not asked again** (17 rows, each with its date), the start of a cold context |
| `docs/agent/NEXT_BUILD.md` | 255 | 222 | how 194 is read, step by step; what is decided of study 195; how a build is made |
| `docs/ROADMAP.md` | 1,053 | 158 | five questions truly open, each with the default that stands; six planned pieces in order; the constraints |
| `docs/WHERE_WE_ARE.md` | 90, up to 2,700 characters a line | 85 | the one page for the operator |
| `docs/OPERATIONS.md` | 1,158 | 919 | without the start recipes of studies that ended |

What was wrong in them and is right now: the handoff said study 193 was running; the Rust crate read 0.840.0 (it is 0.875.0) and the rules revision 782 (998); the cold start
began from GitHub, whose `main` stands at 1075, where the newest tree is the archive; a full lane was said to take 22 to 24 minutes (39 to 43 at 1097).

**Nothing was thrown away.** 39 pages are in `docs/agent/past/`, its `README.md` saying what each is: the finished plans, the studies read, the older roadmap, handoff and one-page
summary as they stood. Designs and criteria that name a moved page are committed and not edited; the `README.md` says where such a page is now. `BUILDS.md` there
gives every build from 823 to 1097 one line.

## The cleanup

- **Seven readers of finished studies** are out of `tools/`: 173, 181, 182, 183, 184, 185 and 187. Each judged its study once; their sections stand in
  `docs/agent/TOOLS_ARCHIVED.md`, the code in `GSD1097.tar.zst`. The tests that hold the committed designs and criteria, and what still runs, stay. 172's reader stays, since
  `tools/bundle_growth.py` uses it, and 188's to 194's stay.
- **Ten names nothing uses** are out of the code: `register.read_of_law`, `behaviours.main_rule`, `search_measure.exposure_summary` and seven constants, 35 lines. A scan of
  every name at the top of every module found 139 such lines in 149,000; the rest are either readers kept in a register by their version, or in sources whose content
  is frozen and is not touched for tidiness. An eleventh, in `research/degree_prediction_extended.py`, went out and came back: the first gate refused it, since that
  predictor is committed by its content and any edit makes it a new one.

In all 2,600 lines of code and tests less. The code had little to clear: the clutter was in the pages.

## Not done here

The notes of 823 to 1098 are all still in the tree (276 files, 1.6 MB). Folding them into the history is a consolidation's work, which the operator calls.

## Outputs of a law

None moves. No frozen source, no engine file, no schema, no design, criterion or law list changed; study 194's policy fingerprint is `3e449670c67f62e9`, as on 1093 to 1097.

## Verification

5623 passed, 41 skipped in 1848.50s (3 lanes at once); the capacity lane, alone after it: 6 passed in 182.98s (0:03:02)
