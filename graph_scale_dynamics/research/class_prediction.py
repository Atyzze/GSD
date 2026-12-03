from __future__ import annotations

import collections
import gzip
import json
import math
from pathlib import Path

CONTRACT = "gsd-class-prediction-1"
AT_N = 4096
NEIGHBOURS = 9
FOLDS = 5
PAPER_CLASSES = ("dense", "set", "shaped", "empty", "pairs", "rings", "sparse")
VERDICTS = ("forced", "shaped", "open")
LATTICE_DEGREES = {"square": 4, "triangular": 6, "cubic": 6, "bcc": 8, "fcc": 12, "tesseract": 8}


def _rows(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def caps_of(root: Path) -> dict[tuple, list[int]]:
    out: dict[tuple, list[int]] = collections.defaultdict(lambda: [0, 0])
    for row in _rows(Path(root) / "tables" / "chains.ndjson.gz"):
        if not row.get("ran"):
            continue
        key = (str(row["campaign_id"]), str(row["candidate_id"]), int(row["n"]), str(row["chain"]))
        out[key][0] += bool(row.get("ended_at_cap"))
        out[key][1] += 1
    return out


def specs_of(root: Path) -> dict[tuple, dict]:
    return {(str(row["campaign_id"]), str(row["candidate_id"])): row["spec"]
            for row in _rows(Path(root) / "tables" / "laws.ndjson.gz") if row.get("spec")}


def side_of(record: dict, ended: list[int]) -> dict:
    side = {quantity: {"mean": record[quantity]} for quantity in ("d_s", "d_V", "d_B", "d_w", "mean_degree",
                                                                  "giant_fraction") if record.get(quantity) is not None}
    if record.get("moved") is not None:
        side["moved"] = {"median": record["moved"]}
    side["ended_at_cap"] = {"seeds": int(ended[0]), "of": int(ended[1])}
    return side


def words_of_bundle(root: Path, at_n: int = AT_N) -> tuple[dict[tuple, dict], dict[tuple, dict]]:
    from graph_scale_dynamics.observability import conditions as C
    root = Path(root)
    caps, specs = caps_of(root), specs_of(root)
    words = {}
    for path in sorted(root.glob("campaign_*_reports_*/28-decision-engine.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        campaign = str(document["campaign_id"])
        chains = (document.get("body") or {}).get("every_chain") or {}
        columns = chains.get("value_columns") or []
        for law, entry in (chains.get("laws") or {}).items():
            here, below = {}, {}
            for start, rows in (entry.get("values") or {}).items():
                name = "given" if start in ("random", "given") else start
                by_n = {int(dict(zip(columns, row, strict=False))["n"]): dict(zip(columns, row, strict=False))
                        for row in rows}
                for n, into in ((int(at_n), here), (int(at_n) // 4, below)):
                    if n in by_n:
                        into[name] = side_of(by_n[n], caps.get((campaign, str(law), n, name), [0, 0]))
            if all(name in here for name in C.ORDER) and (campaign, str(law)) in specs:
                words[(campaign, str(law))] = {name: C.of_start(name, here[name], int(at_n),
                                                                below=below.get(name))["state"] for name in C.ORDER}
    return words, {key: specs[key] for key in words}


def paper_numbers(spec: dict) -> list[float]:
    from graph_scale_dynamics.research import degree_screen as D
    try:
        found = D.screen(spec)
    except (ArithmeticError, KeyError, TypeError, ValueError):
        found = {}
    return ([float(found.get("degree") or 0), float(found.get("gap") or 0), float(bool(found.get("pinned"))),
             float(found.get("shape_against_degree") or 0), float(found.get("per_node") or 0)]
            + [float(found.get("class") == name) for name in PAPER_CLASSES]
            + [float(found.get("verdict") == name) for name in VERDICTS])


def paper_cell(spec: dict, start: str) -> tuple:
    from graph_scale_dynamics.research import degree_screen as D
    try:
        found = D.screen(spec)
    except (ArithmeticError, KeyError, TypeError, ValueError):
        found = {}
    degree = found.get("degree")
    lattice = LATTICE_DEGREES.get(start)
    if degree is None:
        where = None
    elif lattice is None:
        where = min(int(degree), 16)
    else:
        where = "below" if degree < lattice else "at" if degree == lattice else "above"
    return found.get("class"), found.get("verdict"), where, bool((spec.get("dynamics") or {}).get("zero_temperature"))


def law_numbers(spec: dict, ops: list[str]) -> list[float]:
    dynamics = spec.get("dynamics") or {}
    mix = dynamics.get("move_mix") or {}
    out = [float(dynamics.get("beta") or 0), float(bool(dynamics.get("zero_temperature"))),
           float(dynamics.get("locality") or 0), float(mix.get("add") or 0), float(mix.get("swap") or 0)]
    couplings: dict[str, float] = collections.defaultdict(float)
    for term in spec.get("terms") or []:
        couplings[term["op"]] += float((term.get("coeff") or {}).get("c0") or 0)
        if (term.get("params") or {}).get("k") is not None:
            couplings[term["op"] + ":k"] = float(term["params"]["k"])
    for op in ops:
        value = couplings.get(op, 0.0)
        out += [float(op in couplings), math.copysign(math.log10(1 + abs(value) * 1000), value) if value else 0.0,
                couplings.get(op + ":k", 0.0)]
    return out


def folds_of(count: int, folds: int = FOLDS, seed: int = 0) -> list:
    import numpy as np
    order = np.arange(count)
    np.random.default_rng(seed).shuffle(order)
    return np.array_split(order, folds)


def nearest(matrix, labels, folds, neighbours: int = NEIGHBOURS) -> list:
    import numpy as np
    scaled = (matrix - matrix.mean(0)) / (matrix.std(0) + 1e-9)
    labels = np.asarray(labels, dtype=object)
    guesses = [None] * len(labels)
    for fold in folds:
        train = np.ones(len(labels), bool)
        train[fold] = False
        seen, known = scaled[train], labels[train]
        for index in fold:
            near = np.argsort(((seen - scaled[index]) ** 2).sum(1), kind="stable")[:neighbours]
            guesses[int(index)] = collections.Counter(known[near]).most_common(1)[0][0]
    return guesses


def nearest_cv(matrix, labels, folds, neighbours: int = NEIGHBOURS) -> float:
    guesses = nearest(matrix, labels, folds, neighbours)
    return sum(1 for guess, label in zip(guesses, labels, strict=True) if guess == label) / len(labels)


def lookup_cv(cells: list, labels: list, folds) -> float:
    right = 0
    for fold in folds:
        held = set(int(i) for i in fold)
        table, overall = collections.defaultdict(collections.Counter), collections.Counter()
        for i, (cell, label) in enumerate(zip(cells, labels, strict=True)):
            if i not in held:
                table[cell][label] += 1
                overall[label] += 1
        for i in held:
            right += (table.get(cells[i]) or overall).most_common(1)[0][0] == labels[i]
    return right / len(labels)


def most_common(labels: list) -> float:
    return collections.Counter(labels).most_common(1)[0][1] / len(labels) if labels else 0.0


def from_the_others(words: dict[tuple, dict], keys: list, name: str, law_guesses: list, folds) -> float:
    from graph_scale_dynamics.observability import conditions as C
    others = [tuple(words[key][start] for start in C.ORDER if start != name) for key in keys]
    labels = [words[key][name] for key in keys]
    right = 0
    for fold in folds:
        held = set(int(i) for i in fold)
        table = collections.defaultdict(collections.Counter)
        for i, (other, label) in enumerate(zip(others, labels, strict=True)):
            if i not in held:
                table[other][label] += 1
        for i in held:
            found = table.get(others[i])
            guess = found.most_common(1)[0][0] if found else law_guesses[i]
            right += guess == labels[i]
    return right / len(labels)


def reading(words: dict[tuple, dict], specs: dict[tuple, dict]) -> dict:
    import numpy as np
    from graph_scale_dynamics.observability import conditions as C
    keys = sorted(words)
    ops = sorted({term["op"] for key in keys for term in specs[key].get("terms") or []})
    paper = np.array([paper_numbers(specs[key]) for key in keys])
    terms = np.array([law_numbers(specs[key], ops) for key in keys])
    both = np.hstack([paper, terms])
    folds = folds_of(len(keys))
    starts = {}
    for name in C.ORDER:
        labels = [words[key][name] for key in keys]
        cells = [paper_cell(specs[key], name) for key in keys]
        guesses = nearest(both, labels, folds)
        right = sum(1 for guess, label in zip(guesses, labels, strict=True) if guess == label) / len(labels)
        starts[name] = {"most_common": round(most_common(labels), 3),
                        "paper_categories": round(lookup_cv(cells, labels, folds), 3),
                        "paper_and_terms": round(right, 3),
                        "the_other_seven_and_the_law": round(from_the_others(words, keys, name, guesses, folds), 3)}
    roles = [C.role({"starts": {name: {"state": words[key][name]} for name in C.ORDER}}) for key in keys]
    vectors = ["|".join(words[key][name] for name in C.ORDER) for key in keys]
    return {"contract": CONTRACT, "laws": len(keys), "n": AT_N, "starts": starts,
            "role": {"most_common": round(most_common(roles), 3),
                     "paper_and_terms": round(nearest_cv(both, roles, folds), 3)},
            "all_eight": {"most_common": round(most_common(vectors), 3),
                          "paper_and_terms": round(nearest_cv(both, vectors, folds), 3),
                          "distinct": len(set(vectors))},
            "roles": dict(collections.Counter(roles).most_common())}
