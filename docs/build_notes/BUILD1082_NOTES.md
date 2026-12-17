# Build 1082: the heal step finishes by itself

**Type: what the folder runs (which laws the push takes for the heal step) and the Dex page's heal step; it changes
what 193 runs and is applied with a restart** (`docs/agent/PLAN_1081.md`, row 1082; the operator, 2026-12-15 13:41:
"agree with all recommendations, start building all the way up to 1090"). Made on 1081. No frozen source is touched.

## Why: the heal step could not end

193's dex of 2026-12-15 09:20Z holds 80 central laws for the register's healing entry (sizes 1,024, 4,096 and 16,384
on six seeds): 13 held, 39 partial, 28 missing. The strip said "49 of 79 central laws hold it". Read from the code and
the bundle:

- **39 laws ran three seeds where the entry asks six** (31 at every size, 8 at 16,384 alone). The heal step read the
  seeds the law ran and asked for no more: nothing in the folder ran a central law's own seeds unless it was one of
  the nine the class pushes put on the push list. They counted as held because nothing was owed or waiting for them.
- **28 laws never ran here**: each is a law carried from dex 192 as recorded (`dex_check`'s verdict `carried`), a
  candidate of campaign 4 with no job. They waited for their run, and nothing would make it.
- **A replay that failed for good stayed owed**: S193-Z31-G0's seed 20 at 16,384 failed five times (two preemptions,
  then `exception:ValueError` three times). Its job keeps its id, so it was never asked again and never settled.
- **One law the dex holds back until it is verified here** (S191-C2-G5449, read in from dex 192) had no run here.

## What changed

- **The law's own seeds are asked for** (`operations/central_work.py`, `gsd-central-work-3`): a size where a central
  law ran fewer seeds than the entry asks waits (`SHORT`), as a size it never ran does (`WAITS`). Each law that waits
  is put once on the push list to the entry's largest size (`push_owed`, `HEAL_BY`, `until`), its home the campaign
  that holds it (`home_of`); a law the last dex holds back is put there too (`HELD_BACK_BY`). On the list it is a
  central law (`push_ladder.central_laws`), so the design's six seeds run from 1,024. The entries go at the list's
  end: the push list's own laws first, then the heal step's.
- **What cannot be made is named and settles the law**: a replay that failed for good, with its error (`FAILED`); a
  law whose heal push ended still short of its seeds, with the push's rule (`ENDED_SHORT`); a law no campaign here
  holds (`NOT_HERE`). Such a law is not asked again.
- **The count is honest** (`held_laws`, `settled_laws`): a law is held when every cell holds; settled when what is
  left cannot be made. The strip's heal step ends when every central law is one or the other, and says how many laws
  the push took for it and, on hover, each reason (`dex_strip._central_step`, `map.js`).
- **A dex write says what its kept file let go** (`dex_kept.said`, `dropped`).

## What it does not do, and why

- It does not run a central law's seeds itself: the push runs them, as any pushed law's, with the floor's order and
  the push's room. A heal law at the list's end waits for the 39 scouts before it.
- It does not decide whether the held-back law agrees with its record: the dex write does, once the law has run here.

## Outputs of a law

None move. Which laws run changes: about 67 central laws and one held-back law are added to the push list once.

## The tests

- `tests/integration/test_the_heal_step_asks_for_a_central_law_s_own_seeds_and_settles_what_cannot_be_made_postgres.py`
  (new): a short law waits and is pushed once, six seeds from the design's size; a failed replay and a push that ended
  short settle the law and the step ends; a held-back law is pushed, one no campaign holds is named.
- `tests/ui/dashboard_smoke.js` and `tests/unit/test_a_dex_write_keeps_what_it_read_for_the_next_write.py`: the heal
  step's text, the reasons on hover, what the kept file dropped.

## What the operator does

Apply 1082 with a restart (with 1081, if 1081 is not applied yet). Within five minutes of the restart the heal step
puts the central laws it waits on at the end of the push list; the strip's numbers fall from 49 to the laws that hold.

## Verification

5522 passed, 41 skipped in 2295.69s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.95s (0:03:03)
