# Build 925: how far a push can go, said before it starts

**Type: a feature build of the memory a pushed law may use**, on the operator's word of 2026-12-01 17:40 ("2
reserves of 10GB, 1 a baseline for the OS [...] and another 10GB pool reserved for the small scouts to keep working
along side the N-pusher, if you disable this too, you can squeeuze out the last remaining GB [...] and over riding
the system almost guarantees OOM eventually but with proper warning in place, allow user to use up that space
too"). Made on 924. It changes how the fleet admits memory for a pushed law, so read "What moves" below; no
frozen source is touched and no reading, score, kind, gate or decision of any law moves. Study 183 runs on 916 and
is not touched.

## A fault found on the way

**A pushed seed priced above a quarter of the host could never finish, and the page said it fit.** Every seed, of
any campaign, is stopped at a quarter of the host's memory (`memory.SINGLE_JOB_CEILING_FRACTION`: 23 GiB on your
92). The push's ladder priced a size against the host's whole reach (82 GiB) and never against that quarter, so a
size whose seed asked 30 GiB was said to fit, was queued, reserved the quarter, ran for as long as it took to
grow to 23 GiB and was stopped there; three seeds later the push ended "every seed failed". This is read from the
code and held by a test, not seen on a host: on yours it would be every push past the size where one seed passes
23 GiB. Since this build a pushed seed may hold what it asked within the push's room, and a seed that does not
fit that room is refused before it starts.

## What changed

1. **A push's room, with two reserves** (`operations/push_reach.py`, gsd-push-reach-1). What the host could give
   once the fleet drains (available memory, what running children hold, what the scratch may still move to disk),
   less two reserves of the host's floor (10 GiB each on a host of 40 GiB or more): one for the system, as before,
   and one for the scouts beside the push, which is new. With nothing else on a 92 GiB host that leaves 4 GiB
   used: 68 GiB with both kept, 78 with the scouts' given to the push, 88 with none kept.
2. **A push to a size is refused when one seed cannot fit, and says where it breaks** (`push.to`). One seed is
   priced from the law's own two largest runs, growing at least in step with N, a tenth kept over
   (`depth_reach.price`, as the ladder prices it). The refusal names the size, what a seed would need, what the
   push may use, which reserve given up would make it fit, and the largest size that fits as asked.
3. **Either reserve can be given to a push, with the click that starts it** (`room` on the request and on the
   push list's entry). The scouts' reserve needs no more than the word. The system's needs its warning confirmed:
   without `warned` the push is not started. While a push with no reserve kept is first on the list, admission
   keeps no floor (`memory.floor_given`, read from the fleet's mode): the launch guard's floor, the headroom, the
   launch ramp, the shed and a hold's reach. A run is still not started while the host is nine tenths full or
   under memory pressure. Pushed again without a word, a law keeps both reserves again.
4. **A pushed seed's ceiling is its ask** (`push_ladder.claim_ceiling`, the worker's claim, its stop bound and
   its settled reservation): the larger of a quarter of the host and what it asked, no more than the push's room.
   A seed asking less than the quarter is as it was. A second law pushed beside the first keeps both reserves.
5. **The law page says it** (`candidate.html`). Each size of the push table says which reserves it keeps; its
   button offers the least that fits ("push to N, the scouts' reserve given", "push to N with no reserve kept",
   or "does not fit this host", which cannot be pressed); the override takes two clicks, the first showing its
   warning. Under the table: what a push may use at each of the three, the largest size one seed fits, and where
   it breaks.

## What moves, and what does not

- **A push plans with 10 GiB less than it did**, by default: the scouts' reserve. A size whose three seeds ran
  side by side in 82 GiB may run two at once in 72. Give the scouts' reserve to the push to have what it had.
- **With no push at "no reserve kept", every call into admission is the call it was**: the floor's override is
  passed only when it is on, and the tests of admission, the claim lock, the holds and the shed pass unchanged.
- **A seed no push asked for is as it was**: the quarter, the runaway bound, the floor.
- `scheduling/memory.py`, `scheduling/memory_hold.py`, `services/worker/main.py`, `operations/modes.py`,
  `operations/push.py`, `operations/push_ladder.py`, `operations/focus.py`, `operations/law_place.py` change;
  nothing under `engine/`, `engine_rs/`, `measurements/`, `decisions/` or `scaleflow/` does.

## What it does not do

The plan had more in this build than is made, and each of the first three is named in
`docs/agent/NEXT_BUILD.md` as 926:

- **A size between rungs is not run.** The page says the largest size one seed fits; nothing runs a law there,
  probes it, or keeps it out of the frozen score. The acceptance's "a size between rungs run in a test and absent
  from the score" is not met.
- **The first seed that finishes is not read at once.**
- **A zone is not verified from the ground up to a size worth its cost.**
- **"Push to the N limit" is not refused beforehand**: it climbs until not one seed fits and says so, as before,
  now against the room with both reserves kept.
- **Home and the System page do not show a push's room**; the law page does.
- **No swap to disk**: nothing was made; the engines hold a graph in memory and the fleet never swapped.
- **Nothing here has run on a host.** The arithmetic and the claim are tested on a made-up host of 92 GiB. On
  yours, watch the first push that asks for a reserve in btop: the seeds' resident memory should pass 23 GiB
  where before they were stopped there.

## For the operator

- **The default changed**: a push now leaves 10 GiB for the scouts beside it. If a push you made before would
  now run fewer seeds at once, give it the scouts' reserve.
- **The override is what you asked for and no safer than you said**: with no reserve kept nothing is shed to
  save the host. It lasts while that law is first on the push list and ends when it is taken off or pushed again
  without it.
- **Your yes of 2026-12-02 03:13 is recorded**: the parked keepers are tested for mending, as 927; the zoning as
  a benchmark moves to 928.
- Nothing to decide but the merge.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a refusal, with where it breaks, on a made-up host | `tests/unit/test_how_far_a_push_can_go_is_said_before_it_starts.py`; `tests/integration/test_a_push_is_refused_when_it_cannot_fit_and_given_more_room_on_a_word_postgres.py` |
| the scouts' reserve given up | the same integration test: the push starts, the fleet's mode says so, the floor stays |
| the override, only with its warning | the same: refused without `warned`; with it admission keeps no floor, and a seed asking 85 GiB of 92 is admitted where with the floor kept it is held to 78 |
| a pushed seed held at its ask, a survey seed at the quarter as before | the same file, its second test |
| the law page offers each size with the least it must be given, the override in two clicks | `tests/ui/candidate_smoke.js` |
| a size between rungs run and absent from the score | **not made** (926) |
| the full lane green | the Verification below |

## Verification

4480 passed, 41 skipped in 1443.39s (3 lanes at once)
