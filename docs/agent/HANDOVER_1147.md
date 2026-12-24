# Handover from build 1147

Written 2026-12-24, 15:25 the operator's time, for a context that starts with this repository and nothing else. It holds what the session that made 1145 and 1146 knows and no other page says. Where it and the code disagree, the code is right.
It is deleted, or moved to `docs/agent/past/`, by the build that finishes what it lists. **1147 is made** (`docs/build_notes/BUILD1147_NOTES.md`): it carries what "What the branch holds" lists and none of "Next steps", which stand open; the order they come in is `docs/agent/NEXT_BUILD.md`'s since the operator's word of 15:45.

## Where things stand

| what | state |
|---|---|
| Build 1147 | pull request 174, the whole gate run on it |
| Pull request 169 (another session, draft, four new files) | their fixed-link model raced against the lattice law, about four core hours. **The operator has been asked twice whether to run it here and has not said yes: do not run it without that** |
| Study 200 | started by the operator at 07:40 on 1145, 16 workers. No log of it has come |
| Study 201 | runs since 13:38 on 1146; its log of 16:28 is read in 1147's notes |

**What to expect from them next**: a log of 200 or 201 (`tools/study_200_reading.py`, `tools/study_201_reading.py`), pictures of pages and videos with what is wrong in them, and "how far along is it".

## What the operator wants of 1147

In their words, 2026-12-24:

- 12:47: "How are our probes expected to read the final tori state? Will they pick it up and detect and all report 2d? That's the main thing I'm still missing [...] that's what 1147 should be about, where this should automatically find its way into the dex now classified properly, this example is by far the best
  example we have to do a full sweep on in terms of perhaps being able to reduce the extreme variance between seeds in terms of sweeps needed to get to the final state?"
- 13:32: "So our drastic engine speedup in 1146 still doesn't let even us get to 4k? :o"
- 15:12: "Do we have a loop detecting mechanism yet in our chain ending? what does the full mechanism even look like at this point? what exactly determines when to end/abort further sweeps?" And of the videos: the words at the end flicker, the counters should stand under the graph, one line each for temperature and locality,
  a less tall picture (all four are done on the branch).

They were promised this order: the classing first, then the sweep with N=256, then a cheaper change. The loop check came up after that and is worth more hours than any of them (below).

## What the branch holds

| part | what it does | tested by |
|---|---|---|
| `research/quiet_moves.c` | One change costs about 16 ms at N=1,024 where it cost 58 to 75, and is 1.1 to 1.5 times faster at N=256. Sums are kept as they change (`hold`, `drop_move`, `settle`), far swaps are weighed by likeness of their links' losses (`liken`), and what was weighed at a place is remembered (`place_of`, `beside_swaps`). **The runs are 1146's to the bit**, so a folder of 201 can take it over | its unit test, and 397 runs of 26 laws, 363,000 changes, set beside 1146's |
| `research/closed_sheets.py` | Tells a closed sheet from its links alone at any size: faces of squares or triangles, torus, Klein bottle or sphere, steps round, length; `pieces` reads each piece. **Nothing uses it yet** | `test_a_closed_sheet_is_told_by_its_links_at_any_size.py` |
| `research/level_shapes.py` | Tells whether a run at zero temperature only goes round among a few shapes. **Nothing uses it yet** | `test_a_run_that_goes_round_among_a_few_shapes_is_over.py` |
| `research/film.py`, `gsd-film-8` | No words at the end (17:09), the counters stand under the graph, one line a row, 1080 by 1350 | `test_a_film_of_a_chain_is_its_record_run_again.py` |

`gsd-film-8` offers every video made before again; the old one stays until its new one is made.

## How a run ends today

A run is looked at after 1,000 sweeps or so and then each time it has doubled its length. At a look, in this order (`scaleflow/one_shot.py`, `settled.py`, `equilibration.py`; `services/worker/quiet_phase.py` for 201):

1. **The degree cap**: a mean degree of 32 ends it at once, also between looks ("hit d32 cap").
2. **It looks settled three times running** (`ladder.passes` 3): no trend of three of its own errors over the last five doublings, nor over the last one, in its energy, edges, spread of degrees, nodes with no link, pieces, largest piece and junctions; the share of moves taken within half as much again; and the certificate beside it
   (16 independent samples at a finite temperature, the rest rule at zero). Each look is twice as far as the one before, so it runs at least four times as long as when it first looked settled. The video says "it only shakes about one level now".
3. **It stands on the lowest energy its law allows** for a fifth of its run, 1,000 sweeps at the least. One look is enough.
4. **It took no move for half of its run**, 1,000 sweeps at the least. Under 200 that ends it. Under 201, to N=1,024, it goes on twice as far while a move is open and it stands above the lowest energy (`quiet_phase.stands_still`, `to_its_end`), to 7 x 10^13 moves; with no move open it is over.

Nothing else ends it: no time, no work, no length. A start that has not moved at all runs to 4,096 times its sweeps, unless the paper proves it cannot move.

**There is no loop check in that.** The quiet engine recognises the last 256 graphs, but only to save time. A run that goes round is ended by rule 2, late and without proof.

## Next steps, in the order of what they are worth

### 1. End a run that goes round, with proof (new, zero temperature)

The operator's law `8c17~d9612e26~d484` (`+21.0066 |d-19| +0.0699255 sum d^3 -0.0182999 squares`, zero temperature, locality 0.648, mix 15.5/15.5/69.1, random start of mean degree 11.05) ran 983,040 sweeps at N=64 and ended by rule 2. A copy of it was tried on 12 seeds: from the graph a run ends at, more than 3,000 graphs of the same
energy can be reached, but **they are one to four shapes, the nodes trading names, and none has a way down**, seen whole in 0.1 to 0.3 s. On six seeds that already held at 16,000 to 32,000 sweeps, thirty to sixty times earlier than the run ended. So `level_shapes.reached` at each look, where a run is cold and mostly refused, would end
such runs early and say why.

- It goes beside `quiet_phase.to_its_end`, **not** in `scaleflow/settled.py`, which is frozen. It changes when runs end, so it needs a key in `limits`, a new study (202), a design and a criterion committed first.
- Its weak point: two graphs alike in links and in ways of two and three steps, refined four times, are taken for one shape. Before a study rests on it, compare graphs of one name exactly (individualise and refine), or count how often a name covers two graphs.
- The word for the video and the record: over, going round among k shapes. At a finite temperature there is always a way up, so there it can only say so, not prove an end.
- Not checked: whether the readings differ between the shapes of one level. With one shape they cannot.
- Some of these runs end higher than others: 257.40 to 257.77 a node over 12 seeds, some with two nodes of degree 11 that cannot meet. That is the law's own trap at zero temperature and no fault of the rule.

### 2. Put `a283415b` into the dex as what it is

A class is read at N=4,096 from all eight starts (`observability/conditions.py`, `AT_N`), and this law will not settle there for a long time. Two changes were promised:

- **Read the class at the largest size where all starts have settled.** The dex's readings, `dex_groups.conditions_of` and the class numbers (`classes/`) assume 4,096. Say beside the class at which size it was read, and let a larger size replace it. `hand_crafted.JUDGED_AT` (1,024) has the same fault: a law written by hand that is like
  this one never joins the dex.
- **Let the sheet reader say what the probes cannot.** `CLAUDE.md` asks that an appended reading has no vote in a class until a criterion committed before its known answers says what they must be. Its known answers are in its test. A new role beside "grows" would do: makes a closed sheet from these starts, whatever the length.

**What the probes say of closed square sheets**, measured on every shape (the probes frozen since 808):

| N | up to 4 times as long as wide | 4 to 10 times | over 10 times |
|---|---|---|---|
| 64 | nothing: under 256 nodes every graph is refused | | |
| 256 | d_s 1.8 to 2.0, d_V 1.97 to 1.98, the other two mostly refuse | 1.0 to 2.0 | about 1 |
| 1,024 | d_s, d_V, d_w 1.95 to 2.4 | d_s mostly refuses, d_V 1.0 to 2.0 | about 1.1 |
| 4,096 | all about 2 | d_V 2, d_s 2 or refused | about 1.1 |

If every shape is as likely, one sheet in four is over four times as long as wide at N=1,024 and above. On 58 fresh seeds at N=64, all eight starts, every one ended on the lowest energy: 49 a torus, 8 a Klein bottle, **one as two separate sheets of 43 and 21 nodes**; 28 of the tori were 8 steps round and 8 long, the longest sheet 5 round and 12.8 long.

### 3. The sweep of `a283415b`

Sweeps until its graph is the closed sheet, from empty, N=64 (`[a, b, c]` are the weights 5, -6, 1 of degree anchor 4, induced squares, square overlap):

| changed | seeds there | median | 9 in 10 by |
|---|---|---|---|
| nothing (beta 4, swaps 15%) | 10 of 10 | 3.4 million | 54 million |
| **beta 3.5, swaps 50%** | 9 of 9 | 0.46 million | 1.2 million |
| beta 3.5, a = 10 | 9 of 9 | 0.68 million | 3 million |
| beta 3.5, a = 10, swaps 50% | 8 of 8 | 0.61 million | 2.7 million |
| a = 10 | 9 of 9 | 4.2 million | 13 million |
| a = 20 / a = 40 | 9 of 9 | 1.1 / 2.5 million | 140 / 17 million |
| locality 0.3 | 8 of 8 | 4.1 million | 6.6 million |
| a = 10, beta 3 | 4 of 9 in the time given | | |
| beta 2 or 2.5 | 0 of 3 | | |

With b = -5, c = 0.5, 2 or 3 no seed got there: the flat sheet is no longer the lowest graph or no longer reached. **At N=256 beta 3.5 with 50% swaps is not shown to help**: two seeds stood at -3.79 and -3.87 a node after 500 s and 4 to 5 million sweeps, each change dearer because more moves are open. A larger graph wants it colder; a slow
cooling was not tried. Temperature, swap share and locality are part of a law, so such a run is a neighbour's and not `a283415b`'s own: say so wherever it is shown.

### 4b. The law of triangles

The operator made `ad81c988a094def11b3cf2400bd4b066ba83ac4e80c83dc620a42512c7b7f7ea` on the Custom page on 2026-12-24 at 15:37, from `a283415b`: degree anchor +1 (k=5), induced squares +1, squares -1, triangles -9, triangle overlap +3, beta 4, swaps 15%.

**On paper its lowest energy is -11 a node, and only a closed flat sheet of triangles has it.** Let t be the triangles on a link. Three links share a triangle, so the triangles pay -3t a link, and their overlap costs 3 t(t-1)/2. Squares less induced squares counts the rings of four with a chord; each has a chord with two triangles on it,
so there are at most t(t-1)/2 a link. A link is then worth at least t(t-4), which is least, -4, at t=2. A node of degree d has d/2 links of its own: (d-5)^2 - 2d, least at d=6, where it is -11. The picture the operator sent at 17:39 has it as one line: H + 11N = sum over nodes (d-6)^2 + sum over links (t-2)^2 + 3 K4, with K4 the groups of four nodes all linked; the engine's energy is that on 300 random graphs, exactly. So a run's distance from the floor is a count of what is wrong with its sheet. `degree_screen.floor_per_node` does not find this floor
(it gives none where squares are rewarded and nothing holds them), so a run of this law that reaches its sheet is not known to be there.
Equal only where every node has six links, every link lies in exactly two triangles and no four nodes are all linked:
the six neighbours of a node then stand in one ring, so the graph is a closed surface, and six links everywhere makes its Euler number 0, a torus or a Klein bottle. The engine's own energy of an 8 by 8 torus of triangles is -11.000 a node; 400 random graphs, -6.2 at the least.

**From the empty graph, N=64, beta 4, a minute a seed on one sandbox core** (quiet engine, 0.2 to 1.4 million changes): five seeds stood at -10.84 to -10.88 a node with a mean degree of 6.00 to 6.09, and two of the five were closed sheets of triangles, link for link. One was a Klein bottle, with five pairs or so of nodes of five and seven links still in it (each such node costs 1). The other had Euler number -1: a fold too many. Its nodes have six links
too many between them, so it stands at least 6 above the floor and can only mend by tearing. So the sheet comes early and what takes long is its last defects. Warmer they stood higher after the same minute (two seeds each: beta 3 at -10.72 and -10.70, 2.5 at -10.45 and -10.69, 2 at -10.0), part of which is the warmth itself. Not a finding: five seeds, no criterion.

### 4. A cheaper change

What a change costs `a283415b` on the branch: at N=1,024 about 15 ms, of which 5 to 6 go to swaps between links within three steps of each other, 5 to taking out and putting in some hundred thousand far swaps, 3 to weighing those. Ideas, none tried: a held move of 40 bytes in place of 80; far swaps not held one by one (a change of what is
drawn, so a new contract); a sharper bound before a near swap is weighed (today's rules out almost none).

**Do not raise `LEAST`** (1e-13): with 700,000 moves held, those left out would add up.

What it means for larger sizes, from one seed at N=256 (563,000 changes, 4.2 billion sweeps, 13 to 15 minutes) and a growth of sixty times a size: N=1,024 some 34 million changes, about 6 days on one core; N=4,096 is out of reach. `quiet_phase.LARGEST` stays 1,024 until a change at 4,096 costs under 50 ms.

### 5. Smaller things still open

- A seed pressed for on a law's page cannot be taken back, and has no end. On the Custom page "stop" ends runs under way since 1146.
- A law's page could say which sheet each start ended as; the reader now exists (asked on 2026-12-24, 03:11).
- The passphrase login whose presses answered "not found" could not be shown again; a refusal names its address since 1146. Ask for that line if it comes back.
- The line at which a run goes over (`quiet_phase.tries_a_change`) is off by up to ten times for some laws. It costs time, not correctness.

## What went wrong, so that it does not again

- **A sum that agrees is not a set that agrees.** A remembered swap came back with its link read in the other direction: another move of the same chance. The total was right to the last bit and the run was wrong. The engine's `check` now compares bucket by bucket. Runs are set beside the older version's, change by change, before
  anything is believed.
- **What is kept alive hides what is rebuilt.** Since the weighed graph is kept between calls, a test that cuts a run no longer rebuilds it unless it calls `quiet_moves.let_go()`.
- **C initialisers by position** broke silently when a field was added to `Move`.
- **The trial found what the tests did not**: dense graphs weighed again and again, a stop that left two endless runs, a video's time told from its last stretch. Before a gate, a study runs in a folder of its own for an hour.
- **Changing a file under `graph_scale_dynamics/` in a folder whose fleet runs stops that fleet** (exit 75).
- Numbers told to the operator are worded as what they rest on. The four days and the weeks told for N=256 and 1,024 rest on one seed.

## Working from a sandbox

- `docs/agent/ENVIRONMENT.md`, section 10, brings the tree up. A command left in the background runs only while another call is open, so a gate is watched with calls of up to ten minutes; it takes about 45 minutes on two cores that do nothing else.
- GitHub answers REST only: `GH_PAGER=cat gh api repos/Atyzze/GSD/...`. A draft is made ready by `gh api -X POST repos/Atyzze/GSD/pulls/<n>/ccr/ready_for_review`.
- A release: merge `origin/main`; `python3 tools/package_release.py --output <folder>` as the user `claude` in a tree of its own; commit what it changed as "Build <N>: ..."; push; write the pull request's body; send the zip; start the zip once in an empty folder with a small dex. The operator merges.
- New readings and designs go into `tests/fixtures/committed_readings.json`, a new study's reader into `tests/fixtures/science_freeze.json`, and the notes name both. `test_the_inputs_are_committed_in_one_place.py` holds the newest study's number.
- The pages read first are close to their limit of 120,000 bytes. In tracked text the operator is "they". Code carries no comment.

## Scripts worth having again

**The law** (`a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe`):

    {"dsl_version": 1, "init": "empty",
     "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
               {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
               {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
     "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0,
                  "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}

**How long a seed takes to the sheet** (the table above; 1,000 sweeps by the fleet's engine, then the quiet one until the flat sheet's energy and links are reached):

    from graph_scale_dynamics.research import closed_sheets, quiet_moves as Q
    from graph_scale_dynamics.services.worker import engine_registry as R
    from graph_scale_dynamics.engine import engine as E

    def sweeps_to_the_sheet(spec, n, seed, target, wait=1e9, begin=1000):
        run = R.simulate_of("vector")(spec, n, seed, target_sweeps=begin, only="empty", mean_degree_cap=32.0)
        [chain] = run["sampling_checkpoint"]["chains"]
        edges, energy, last = [tuple(e) for e in chain["edge_list"]], chain["energy"], float(begin * n)
        while abs(energy - target) > 1e-6 or closed_sheets.read(n, edges) is None:
            part = Q.run(spec, n, edges, seed + 10**6, moves_to=wait * n, last=last, most=1000, log=True)
            if not part["log"]:
                return None
            here = energy
            for at, (_when, change, _move) in enumerate(part["log"]):
                here += change
                if abs(here - target) < 1e-6:
                    part = Q.run(spec, n, edges, seed + 10**6, moves_to=wait * n, last=last, most=at + 1, log=True)
                    break
            energy += sum(change for _when, change, _move in part["log"])
            edges, last = part["edges"], part["last"]
        return last / n

`target` is `E.configuration_energy(spec, n, <the links of a flat square torus>)`, -4 a node for this law. Two graphs of the lowest energy can be two sheets apart: then `closed_sheets.pieces` reads them and this loop goes on.

**Whether two versions of the quiet engine make the same runs**: compile the older `quiet_moves.c` to a library of its own, load it in place of `quiet_moves._library`, call `let_go()` before each run, and compare `log`, `last` and `chance_left` of `Q.run(..., log=True)` on random laws, sizes 16 to 100, starts taken after 20 to 1,500 sweeps. Several
hundred runs of up to 1,500 changes found what 60 runs of 60 changes had missed.
