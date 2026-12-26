from __future__ import annotations

import json
import re
from pathlib import Path

from graph_scale_dynamics.db.control_documents import ControlDocument, study_mutation
from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.domain.seeds import COOLED_FROM, is_cooled
from graph_scale_dynamics.operations import law_names
from graph_scale_dynamics.scheduling import fleet_engine, pressed
from graph_scale_dynamics.services.worker import cooled, random_sources

CONTRACT = "gsd-hand-crafted-1"
FLAG = "hand_crafted"
BY = "a hand-crafted law"
WORDS = "hand-crafted"
SIZES = (64, 256, 1024, 4096)
FIRST = (64, 256)
SEEDS_AT_ONCE = 32
WORK = 5 * 10 ** 13
NOTE_LENGTH = 300
FOUND_SHOWN = 8
JUDGED_AT = 1024
JOIN_WORDS = ("once every start of a law written by hand has settled at N=1,024, the smallest size at which the probes tell most laws apart, what its eight starts ended as is set against the same reading of every law "
              "of the dexes read in and of every law run here for the dex; where no law ends so, the law is written to the import folder as a file and gets the dex's own runs, at every size")
STOPPED = "its hand-crafted runs were stopped on the Custom page"
SAID = ("a law written by hand on the Custom page or the command line, most often another law with a coupling, a term or its temperature changed; it is "
        "kept under its own fingerprint, held in the push's campaign, run from every start chosen at every size chosen, each run first with the work a film "
        "may spend rather than the fleet's first budget and then in further rounds until its chain has settled (`operations/to_the_end.py`), and each run is filmed once it is in")
BLANK = {"dsl_version": 2, "init": "empty",
         "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}],
         "dynamics": {"kind": "equilibrium", "beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 250}}


def document(repo) -> dict:
    found = ControlDocument(repo, FLAG, default={}).read()
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT else {"contract": CONTRACT, "laws": []}


def _keep(repo, held: dict) -> None:
    ControlDocument(repo, FLAG).write(held, sort_keys=True)


def asked_by(law: str) -> str:
    return f"{BY} {str(law)[:16]}, {pressed.MARK}"


def spec_of(given: dict) -> dict:
    from graph_scale_dynamics.dsl import dsl
    if not isinstance(given, dict):
        raise ValueError("a hand-crafted law is an object with its terms and its dynamics")
    spec = {"dsl_version": dsl.DSL_VERSION, "init": "empty", "terms": given.get("terms"), "dynamics": given.get("dynamics")}
    problems = dsl.validate(spec, complexity_budget=max(1, dsl.complexity(spec)) if isinstance(spec["terms"], list)
                            and all(isinstance(term, dict) for term in spec["terms"]) else 1)
    if problems:
        raise ValueError("; ".join(problems))
    return dsl.normalize(dict(spec, dynamics={key: value for key, value in spec["dynamics"].items() if key != "sweeps"}))


def edited(spec: dict, *, weights=(), drop=(), beta: float | None = None, swap: float | None = None, locality: float | None = None) -> dict:
    from copy import deepcopy
    from graph_scale_dynamics.dsl import dsl
    out = deepcopy(spec)
    for given in weights:
        name, _, weight = str(given).rpartition("=")
        op, _, param = name.partition(":")
        if op == "beta_scale":
            scale, _, number = weight.partition(":")
            out["dynamics"]["beta_scale"] = {"scale": scale, **({dsl.BETA_NUMBERS.get(scale, "number"): float(number)} if number else {})}
            continue
        if op not in dsl.OPERATORS:
            raise ValueError(f"no term {op!r}: the terms are {', '.join(dsl.OPERATORS)}")
        key, _, value = param.partition("=")
        params = {key: int(value)} if param else None
        held = [term for term in out["terms"] if term["op"] == op and (params is None or term.get("params") == params)]
        if len(held) > 1:
            raise ValueError(f"this law has {len(held)} {op} terms: name one by its k, {op}:k=4={weight}")
        if held:
            held[0]["coeff"]["c0"] = float(weight)
        else:
            out["terms"].append({"op": op, "params": params or {}, "coeff": {"c0": float(weight), "scale": "one"}})
    for op in drop:
        if not any(term["op"] == op for term in out["terms"]):
            raise ValueError(f"this law has no term {op!r} to drop")
        out["terms"] = [term for term in out["terms"] if term["op"] != op]
    dynamics = out["dynamics"]
    if beta is not None:
        dynamics["beta"] = float(f"{float(beta):.12g}")
    if swap is not None:
        rest = float(f"{(1.0 - float(swap)) / 2.0:.12g}")
        dynamics["move_mix"] = {"add": rest, "delete": rest, "swap": float(swap)}
    if locality is not None:
        dynamics["locality"] = float(locality)
    return out


def uneven(mix: dict) -> bool:
    return abs(float(mix["add"]) - float(mix["delete"])) > 1e-9


def mix_said(mix: dict) -> str:
    return f"{100 * mix['add']:g}% add, {100 * mix['delete']:g}% cut, {100 * mix.get('swap', 0.0):g}% swap"


def changed(before: dict | None, after: dict) -> list[str]:
    from graph_scale_dynamics.services.worker import law_at_size
    if before is None:
        return []

    def named(spec: dict) -> dict[str, dict]:
        return {term["op"] + "".join(f" {key}={value}" for key, value in sorted(term["params"].items())): term["coeff"] for term in spec["terms"]}

    def weight(coeff: dict) -> str:
        scale = coeff["scale"] if coeff["scale"] != "power" else f"N^{coeff['p']:g}"
        return f"{coeff['c0']:+g}" + ("" if scale == "one" else f" x {scale}")

    old, new = named(before), named(after)
    said = [f"{name} {weight(old[name])} to {weight(new[name])}" for name in new if name in old and old[name] != new[name]]
    said += [f"{name} {weight(new[name])} added" for name in new if name not in old] + [f"{name} removed" for name in old if name not in new]
    was, now = before["dynamics"], after["dynamics"]
    if was.get("beta_scale") != now.get("beta_scale"):
        said.append(f"{law_at_size.words(before)} to {law_at_size.words(after)}")
        was = {**was, "beta": now.get("beta")}
    for key in sorted({*was, *now} - {"kind", "sweeps", "beta_scale"}):
        if was.get(key) == now.get(key):
            continue
        if key == "move_mix":
            said.append(f"moves {mix_said(was[key])} to {mix_said(now[key])}" if uneven(was[key]) or uneven(now[key]) else f"swaps {was[key].get('swap', 0.0):g} to {now[key].get('swap', 0.0):g}")
        elif isinstance(was.get(key), (int, float)) and isinstance(now.get(key), (int, float)) and not isinstance(now.get(key), bool):
            said.append(f"{key} {was[key]:g} to {now[key]:g}")
        else:
            said.append(f"{key} {json.dumps(was.get(key))} to {json.dumps(now.get(key))}")
    return said


def laws_named(repo, text: str, most: int = FOUND_SHOWN) -> list[str]:
    parts = [part for part in re.split(r"[^0-9a-f]+", re.sub(r"^\s*c\d+\s+", "", str(text or "").lower())) if part]
    if not parts or re.search(r"[^0-9a-f~\s.\u2026]", re.sub(r"^\s*c\d+\s+", "", str(text).lower())):
        return []
    begins, holds = "%".join(parts) + "%", "%" + "%".join(parts) + "%"
    found = [str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT candidate_id FROM candidate_specs WHERE candidate_id LIKE ? ORDER BY CASE WHEN candidate_id LIKE ? THEN 0 WHEN candidate_id LIKE ? THEN 1 ELSE 2 END, candidate_id LIMIT ?",
        (holds, begins, "%" + parts[-1], int(most))).fetchall()]
    in_order = re.compile(".*".join(parts))
    return [*found, *(law for law, now in law_names.known(repo).items() if law not in found and in_order.search(now))][:int(most)]


def _spec_held(repo, law: str) -> tuple[str, dict]:
    given = str(law or "").strip()
    if not given:
        raise ValueError("name the law to start from")
    found = laws_named(repo, given, 2)
    if len(found) == 2 and found[0].startswith(given) and not found[1].startswith(given):
        found = found[:1]
    if len(found) != 1:
        raise ValueError(f"{'no law' if not found else 'more than one law'} of this folder has {given!r} in its name")
    return found[0], json.loads(repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (found[0],)).fetchone()["spec_json"])


def checked(repo, given: dict) -> dict:
    from graph_scale_dynamics.dsl import dsl
    try:
        spec = spec_of(given)
    except (TypeError, ValueError, KeyError) as exc:
        return {"problems": [part for part in str(exc).split("; ") if part]}
    law, spec = law_names.used_here(repo, spec)
    held = repo.conn.execute("SELECT 1 FROM campaign_candidates WHERE candidate_id=? LIMIT 1", (law,)).fetchone() is not None
    return {"problems": [], "law": law, "today": law_names.today(spec), "spec": spec, "here": held, "complexity": dsl.complexity(spec), "floor": floor_of(spec)}


def floor_of(spec: dict) -> float | None:
    from graph_scale_dynamics.research import degree_screen
    try:
        found = degree_screen.floor_per_node(spec, SIZES[0])
    except (ArithmeticError, KeyError, TypeError, ValueError):
        return None
    return None if found is None else round(float(found), 6)


def _list_of(found, every, what: str) -> list:
    chosen = list(every) if found is None else found
    if not isinstance(chosen, list) or not chosen or len(set(map(str, chosen))) < len(chosen) or any(one not in every for one in chosen):
        raise ValueError(f"choose {what} from {', '.join(f'{one:,}' if isinstance(one, int) else str(one) for one in every)}")
    return [one for one in every if one in chosen]


def budget_scale(spec: dict, n: int) -> float:
    from graph_scale_dynamics.scheduling.limits import work_budget
    return max(1.0, float(WORK) / max(1.0, float(work_budget(spec, int(n)))))


@study_mutation
def press(repo, body: dict) -> dict:
    from graph_scale_dynamics.operations import focus, push, push_ladder, push_reach, to_the_end
    from graph_scale_dynamics.scheduling.job_creation import starts_asked
    state = focus._loaded(repo)
    base, before = _spec_held(repo, body["from"]) if body.get("from") else (None, None)
    law, spec = law_names.used_here(repo, spec_of(body.get("spec")))
    seeds = body.get("seeds", 1)
    if isinstance(seeds, bool) or not isinstance(seeds, int) or not 1 <= seeds <= SEEDS_AT_ONCE:
        raise ValueError(f"seeds are one to {SEEDS_AT_ONCE} at a time")
    note = str(body.get("note") or "").strip()[:NOTE_LENGTH]
    known = push_ladder.PUSH in state["campaigns"]
    campaign = str(push_ladder.campaign(repo, state))
    if not known:
        focus.save(repo, state)
    ladder = {int(n) for n in (repo.campaign(campaign) or {}).get("spec", {}).get("ladder") or SIZES}
    sizes = _list_of(body.get("sizes"), [n for n in SIZES if n in ladder] if body.get("sizes") is not None else [n for n in FIRST if n in ladder], "sizes")
    starts = list(starts_asked((repo.campaign(campaign) or {}).get("spec") or {}, body.get("starts")))
    cooling = cooled.asked(body.get("cooling"), spec, sizes)
    reach = push_reach.reading(repo, law, push.seed_sizes(repo, law, state), sizes)
    refused = next((found for n in sizes if (found := push_reach.judge(reach, n, push_reach.BOTH)) is not None), None)
    if refused is not None:
        raise ValueError(push_reach.words(refused))
    push_ladder._held(repo, campaign, law, spec, operator=True)
    store = push_ladder._store(repo, campaign)
    ran, made, runs, begin = push.seeds_ran(repo, law), 0, [], random_sources.first_seed(fleet_engine.source_asked(repo)) + (COOLED_FROM if cooling else 0)
    for n in sizes:
        for start in starts:
            taken = (ran.get((start, n)) or {}).get("asked") or set()
            free = [seed for seed in range(begin, begin + len(taken) + seeds) if seed not in taken][:seeds]
            policy = {"one_shot": to_the_end.one_shot(store.spec, n, law, spec, cooling=cooling)}
            how = {"execution": policy} if cooling is None else {"carried": {"sweeps_multiplier": cooled.first_look(cooling, spec), "execution_overrides": policy}}
            made += int(store.enqueue_seeds(campaign, law, n, seeds=len(free), queue_order=0, named=free, starts=[start], by=asked_by(law),
                                            budget_scale=budget_scale(store.spec, n), **how) or 0)
            runs += [[n, start, seed] for seed in free]
    held = document(repo)
    entry = next((one for one in held["laws"] if one["law"] == law), None)
    if entry is None:
        entry = {"law": law, "made_utc": utc_now(), "from": base if base != law else None, "changed": changed(before, spec) if base != law else [], "runs": [], "films": True,
                 "refused": {}}
        held["laws"].append(entry)
    entry.update(asked_utc=utc_now(), campaign=campaign, films=body.get("films") is not False, stopped_utc=None, note=note or entry.get("note") or "")
    entry["runs"] = sorted([*entry["runs"], *(run for run in runs if run not in entry["runs"])])
    if cooling:
        entry.setdefault("cooled", {}).update({key_of(run): cooling for run in runs})
    _keep(repo, held)
    return {"law": law, "campaign": campaign, "sizes": sizes, "starts": starts, "queued": made, "changed": entry["changed"],
            "said": f"{made} run{'' if made == 1 else 's'} queued ({len(starts)} start{'' if len(starts) == 1 else 's'} at "
                    f"{' and '.join(f'N={n:,}' for n in sizes)}), before the fleet's other work"
                    + (f", each {cooled.words(cooling)}" if cooling else "") + (", each filmed to its chain's end once it is in" if entry["films"] else "")}


@study_mutation
def stop(repo, law: str) -> dict:
    held = document(repo)
    entry = _entry(held, law)
    entry["stopped_utc"] = utc_now()
    _keep(repo, held)
    let_go, ended = repo.end_runs_asked_by(asked_by(entry["law"]), reason=STOPPED)
    return {"law": entry["law"], "let_go": let_go, "ended": ended,
            "said": f"{let_go} waiting run{'' if let_go == 1 else 's'} let go and {ended} under way ended; what has run stays"}


def _entry(held: dict, law: str) -> dict:
    found = [one for one in held["laws"] if one["law"].startswith(str(law or "").strip() or "?")]
    if len(found) != 1:
        raise ValueError(f"{'no' if not found else 'more than one'} hand-crafted law starts {law!r}")
    return found[0]


def done_runs(repo, law: str) -> dict[tuple[int, str, int], str]:
    order = ("cancelled", "failed", "queued", "leased", "done")
    out: dict[tuple[int, str, int], str] = {}
    for row in repo.conn.execute("SELECT n, start, seed, status FROM jobs WHERE candidate_id=? AND kind='simulate' AND seed IS NOT NULL", (str(law),)).fetchall():
        key, status = (int(row["n"]), str(row["start"]), int(row["seed"])), str(row["status"])
        if key not in out or order.index(status) > order.index(out[key]):
            out[key] = status
    return out


@study_mutation
def keep(repo) -> int:
    from graph_scale_dynamics.operations import films
    held = document(repo)
    asked = told = 0
    for entry in held["laws"]:
        if not entry.get("films") or entry.get("stopped_utc"):
            continue
        owed = [run for run in entry["runs"] if key_of(run) not in entry["refused"] and key_of(run) not in entry.setdefault("filmed", [])]
        if not owed:
            continue
        ended = done_runs(repo, entry["law"])
        for n, start, seed in owed:
            if ended.get((n, start, seed)) != "done":
                continue
            found = films.ask(repo, law=entry["law"], n=n, start=start, seed=seed)
            if found.get("refused"):
                entry["refused"][key_of((n, start, seed))] = str(found["refused"])[:NOTE_LENGTH]
            else:
                entry["filmed"].append(key_of((n, start, seed)))
                asked += 1 if found.get("asked") else 0
            told += 1
    if told:
        _keep(repo, held)
    return asked


def key_of(run) -> str:
    n, start, seed = run
    return f"{int(n)}:{start}:{int(seed)}"


def said_of(repo, law: str) -> dict | None:
    entry = next((one for one in document(repo)["laws"] if one["law"] == str(law)), None)
    return None if entry is None else {key: entry.get(key) for key in ("law", "from", "changed", "made_utc", "note")}


def operators() -> list[dict]:
    from graph_scale_dynamics.dsl import dsl
    return [{"op": op, "cost": held["cost"], "params": {name: list(span) for name, span in held["params"].items()}} for op, held in dsl.OPERATORS.items()]


def law_shown(repo, entry: dict, films_by_key: dict[str, dict]) -> dict:
    ended = done_runs(repo, entry["law"])
    runs = []
    for n, start, seed in entry["runs"]:
        film = films_by_key.get(key_of((n, start, seed)))
        runs.append({"n": n, "start": start, "seed": seed, "status": ended.get((n, start, seed), "cancelled"), "film": film,
                     "refused": entry["refused"].get(key_of((n, start, seed))), "cooled": cooled.words((entry.get("cooled") or {}).get(key_of((n, start, seed)))) or None})
    return {**{key: entry.get(key) for key in ("law", "from", "changed", "note", "made_utc", "asked_utc", "stopped_utc", "campaign", "films", "judged")}, "runs": runs,
            "saved": saved(entry, _spec_held(repo, entry["law"])[1]),
            "going": not entry.get("stopped_utc") and any(run["status"] in ("queued", "leased") or (run["film"] or {}).get("status") in ("submitted", "running") for run in runs)}


def saved(entry: dict, spec: dict) -> dict:
    from graph_scale_dynamics.operations import law_code
    return {"law": entry["law"], "label": law_code.short(entry["law"]), "note": entry.get("note") or "", "from": entry.get("from"), "changed": entry.get("changed") or [], "spec": spec}


def _classes_there(root: Path, state: dict | None, at: int) -> dict[str, str]:
    from graph_scale_dynamics.observability import conditions as C, rung_starts, schemes as S
    from graph_scale_dynamics.operations import dex, dex_check, dex_groups
    out: dict[str, str] = {}
    for record in dex_check.records(state) if state else []:
        path = dex_check.path_of(Path(root) / "import", str(record.get("bundle")))
        if path is None:
            continue
        try:
            part = dex.read_in(path)
        except (OSError, ValueError, KeyError):
            continue
        for law, by_n in dex_groups.readings_by_law(part.get("rungs") or []).items():
            if at not in by_n:
                continue
            chains = {"rungs": [dict(rung_starts.sides_of_per_start(by_n[n]["per_start"]), n=int(n)) for n in sorted(by_n) if int(n) <= at]}
            found = S.conditions(None, chains, at, wanted=C.wanted_degree(((part.get("laws") or {}).get(law) or {}).get("spec")))
            if found:
                out.setdefault(json.dumps(C.class_of(found)), str(law))
    return out


def _classes_here(repo, state: dict | None, at: int) -> dict[str, str]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import dex_check, dex_groups, study_seed
    home = study_seed.campaign_of(state)
    out: dict[str, str] = {}
    for law in dex_check.laws_held(repo, home) if home else []:
        found = dex_groups.conditions_of(repo, home, law, at)
        if found:
            out.setdefault(json.dumps(C.class_of(found)), law)
    return out


def class_at(repo, entry: dict, at: int = JUDGED_AT) -> list | None:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import dex_groups
    found = dex_groups.conditions_of(repo, entry["campaign"], entry["law"], at)
    if not found or not set(found["starts"]) >= {start for n, start, seed in entry["runs"] if n == at and not is_cooled(seed)}:
        return None
    return None if any(cell["state"] in (C.IS_MOVING, C.IS_REFUSED) for cell in found["starts"].values()) else C.class_of(found)


def owed_a_class(repo, entry: dict, starts: set[str]) -> bool:
    if entry.get("judged") or {start for n, start, seed in entry["runs"] if n == JUDGED_AT and not is_cooled(seed)} < starts:
        return False
    ended = done_runs(repo, entry["law"])
    return all(ended.get((n, start, seed)) == "done" for n, start, seed in entry["runs"] if n == JUDGED_AT and not is_cooled(seed))


@study_mutation
def join(repo, root) -> list[dict]:
    from graph_scale_dynamics.domain.campaign import start_names
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import focus, hand_fed, imports, law_code, study_seed
    held, told, known, state = document(repo), [], None, focus.load(repo)
    if state is None:
        return []
    for entry in held["laws"]:
        if not owed_a_class(repo, entry, set(start_names((repo.campaign(str(entry["campaign"])) or {}).get("spec") or {}))):
            continue
        found = class_at(repo, entry)
        if found is None:
            continue
        if known is None:
            known = {**_classes_here(repo, state, JUDGED_AT), **_classes_there(Path(root), state, JUDGED_AT)}
        like = known.get(json.dumps(found))
        reads = found[0] not in (C.NO_START_READS, C.UNREAD_CLASS)
        listed = entry["law"] in {law for record in study_seed.records(state) if study_seed.selected(record) for law in {*(record.get("laws") or {}), *(record.get("laws_only") or {})}}
        entry["judged"] = {"utc": utc_now(), "n": JUDGED_AT, "class": found, "name": C.class_name(found), "like": None if like == entry["law"] else like, "new": reads and like is None, "listed": listed, "file": None}
        if reads and like is None and not listed:
            folder = Path(root) / imports.FOLDER
            name = f"hand_crafted_{law_code.short(entry['law']).replace('~', '_')}.json"
            folder.mkdir(parents=True, exist_ok=True)
            part = folder / f".{name}.partial"
            part.write_text(json.dumps(hand_fed.file_of([saved(entry, _spec_held(repo, entry["law"])[1])], JOIN_WORDS), indent=1) + "\n", encoding="utf-8")
            part.replace(folder / name)
            entry["judged"]["file"] = name
            known[json.dumps(found)] = entry["law"]
        told.append({"law": entry["law"][:16], "class": entry["judged"]["name"], "new": entry["judged"]["new"], "file": entry["judged"]["file"]})
    if told:
        _keep(repo, held)
    return told


FILM_KEYS = ("attempt", "status", "file", "end", "ends", "end_said", "error", "left", "waits", "cover")


def reading(repo, law: str | None = None, find: str | None = None) -> dict:
    from graph_scale_dynamics.domain.campaign import start_names
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import films, focus, hand_fed, push_ladder
    base = {"law": None, "spec": BLANK} if not law else dict(zip(("law", "spec"), _spec_held(repo, law), strict=True))
    if find is not None:
        return {"contract": CONTRACT, "find": find, "found": laws_named(repo, find)}
    state = focus.load(repo)
    campaign = ((state or {}).get("campaigns") or {}).get(push_ladder.PUSH)
    entries = document(repo)["laws"]
    every: dict[str, dict[str, dict]] = {}
    for film in films.timed(repo, films.films_of(repo)) if entries else []:
        shown = {key: film.get(key) for key in FILM_KEYS}
        shown.update(file=(film.get("film") or {}).get("file"), cover=bool((film.get("cover") or {}).get("artifact")))
        every.setdefault(film["law"], {}).setdefault(key_of((film["n"], film["start"], film["seed"])), shown)
    return {"contract": CONTRACT, "said": SAID, "file": hand_fed.CONTRACT, "join": {"n": JUDGED_AT, "said": JOIN_WORDS}, "base": base, "operators": operators(), "scales": list(dsl.SCALES), "beta_scales": list(dsl.BETA_SCALES),
            "cooling": {"said": cooled.SAID, "over_sweeps": cooled.MOST_SWEEPS}, "limits": {"c0": dsl._COEF_BOUND, "power": list(dsl._POWER_BOUNDS), "rise": dsl._RISE_BOUND, "beta": 100, "locality": 1}, "sizes": list(SIZES), "first": list(FIRST),
            "starts": start_names((repo.campaign(str(campaign)) or {}).get("spec") or {}) if campaign else {}, "focus": state is not None,
            "laws": [law_shown(repo, entry, every.get(entry["law"]) or {}) for entry in entries[::-1]]}


def words(found: dict) -> str:
    lines = []
    for law in found["laws"]:
        lines.append(f"{law['law'][:12]}  made {law['made_utc']}" + (f" from {law['from'][:12]}: {', '.join(law['changed'])}" if law.get("from") else "")
                     + (f"  ({law['note']})" if law.get("note") else "") + ("  stopped" if law.get("stopped_utc") else ""))
        for run in law["runs"]:
            film = run["film"] or {}
            said = film.get("end_said") or film.get("error") or run["refused"] or film.get("status") or "no film yet"
            lines.append(f"    N={run['n']:<5} {run['start']:<12} seed {run['seed']}  {run['status']:<9}  {said}" + (f"  {run['cooled']}" if run["cooled"] else "") + (f"  {film['file']}" if film.get("file") else ""))
    return "\n".join(lines) or "no hand-crafted law in this folder yet"


__all__ = ["BLANK", "BY", "CONTRACT", "FIRST", "FLAG", "SAID", "SIZES", "WORDS", "asked_by", "budget_scale", "changed", "checked", "document", "done_runs", "edited",
           "JOIN_WORDS", "JUDGED_AT", "class_at", "join", "keep", "laws_named", "operators", "press", "reading", "said_of", "saved", "spec_of", "stop", "words"]
