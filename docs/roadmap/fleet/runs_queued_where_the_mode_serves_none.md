# Runs queued where the fleet's mode serves no run

Status: the push's wait mended at 1061; the queues served at 1062 (`docs/build_notes/BUILD1062_NOTES.md`); the slot
thrash it found is build 1065 of `docs/agent/past/PLAN_1061.md`

**What the bundle of 2026-12-11T23:40:06Z shows.** The fleet's mode names the campaigns a worker may take a run from
(`operations/modes.py`, `compute`): in the push's mode the push's campaign and the blind ones, and the zone campaigns
(a class's own, a zone's edges: the focus's parts N, S, E and V) only while `zone_work` finds a zone at work. Once the
focus has moved on, a run still queued in such a campaign is outside the mode and no worker may take it. In the
bundle: 6 runs at N=64 in campaign 41 (class C59's own, asked by the decider at 13:07 and 13:14Z); 24 each in campaigns
22, 25 and 46 and 12 in 43, all at N=16,384 (zones' edges, bought at 09:15, 09:21, 13:19 and 13:31Z to be read again
at the larger size); 2 each in 5 and 7 from 20:13 and 22:42Z: 94 runs, not one attempt started, while the blind draw
ran on every worker.

**What it cost.** The push counted the six of campaign 41 as its own seeds in flight (1030: a seed runs once whichever
campaign asks) and waited: its two leading laws, S192-Z27-G0 and S192-Z26-G0, said "its seeds at N=64 are under way"
from 18:12:30Z and 18:16:16Z to the bundle, 5 h 28 min, and 25 laws waited behind them; only the operator's own
presses went through.

**Made at 1061**: a twin only queued in a campaign the mode serves no run of is not counted as in flight
(`operations/kept_runs.py`, `elsewhere`), so the push runs its own seeds and the twin is kept from them; the push says
queued and running apart, where, and since when. Found by the start in the sandbox and made with it: a seed the
push waits on in a campaign the mode does serve stood in that campaign's order, behind the blind draw; it is now a
worker's first claim wherever it is queued (`services/worker/main.py`, `pushed_seed_queued`).

**Not made**: the queues. A mode leads, it never bars (998), and these are barred. To decide in 1062, measured first on
this bundle: a class's own base block and a zone's edges bought to be read again are class work, before the blind
draw, whether or not the focus still stands on their zone; what no later reading needs is let go by a rule that says
so. The blind draw never runs dry, so
a tier after it is served only by a share kept for it.
