from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import sys
import time
from copy import deepcopy
from pathlib import Path

from graph_scale_dynamics.dsl.dsl import fingerprint
from graph_scale_dynamics.research import cooled_moves
from graph_scale_dynamics.research import temperature_profile as T
from graph_scale_dynamics.resources import committed

CONTRACT = "gsd-temperature-search-1"
CRITERION = "temperature_1_criterion.json"
SIZES = (64, 256)
CARRIED = 6
LARGER = {"walk": {"seeds": 16, "halvings": 1, "more": 32}, "late": 6.0, "profiles": {"rungs": [[12, 8], [4, 24], [2, 48]]}, "sure": {"seeds": 60}}
SAID = ("the temperature a law is run at, found for one law at a time: python3 -m graph_scale_dynamics.research.temperature_search queue <the law's file> ... --rows <folder>. Each law's runs are kept as they end, so a stop loses nothing and the same command goes on; what is owed next is worked out from the runs alone. "
        "At the first size every kind of profile is tried; the best of them, in units of the best steady temperature and of the time it needs, go first at the next")


def merged(plan: dict, more: dict) -> dict:
    out = deepcopy(plan)
    for key, value in more.items():
        out[key] = merged(out[key], value) if isinstance(value, dict) and isinstance(out.get(key), dict) else deepcopy(value)
    return out


def plan_of(n: int, more: dict | None = None) -> dict:
    more = (more or {}).get(str(int(n)), {}) if any(str(key).isdigit() for key in more or {}) else more
    return merged(merged(T.PLAN, {} if int(n) <= SIZES[0] else LARGER), more or {})


def law_in(path) -> dict:
    from graph_scale_dynamics.operations import hand_fed
    found = json.loads(Path(path).read_text(encoding="utf-8"))
    specs = [found] if isinstance(found, dict) and "terms" in found else hand_fed.specs_of(found)
    if len(specs) != 1:
        raise ValueError(f"{path} holds {len(specs)} laws, where a file of one is read")
    hand_fed.law_of(specs[0])
    return specs[0]


def refused(spec: dict, n: int) -> str | None:
    if spec["dynamics"].get("zero_temperature"):
        return "it runs at zero temperature: there is none to look for"
    if not cooled_moves.covers(spec, n):
        return f"no engine here makes its runs without the refused moves at {n:,} nodes"
    if T.goal_of(spec, n) is None:
        return "the program knows no lowest energy of it, so it cannot be told when a run is there"
    return None


def kept(path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    whole = path.read_text(encoding="utf-8").split("\n")
    return [row for line in whole[:-1] if line and (row := json.loads(line))["contract"] in (T.ROW, T.STAYS)]


def _one(job: tuple) -> dict:
    spec, n, given = job
    if "stays" in given:
        return T.stays(spec, n, given["profile"]["to_beta"], given["seed"], start=given["start"], sweeps=given["stays"])
    return T.one(spec, n, given["profile"], given["seed"], **{key: value for key, value in given.items() if key not in ("profile", "seed")})


def made(spec: dict, n: int, asks: list[dict], path, cores: int, say=None) -> list[dict]:
    path, out = Path(path), []
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and (text := path.read_bytes()) and not text.endswith(b"\n"):
        path.write_bytes(text[:text.rfind(b"\n") + 1])
    with multiprocessing.get_context("spawn").Pool(min(cores, max(1, len(asks)))) as pool, path.open("a", encoding="utf-8") as rows:
        for row in pool.imap_unordered(_one, [(spec, n, given) for given in asks]):
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            out.append(row)
            if say is not None:
                say(row, len(asks) - len(out))
    return out


def latest(rows: list[dict]) -> list[dict]:
    held: dict[tuple, dict] = {}
    for row in rows:
        key = (row["n"], row["start"], row["arm"], row["seed"])
        if key not in held or row["longest"] >= held[key]["longest"]:
            held[key] = row
    return list(held.values())


def carried_over(cards: list[dict]) -> list[dict]:
    return [] if not cards else cards[-1].get("ranked_in_units", [])[:CARRIED]


def search(spec: dict, n: int, path, *, cores: int, plan: dict | None = None, carried=(), say=None) -> dict:
    plan = plan_of(n, plan)
    while True:
        looked = T.Search(float(spec["dynamics"]["beta"]), latest([row for row in kept(path) if row["n"] == n and row["contract"] == T.ROW]), plan, carried=carried)
        card = looked.run()
        if not looked.asks:
            return dict(card, law=fingerprint(spec), n=n)
        if say is not None:
            say(f"N={n}, {card['phase']}: {len(looked.asks)} runs")
        made(spec, n, looked.asks, path, cores)


def mapped(criterion: dict, path, *, cores: int, say=None, only=None) -> None:
    from graph_scale_dynamics.research import race
    spec, have = race.law(criterion["law"][:8]), {(row["contract"], row["n"], row["start"], row["arm"], row["seed"]) for row in kept(path)}
    for part in criterion["stays"]:
        asks = [{"profile": T.steady(beta), "seed": seed, "start": part["start"], "stays": part["sweeps"]} for beta in part["betas"] for seed in range(part["seeds"]) if (T.STAYS, part["n"], part["start"], T.name_of(T.steady(beta)), seed) not in have]
        if asks and only in (None, part["n"]):
            rows = made(spec, part["n"], asks, path, cores)
            if say is not None:
                for beta in part["betas"]:
                    held = [row["held"] for row in rows if row["profile"]["to_beta"] == beta]
                    say(f"N={part['n']} put there, beta {beta:g}: stands on it {sum(held) / max(1, len(held)):.4f} of {part['sweeps']:.3g} sweeps, least {min(held, default=1):.4f}")
    for part in criterion["map"]:
        if only is not None and part["n"] != only:
            continue
        for start in part.get("starts", ["empty"]):
            for profile in part["profiles"]:
                asks = [{"profile": profile, "seed": seed, "longest": part["longest"], "start": start} for seed in range(part.get("first", 0), part.get("first", 0) + part["seeds"]) if (T.ROW, part["n"], start, T.name_of(profile), seed) not in have]
                begun = time.time()
                rows = made(spec, part["n"], asks, path, cores) if asks else []
                if say is not None and rows:
                    found = T.told(rows)
                    say(f"N={part['n']} {start} {T.name_of(profile)}: {found['there']} of {found['seeds']} there, middle {found['middle']:.3g}, slowest quarter {found['slow']:.3g}, held {found['held']}, {time.time() - begun:.0f} s")


def queue(files, folder, *, cores: int, sizes=SIZES, plan: dict | None = None, say=print) -> list[dict]:
    out = []
    for file in files:
        spec = law_in(file)
        law, cards = fingerprint(spec), []
        for n in sizes:
            why = refused(spec, n)
            if why is not None:
                cards.append({"contract": T.CONTRACT, "law": law, "n": n, "phase": "refused", "why": why})
                say(f"{law[:8]}: {why}")
                break
            card = search(spec, n, Path(folder) / f"{law[:16]}.jsonl", cores=cores, plan=plan, carried=carried_over(cards), say=lambda line: say(f"{law[:8]} {line}"))
            cards.append(card)
            say(f"{law[:8]} N={n}: " + words(card))
            if card["phase"] != T.DONE:
                break
        found = T.with_size([one["n"] for one in cards if one["phase"] == T.DONE], latest(kept(Path(folder) / f"{law[:16]}.jsonl")), T.PLAN["bars"])
        if found is not None:
            say(f"{law[:8]}: " + follows(found))
        card = {"contract": CONTRACT, "law": law, "made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sizes": cards, "with_size": found}
        (Path(folder) / f"{law[:16]}_card.json").write_text(json.dumps(card, indent=1) + "\n", encoding="utf-8")
        out.append(card)
    return out


def follows(found: dict) -> str:
    line = found["slow"]["plus_log_N"]
    return (f"the best steady temperature follows the size as beta {line['beta']:.2f} {line['rate']:+.2f} x ln(N/{found['slow']['at']}) ({line['rate_in'][0]:.2f} to {line['rate_in'][1]:.2f}), a line through N={', '.join(map(str, found['slow']['sizes']))}: "
            + ", ".join(f"{said['beta']:.2f} at {int(n):,}" for n, said in list(line["says"].items())[:3]) + ", none of which was run")


def words(card: dict) -> str:
    if card["phase"] != T.DONE:
        return card.get("why") or card["phase"]
    sure, own, times = card["sure"], card["own_beta"], card["moving_beside_steady"]
    chosen, as_drawn = sure[card["chosen"]], card[f"{card['chosen']}_beside_own"]
    return (f"{T.name_of(card['profile'])}. The slowest quarter of {chosen['seeds']} fresh seeds needs {chosen['slow']:.3g} sweeps, {as_drawn['slow_times']:.2f} times sooner than at beta {own:g} as drawn ({as_drawn['slow_in'][0]:.2f} to {as_drawn['slow_in'][1]:.2f}); it stands on its final form {chosen['held']:.1%} of as long again. "
            f"The best changing one, {T.name_of(card['moving'])}, against the best steady one, {T.name_of(card['steady'])}: {times['slow_times']:.2f} times as fast ({times['slow_in'][0]:.2f} to {times['slow_in'][1]:.2f}), sooner in {times['sooner']:.0%} of all pairs of seeds (p {times['p_sooner']:.2g})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m graph_scale_dynamics.research.temperature_search", description="which temperature, steady or changing along the run, brings a law soonest to its final form and holds it there")
    parts = parser.add_subparsers(dest="part", required=True)
    whole, study = parts.add_parser("queue"), parts.add_parser("map")
    whole.add_argument("law", nargs="+", help="the file a law's page saves")
    whole.add_argument("--n", type=int, action="append")
    whole.add_argument("--plan", help="a json file with what differs from the plan written here, for every size or under the size it is for")
    study.add_argument("--criterion", default=str(committed.path(CRITERION)))
    study.add_argument("--n", type=int)
    for part in (whole, study):
        part.add_argument("--rows", required=True, help="a folder for queue, a file for map")
        part.add_argument("--cores", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = parser.parse_args(argv)
    say = lambda line: print(line, flush=True)
    if args.part == "map":
        mapped(committed.read(args.criterion), args.rows, cores=args.cores, say=say, only=args.n)
        return 0
    queue(args.law, args.rows, cores=args.cores, sizes=tuple(args.n or SIZES), plan=json.loads(Path(args.plan).read_text(encoding="utf-8")) if args.plan else None, say=say)
    return 0


__all__ = ["CONTRACT", "CRITERION", "SAID", "SIZES", "carried_over", "follows", "kept", "latest", "law_in", "made", "mapped", "merged", "plan_of", "queue", "refused", "search", "words"]


if __name__ == "__main__":
    sys.exit(main())
