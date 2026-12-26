from __future__ import annotations

import hashlib
import math
from collections import defaultdict

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import closed_sheets, cooled_moves, degree_screen

CONTRACT, ROW, STAYS = "gsd-temperature-profile-1", "gsd-temperature-row-1", "gsd-temperature-stays-1"
STEADY, STRAIGHT, FACTORS, DOUBLINGS, ONE_STEP, AGAIN = "steady", "straight", "by factors", "by doublings", "one step", "again and again"
MOVING = (STRAIGHT, FACTORS, DOUBLINGS, ONE_STEP, AGAIN)
PIECES, DOUBLINGS_BACK, A_DOUBLING, ROUNDS, A_ROUND, FIGURES = 32, 10, 4, 24, 12, 4
SLOWEST, SURE, DRAWS, SAME = 0.25, 0.9, 4000, 1e-6
SEARCH_SEEDS, SURE_SEEDS = 0, 1 << 20
AT_LEAST, SAYS_AT = 12, (512, 1024, 4096, 16384, 65536, 1048576)
WALK, PROFILES, SURELY, DONE, NOT_THERE = "the steady temperatures", "the profiles", "on fresh seeds", "done", "no temperature brings it there"
PLAN = {"far": 3.0, "walk": {"step": 0.125, "steps": 6, "few": 6, "seeds": 24, "halvings": 2, "more": 72, "worse": 1.25}, "longest": 2.0 ** 36, "changes": 5_000_000, "late": 8.0, "held_times": 1.0,
        "profiles": {"few": 4, "rungs": [[60, 12], [20, 36], [5, 108]], "from": [0.55, 1.25], "to": [0.95, 1.6], "over": [-8.0, 3.0], "draw": 1}, "sure": {"seeds": 300},
        "bars": {"there": 0.9, "held": 0.9, "faster": 1.1, "p_below": 0.05}}
SAID = ("a law's temperature is part of it, and it decides how soon its graph comes to its final form and whether it stays there. Steady temperatures are tried first, from the law's own outwards for as long as it gets better, then finer round the best; a temperature counts only where nine seeds in ten come to the "
        "final form and stand on it for nine tenths of as long again. Then temperatures that change along the run, drawn round the best steady one: cooled evenly, by equal factors, by the same step at every doubling of the sweeps, in one step, or again and again in longer rounds, and some of them warmed instead; the slower "
        "ones are dropped, the rest go on with more seeds. The best of each kind and the law as drawn are then run on fresh seeds, and what is faster there is the law's profile. A changing one is taken only where it is surely faster than the best steady one. Fast means what the dex means by it: how many sweeps the slowest quarter of the seeds need")


def rounded(value: float) -> float:
    return float(f"{float(value):.{FIGURES}g}")


def steady(beta: float) -> dict:
    return {"shape": STEADY, "to_beta": rounded(beta)}


def moving(shape: str, from_beta: float, to_beta: float, over_sweeps: float) -> dict:
    if shape not in MOVING or not (from_beta > 0 and to_beta > 0 and over_sweeps > 0):
        raise ValueError("a profile that changes has a shape known here, two temperatures above nought and a length")
    return {"shape": shape, "from_beta": rounded(from_beta), "to_beta": rounded(to_beta), "over_sweeps": float(rounded(over_sweeps))}


def name_of(profile: dict) -> str:
    if profile["shape"] == STEADY:
        return f"steady {profile['to_beta']:g}"
    return f"{profile['shape']} {profile['from_beta']:g} to {profile['to_beta']:g} over {profile['over_sweeps']:.4g}"


def _along(profile: dict, share: float) -> float:
    low, high = profile["from_beta"], profile["to_beta"]
    return low * (high / low) ** share if profile["shape"] == FACTORS else low + (high - low) * share


def stages(profile: dict) -> list[tuple[float | None, float]]:
    shape, to_beta = profile["shape"], profile["to_beta"]
    if shape == STEADY:
        return [(None, to_beta)]
    from_beta, over = profile["from_beta"], profile["over_sweeps"]
    if shape == ONE_STEP:
        return [(over, from_beta), (None, to_beta)]
    if shape in (STRAIGHT, FACTORS):
        return [*((over * (at + 1) / PIECES, _along(profile, (at + 0.5) / PIECES)) for at in range(PIECES)), (None, to_beta)]
    if shape == DOUBLINGS:
        steps = DOUBLINGS_BACK * A_DOUBLING
        return [(over * 2.0 ** -DOUBLINGS_BACK, from_beta), *((over * 2.0 ** ((at + 1) / A_DOUBLING - DOUBLINGS_BACK), _along(profile, (at + 0.5) / steps)) for at in range(steps)), (None, to_beta)]
    out = []
    for at_round in range(ROUNDS):
        begins, length = over * (2.0 ** at_round - 1.0), over * 2.0 ** at_round
        out += [(begins + length * (at + 1) / A_ROUND, _along(profile, (at + 0.5) / A_ROUND)) for at in range(A_ROUND)]
    return [*out, (None, to_beta)]


def beta_at(profile: dict, sweep: float) -> float:
    return next(beta for until, beta in stages(profile) if until is None or sweep < until)


def goal_of(spec: dict, n: int) -> float | None:
    with degree_screen.chords_counted():
        found = degree_screen.floor_per_node(spec, n)
    return None if found is None else found * n


def start_edges(name: str, n: int, seed: int) -> list[tuple[int, int]]:
    from graph_scale_dynamics.measurements import starts
    start = starts.named(name)
    if start is None:
        raise ValueError(f"no start is named {name}")
    if start.kind == starts.EMPTY:
        return []
    if start.kind == starts.RANDOM:
        draw = np.random.default_rng([int(n), int(seed), 77])
        pairs = np.argwhere(np.triu(draw.random((n, n)) < draw.uniform(1.0, 7.0) / (n - 1), 1))
        return [tuple(map(int, pair)) for pair in pairs]
    edges = start.edges(n)
    if edges is None:
        raise ValueError(f"the {name} start cannot be made at {n:,} nodes")
    return [(min(int(u), int(v)), max(int(u), int(v))) for u, v in edges]


def key_of(n: int, start: str, arm: str, seed: int) -> int:
    return int.from_bytes(hashlib.sha256(f"{int(n)}|{start}|{arm}|{int(seed)}".encode()).digest()[:8], "little")


def one(spec: dict, n: int, profile: dict, seed: int, *, start: str = "empty", longest: float = PLAN["longest"], held_times: float = PLAN["held_times"], changes: int = PLAN["changes"], seconds: float = math.inf, goal: float | None = None, stop_file=None) -> dict:
    lowest, arm = goal_of(spec, n) if goal is None else float(goal), name_of(profile)
    if lowest is None:
        raise ValueError("the program knows no lowest energy of this law, so it cannot be told when a run is there")
    edges = start_edges(start, n, seed)
    made = cooled_moves.run(spec, n, edges, key_of(n, start, arm, seed), stages=stages(profile), goal=lowest - E.configuration_energy(spec, n, edges), held_times=held_times, target=float(longest) * (1.0 + held_times), most=int(changes), seconds=min(seconds, 1e300), stop_file=stop_file)
    late = made["first"] is not None and made["first"] > longest
    first = None if late else made["first"]
    pieces = [] if first is None else closed_sheets.pieces(n, made["first_edges"])
    if first is not None and abs(E.configuration_energy(spec, n, made["first_edges"]) - lowest) > SAME * max(1.0, abs(lowest)):
        raise ArithmeticError("the graph a run says it came to does not have the energy it says")
    return {"contract": ROW, "n": int(n), "start": start, "arm": arm, "profile": profile, "seed": int(seed), "first": first, "longest": float(longest), "ran": min(made["sweeps"], float(longest)) if first is None else first, "ended": made["ended"],
            "held": made["held"] if first is not None else None, "after": made["after"] if first is not None else 0.0, "left_it": made["left_it"], "closed": bool(pieces) and all(piece["sheet"] is not None and piece["sheet"]["flat"] for piece in pieces), "pieces": len(pieces),
            "sheet": [closed_sheets.words(piece["sheet"]) for piece in pieces], "above": round(sum((stage["above"] or 0.0) * stage["sweeps"] for stage in made["stages"]) / max(made["sweeps"], 1e-300), 4), "changes": made["changes"], "seconds": round(made["seconds"], 3), "left_out_at_most": made["left_out_at_most"]}


def stays(spec: dict, n: int, beta: float, seed: int, *, start: str = "square", sweeps: float, seconds: float = math.inf, stop_file=None) -> dict:
    edges, lowest, profile = start_edges(start, n, seed), goal_of(spec, n), steady(beta)
    if lowest is None or abs(E.configuration_energy(spec, n, edges) - lowest) > SAME * max(1.0, abs(lowest)):
        raise ValueError(f"the {start} start is not the law's final form at {n:,} nodes")
    made = cooled_moves.run(spec, n, edges, key_of(n, f"{start}, put there", name_of(profile), seed), stages=stages(profile), goal=0.0, held_least=float(sweeps), seconds=min(seconds, 1e300), stop_file=stop_file)
    return {"contract": STAYS, "n": int(n), "start": start, "arm": name_of(profile), "profile": profile, "seed": int(seed), "sweeps": made["sweeps"], "ended": made["ended"], "held": made["held"], "left_it": made["left_it"], "above": round(made["stages"][0]["above"], 6), "at_the_end": made["energy_change"],
            "changes": made["changes"], "seconds": round(made["seconds"], 3)}


def times_of(rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    return np.array([max(1.0, float(row["first"] if row["first"] is not None else row["ran"])) for row in rows]), np.array([row["first"] is not None for row in rows], dtype=bool)


def _slow(times: np.ndarray, axis: int = -1) -> np.ndarray:
    ordered = np.sort(np.log(times), axis=axis)
    count = ordered.shape[axis]
    return np.exp(np.take(ordered, range(count - max(1, math.ceil(SLOWEST * count)), count), axis=axis).mean(axis=axis))


def _slow_log(times: np.ndarray) -> np.ndarray:
    return np.log(_slow(times))


def _typical_log(times: np.ndarray) -> np.ndarray:
    return np.log(times).mean(axis=-1)


def slow_quarter(times) -> float:
    return float(_slow(np.asarray(times, dtype=float)))


def drawn_again(times: np.ndarray, seed: int = 1, draws: int = DRAWS) -> np.ndarray:
    return times[np.random.default_rng(seed).integers(len(times), size=(draws, len(times)))]


def interval(values: np.ndarray, sure: float = SURE) -> list[float]:
    return [float(np.quantile(values, (1 - sure) / 2)), float(np.quantile(values, (1 + sure) / 2))]


def told(rows: list[dict], *, sure: bool = False) -> dict:
    times, there = times_of(rows)
    held = [row["held"] for row in rows if row["held"] is not None]
    place = lambda share: float(np.sort(times)[max(0, math.ceil(share * len(times)) - 1)])
    out = {"seeds": len(rows), "there": int(there.sum()), "held": None if not held else float(np.mean(held)), "middle": place(0.5), "nine_in_ten": place(0.9), "slow": slow_quarter(times), "typical": float(np.exp(np.log(times).mean())), "changes": float(np.median([row["changes"] for row in rows])),
           "seconds": float(np.sum([row["seconds"] for row in rows]))}
    if sure:
        again = drawn_again(times)
        out.update(middle_in=interval(np.median(again, axis=1)), slow_in=interval(_slow(again)), typical_in=interval(np.exp(np.log(again).mean(axis=1))))
    return out


def still_to_wait(rows: list[dict], shares=(0.0, 0.1, 0.25, 0.5, 0.75, 0.9), draws: int = 1000) -> list[dict]:
    times, _there = times_of(rows)
    draw, out = np.random.default_rng(1), []
    for share in shares:
        waited = float(np.quantile(times, share)) if share else 0.0
        rest = times[times > waited] - waited
        out.append({"share": share, "waited": waited, "seeds": len(rest), "rest": float(rest.mean()), "in": interval(rest[draw.integers(len(rest), size=(draws, len(rest)))].mean(axis=1))})
    return out


def serves(found: dict, bars: dict) -> bool:
    return found["there"] >= bars["there"] * found["seeds"] and found["held"] is not None and found["held"] >= bars["held"]


def beside(rows: list[dict], others: list[dict], seed: int = 1) -> dict:
    from graph_scale_dynamics.research import race
    (mine, ended), (theirs, their_ended) = times_of(rows), times_of(others)
    found = race.sooner(mine, ended, theirs, their_ended, seed=seed)
    ratios = {name: (of(theirs) / of(mine), of(drawn_again(theirs, seed + 1)) / of(drawn_again(mine, seed + 2))) for name, of in
              (("slow", _slow), ("middle", lambda held: np.median(held, axis=-1)), ("typical", lambda held: np.exp(np.log(held).mean(axis=-1))))}
    return {"sooner": found["share"], "p_sooner": found["p_sooner"], "p_later": found["p_later"], **{f"{name}_times": float(at) for name, (at, _again) in ratios.items()}, **{f"{name}_in": interval(again) for name, (_at, again) in ratios.items()}}


def bottoms(betas, columns: list[np.ndarray], *, of=_typical_log, width: int = 5, seed: int = 1, draws: int = 2000) -> tuple[float, np.ndarray]:
    betas = np.asarray(betas, dtype=float)
    order = np.argsort(betas)
    betas, columns = betas[order], [np.asarray(columns[at], dtype=float) for at in order]
    draw = np.random.default_rng(seed)

    def lowest(values: np.ndarray) -> float:
        at = int(np.argmin(values))
        low = max(0, min(at - width // 2, len(betas) - width))
        x, y = betas[low:low + width], values[low:low + width]
        curve = np.polyfit(x - betas[at], y, 2)
        return float(np.clip(betas[at] - curve[1] / (2 * curve[0]), x[0], x[-1])) if curve[0] > 0 else float(betas[at])
    whole = np.array([float(of(held)) for held in columns])
    return lowest(whole), np.array([lowest(np.array([float(of(held[draw.integers(len(held), size=len(held))])) for held in columns])) for _ in range(draws)])


def bottom(betas, columns: list[np.ndarray], **how) -> dict:
    whole, again = bottoms(betas, columns, **how)
    return {"beta": whole, "in": interval(again)}


def follows_size(found: dict[int, tuple[float, np.ndarray]], sizes=(), at: int = 256) -> dict:
    ns = sorted(found)
    x, whole, again = np.log(np.array(ns) / at), np.array([found[n][0] for n in ns]), np.array([found[n][1] for n in ns])
    weights = 1.0 / np.maximum(again.std(axis=1), 1e-9)
    out = {"at": at, "sizes": ns}
    for name, seen, back in (("plus_log_N", lambda beta: beta, lambda value: value), ("power", np.log, np.exp)):
        weigh = weights if name == "plus_log_N" else weights * whole
        (rate, own), (rates, owns) = np.polyfit(x, seen(whole), 1, w=weigh), np.polyfit(x, seen(again), 1, w=weigh)
        out[name] = {"rate": float(rate), "rate_in": interval(rates), "beta": float(back(own)), "beta_in": interval(back(owns)),
                     "off_the_line": {str(n): float(whole[i] - back(own + rate * x[i])) for i, n in enumerate(ns)},
                     "says": {str(n): {"beta": float(back(own + rate * math.log(n / at))), "in": interval(back(owns + rates * math.log(n / at)))} for n in sizes}}
    return out


BY = (("slow", _slow_log), ("typical", _typical_log))


def steady_arms(n: int, rows: list[dict]) -> dict[float, list[dict]]:
    arms: dict[float, list[dict]] = defaultdict(list)
    for row in rows:
        if row["n"] == n and row["start"] == "empty" and row["profile"]["shape"] == STEADY and row["seed"] < SURE_SEEDS:
            arms[row["profile"]["to_beta"]].append(row)
    return dict(sorted(arms.items()))


def curve_of(arms: dict[float, list[dict]], bars: dict) -> tuple[list[float], list[np.ndarray]]:
    betas = [beta for beta, held in arms.items() if len(held) >= AT_LEAST and serves(told(held, sure=True), bars)]
    return betas, [times_of(arms[beta])[0] for beta in betas]


def with_size(sizes: list[int], rows: list[dict], bars: dict) -> dict | None:
    curves = {n: curve_of(steady_arms(n, rows), bars) for n in sizes}
    curves = {n: (betas, times) for n, (betas, times) in curves.items() if len(betas) >= 4}
    return {name: follows_size({n: bottoms(betas, times, of=of, seed=n) for n, (betas, times) in curves.items()}, sizes=SAYS_AT) for name, of in BY} if len(curves) >= 2 else None


def by_arm(rows: list[dict], *, sure: bool = False, start: str = "empty") -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        if (row["seed"] >= SURE_SEEDS) == sure and row["start"] == start:
            out[row["arm"]].append(row)
    return {arm: sorted(held, key=lambda row: row["seed"]) for arm, held in out.items()}


def drawn_profiles(best: dict, slow: float, plan: dict, carried=()) -> list[dict]:
    rule, count = plan["profiles"], plan["profiles"]["rungs"][0][0]
    draw = np.random.default_rng([rule["draw"], count])
    spread = [(draw.permutation(count) + draw.random(count)) / count for _ in range(3)]
    out = [moving(one["shape"], best["to_beta"] * one["from"], best["to_beta"] * one["to"], slow * one["over"]) for one in carried][:count]
    for at in range(count - len(out)):
        low, high, over = (between[0] + share[at] * (between[1] - between[0]) for between, share in zip((rule["from"], rule["to"], rule["over"]), spread, strict=True))
        out.append(moving(MOVING[at % len(MOVING)], best["to_beta"] * low, best["to_beta"] * high, slow * 2.0 ** over))
    return out


class Search:
    def __init__(self, own_beta: float, rows: list[dict], plan: dict = PLAN, carried=()):
        self.carried = tuple(carried)
        self.own, self.plan, self.arms, self.sure = rounded(own_beta), plan, by_arm(rows), by_arm(rows, sure=True)
        self.asks: list[dict] = []
        self.phase, self.card, self.ranked = WALK, {}, []

    def ask(self, profile: dict, seeds: int, longest: float, sure: bool = False) -> list[dict] | None:
        arm, first = name_of(profile), SURE_SEEDS if sure else SEARCH_SEEDS
        held = [row for row in (self.sure if sure else self.arms).get(arm, []) if row["seed"] < first + seeds]
        have = {row["seed"] for row in held if row["first"] is not None or row["longest"] >= longest * (1 - 1e-9) or row.get("ended") == "events"}
        owed = [seed for seed in range(first, first + seeds) if seed not in have]
        self.asks += [{"profile": profile, "seed": seed, "longest": longest} for seed in owed]
        return None if owed else held

    def longest(self, best: float | None) -> float:
        return self.plan["longest"] if best is None else min(self.plan["longest"], self.plan["late"] * best)

    def hopeless(self, few: list[dict], typical: float | None) -> bool:
        found = told(few)
        return not serves(found, {"there": 0.5, "held": 0.5}) or (typical is not None and found["typical"] > self.plan["far"] * typical)

    def look(self, beta: float, seeds: int, best: float | None, typical: float | None = None) -> dict | None:
        few = self.ask(steady(beta), min(seeds, self.plan["walk"]["few"]), self.longest(best))
        if few is None or self.hopeless(few, typical):
            return None if few is None else told(few)
        rows = self.ask(steady(beta), seeds, self.longest(best))
        return None if rows is None else told(rows)

    def walked(self) -> tuple[float, dict[float, dict]] | None:
        rule, bars = self.plan["walk"], self.plan["bars"]
        own = self.look(self.own, rule["seeds"], None)
        if own is None:
            return None
        found = {self.own: own}
        cost = lambda beta: found[beta]["slow"] if serves(found[beta], bars) else math.inf
        best = lambda: min(found, key=cost)
        shortest = lambda: min((cost(beta) for beta in found), default=math.inf)
        limits = lambda: (shortest(), found[best()]["typical"]) if math.isfinite(shortest()) else (None, None)
        room = self.own * rule["step"]
        for way in (-1, 1):
            at, waits = 1, False
            while at <= rule["steps"]:
                beta = rounded(self.own + way * at * room)
                here = self.look(beta, rule["seeds"], *limits())
                if here is None:
                    waits = True
                    break
                before, found[beta] = shortest(), here
                if cost(beta) > rule["worse"] * before and math.isfinite(before):
                    break
                at += 1
            if waits:
                return None
        if not math.isfinite(shortest()):
            self.phase = NOT_THERE
            return None
        for halving in range(1, rule["halvings"] + 1):
            middle = best()
            near = [rounded(middle + way * room / 2 ** halving) for way in (-1, 1)]
            looked = {beta: self.look(beta, rule["more"], *limits()) for beta in (*near, middle)}
            if None in looked.values():
                return None
            found.update(looked)
        return best(), found

    def raced(self, best: dict, slow: float, typical: float) -> list[dict] | None:
        field, longest = drawn_profiles(best, slow, self.plan, self.carried), self.longest(slow)
        rungs, few = self.plan["profiles"]["rungs"], self.plan["profiles"]["few"]
        looked = {name_of(profile): self.ask(profile, min(few, rungs[0][1]), longest) for profile in field}
        if None in looked.values():
            return None
        lost = [profile for profile in field if self.hopeless(looked[name_of(profile)], typical)]
        self.card["left_at_once"] = [name_of(profile) for profile in lost]
        field = [profile for profile in field if profile not in lost] or field
        for place, (_count, seeds) in enumerate(rungs):
            held = {name_of(profile): self.ask(profile, seeds, longest) for profile in field}
            if None in held.values():
                return None
            found = {arm: told(rows) for arm, rows in held.items()}
            ranked = sorted(field, key=lambda profile: (not serves(found[name_of(profile)], self._loose(seeds)), found[name_of(profile)]["slow"]))
            self.card.setdefault("raced", []).append([{"arm": name_of(profile), **{key: found[name_of(profile)][key] for key in ("seeds", "there", "held", "slow", "typical")}} for profile in ranked])
            self.ranked = ranked + [profile for profile in self.ranked if profile not in ranked]
            field = ranked[:rungs[place + 1][0]] if place + 1 < len(rungs) else ranked
        self.card["ranked_in_units"] = [{"shape": one["shape"], "from": one["from_beta"] / best["to_beta"], "to": one["to_beta"] / best["to_beta"], "over": one["over_sweeps"] / slow} for one in self.ranked]
        return field

    def _loose(self, seeds: int) -> dict:
        bars = self.plan["bars"]
        return dict(bars, there=max(0.5, bars["there"] - 1.0 / math.sqrt(seeds)), held=max(0.5, bars["held"] - 0.1))

    def run(self) -> dict:
        self.asks, bars = [], self.plan["bars"]
        walked = self.walked()
        if walked is None:
            return self.told()
        beta, found = walked
        best, slow = steady(beta), found[beta]["slow"]
        self.card = {"steady": best, "walk": {f"{at:g}": found[at] for at in sorted(found)}}
        self.phase = PROFILES
        ranked = self.raced(best, slow, found[beta]["typical"])
        if ranked is None:
            return self.told()
        self.phase, first = SURELY, ranked[0]
        self.card["moving"] = first
        fresh = {name: self.ask(profile, self.plan["sure"]["seeds"], self.longest(slow) if name != "own" else self.plan["longest"], sure=True) for name, profile in (("steady", best), ("moving", first), ("own", steady(self.own)))}
        if None in fresh.values():
            return self.told()
        self.phase = DONE
        against = beside(fresh["moving"], fresh["steady"])
        faster = against["p_sooner"] < bars["p_below"] and against["slow_times"] >= bars["faster"] and serves(told(fresh["moving"]), bars)
        chosen = "moving" if faster else "steady"
        self.card.update(sure={name: told(rows, sure=True) for name, rows in fresh.items()}, moving_beside_steady=against, moving_beside_own=beside(fresh["moving"], fresh["own"]), steady_beside_own=beside(fresh["steady"], fresh["own"]), chosen=chosen, profile=self.card[chosen])
        return self.told()

    def told(self) -> dict:
        return {"contract": CONTRACT, "phase": self.phase, "own_beta": self.own, "owed": len(self.asks), "plan": self.plan, **self.card}


__all__ = ["AGAIN", "CONTRACT", "DONE", "DOUBLINGS", "FACTORS", "MOVING", "NOT_THERE", "ONE_STEP", "PLAN", "PROFILES", "ROW", "SAID", "STEADY", "STRAIGHT", "SURELY", "SURE_SEEDS", "WALK", "Search", "beside", "beta_at", "bottom", "bottoms", "by_arm", "curve_of", "drawn_profiles", "follows_size",
           "goal_of", "interval", "key_of", "moving", "name_of", "one", "serves", "slow_quarter", "stages", "start_edges", "stays", "STAYS", "steady", "steady_arms", "still_to_wait", "times_of", "told", "with_size"]
