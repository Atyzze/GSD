# Build 1073: the handover

**Type: the handover; pages only, no code** (the operator, 2026-12-12 19:49: "that mistake makes me want to round up
this session and create the hand over build 1073 instead :)"). Made on 1072 as released. Nothing 193 runs or
records changes, and no frozen source moves.

## Why

1071's and 1072's notes told the operator to start 193 with `python3 main.py --var <folder>/var run --study 193`: the
command of this session's rehearsals, where several runs share one unpacked tree and each keeps its state in a folder
of its own (`--var`, whose default is `var` in the folder a run starts from). The operator never needs it; they start a
study in a new folder as `docs/OPERATIONS.md` says. Asked at 19:46 what it was for, it was taken back at once; at
19:49 the operator asked for the handover in place of the next row of the plan.

## What changed

- **The start command corrected** in `BUILD1071_NOTES.md` and `BUILD1072_NOTES.md`, each saying it was corrected
  here: `uv run python main.py run --allow-host <host> --study 193` in the new folder.
- **`docs/OPERATIONS.md`, "Study 193"**, which still read as at 1066 (four search seeds, the dex of the 11th, not to
  be started before the floor was read): the third commitment, the dex of 16:42Z, the command, what 193 runs and how
  its bundle is read.
- **`docs/agent/HANDOFF.md`** opens on "At the handover of 1073, first": what runs, what 1068 to 1073 made, what the
  next builds rest on (192's let-throughs read on its bundle of 16:22Z, its class pushes that never began), what the
  next session does first, the pull requests open; "In five minutes" kept true at 1073; the operator's list brought up
  to date.
- **`docs/agent/NEXT_BUILD.md`** names 1074, the Dex page's strip, the plan's next row.
- **`docs/agent/PLAN_1068.md`**, "1072 and 1073, taken first": its rows from its 1072 made two numbers on, R3 and the
  healing cases changing places so that R3 stays at 1077, the build 193's criterion names for its missing doublings.
- **`docs/LESSONS.md`**, "From the session of 1068 to 1073": the operator's command from the Operations page, never
  from the sandbox; a done mark that waits must say what it waits for; a gate's let-through read on a bundle before
  its share is set; a reading's seeds counted per reading.
- `docs/WHERE_WE_ARE.md`, `docs/ROADMAP.md` and `docs/HISTORY.md` at 1073.

## What a cold context reads

`docs/WHERE_WE_ARE.md`, then `docs/agent/HANDOFF.md` ("At the handover of 1073, first" and "In five minutes"), then
`docs/agent/NEXT_BUILD.md` and `docs/agent/PLAN_1068.md` whole, then `BUILD1068_NOTES.md` to this page and
`docs/agent/STUDY_193_DESIGN.md`. The plan is confirmed and adjusted: 1074 is made without a new confirmation.

## What the operator does

**Start 193** on 1072 or 1073, in a new folder with the dex of 16:42Z (or a newer one) alone in its `import/`:
`uv run python main.py run --allow-host <host> --study 193` there; 192 then stops, its folder kept. Merge #110, #111
and #112 in order. Send 193's first bundle and its folder's dex about 12 hours in.

## On GitHub

`build-1073`, as #112: on `main` if #110 and #111 are merged by then, else on `build-1072`; the released tree with
`import/README.md` beside it.

## Verification

5459 passed, 41 skipped in 1543.45s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.56s (0:03:03)
