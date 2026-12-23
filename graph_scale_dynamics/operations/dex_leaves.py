from __future__ import annotations

import gc
import json
from contextlib import contextmanager

LAYOUT = "leaves"
MOST_KEYS = 64
MEAN_DEGREE = "mean_degree"
SAME = {("census", "edges"): ("same", ("final_edges",)),
        ("start_counts", "end_edges"): ("same", ("final_edges",)),
        ("largest_piece", "cycle_rank"): ("same", ("census", "largest_component", "cycle_rank")),
        ("final_mean_degree",): (MEAN_DEGREE, ("final_edges",)),
        ("peak_mean_degree",): (MEAN_DEGREE, ("peak_edges",))}
MISSING = object()
EACH = 0


@contextmanager
def _undisturbed():
    was = gc.isenabled()
    gc.disable()
    try:
        yield
    finally:
        if was:
            gc.enable()


def _text(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _ranges(places: list[int]) -> list[list[int]]:
    out: list[list[int]] = []
    for place in places:
        if out and out[-1][0] + out[-1][1] == place:
            out[-1][1] += 1
        else:
            out.append([place, 1])
    return out


def _places(ranges, count: int) -> set[int]:
    if not isinstance(ranges, list):
        raise ValueError("invalid dex absent places")
    out: set[int] = set()
    for pair in ranges:
        if not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in pair) or sum(pair) > count:
            raise ValueError("invalid dex absent places")
        out.update(range(pair[0], pair[0] + pair[1]))
    return out


def _at(row: dict, path) -> object:
    for key in path:
        if not isinstance(row, dict) or key not in row:
            return MISSING
        row = row[key]
    return row


def _made(how: str, row: dict, source) -> object:
    value = _at(row, source)
    if value is MISSING or value is None:
        return MISSING
    if how == "same":
        return value
    n = row.get("n")
    return round(2 * value / n, 4) if isinstance(n, int) and n > 0 and isinstance(value, (int, float)) else MISSING


def _alike(one, two) -> bool:
    if type(one) is not type(two):
        return False
    return _text(one) == _text(two) if isinstance(one, (dict, list)) else one == two


def _values(line: dict, values: list) -> dict:
    runs: list[list] = []
    for value in values:
        if runs and _alike(runs[-1][1], value):
            runs[-1][0] += 1
        else:
            runs.append([1, value])
            if len(runs) * 3 > len(values) + 3:
                return {**line, "values": values}
    return {**line, "runs": runs}


def _lines(path: tuple, held: list[tuple[dict, dict]], out: list[dict]) -> None:
    key = path[-1]
    absent = [place for place, (_row, parent) in enumerate(held) if key not in parent]
    line = {"at": list(path), "absent": _ranges(absent)}
    present = [(row, parent[key]) for row, parent in held if key in parent]
    rule = SAME.get(path)
    if rule is not None:
        how, source = rule
        but = [[place, value] for place, (row, value) in enumerate(present) if not _alike(_made(how, row, source), value)]
        if len(but) * 4 <= len(present):
            out.append({**line, "how": how, "of": list(source), "but": but})
            return
    folds = [(row, value) for row, value in present if isinstance(value, dict)]
    keys = sorted({name for _row, value in folds for name in value})
    if folds and len(keys) <= MOST_KEYS and all(value is None or isinstance(value, dict) for _row, value in present):
        out.append({**line, "keys": len(keys), "none": _ranges([place for place, (_row, value) in enumerate(present) if value is None])})
        for name in keys:
            _lines((*path, name), folds, out)
        return
    listed = [(row, value) for row, value in present if isinstance(value, list)]
    items = [(row, item) for row, value in listed for item in value]
    if items and all(isinstance(item, dict) for _row, item in items) and all(value is None or isinstance(value, list) for _row, value in present):
        keys = sorted({name for _row, item in items for name in item})
        if len(keys) <= MOST_KEYS:
            out.append({**line, "keys": len(keys), "none": _ranges([place for place, (_row, value) in enumerate(present) if value is None]),
                        "many": [len(value) for _row, value in listed]})
            for name in keys:
                _lines((*path, EACH, name), items, out)
            return
    out.append(_values(line, [value for _row, value in present]))


def encoded(rows: list[dict]) -> tuple[bytes, list[str]]:
    with _undisturbed():
        columns = sorted({key for row in rows for key in row})
        held = [(row, row) for row in rows]
        out: list[dict] = []
        for column in columns:
            _lines((column,), held, out)
        return b"".join(_text(line).encode("utf-8") + b"\n" for line in out), columns


def _whole(value) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("invalid dex row count or index")
    return value


def _listed(line: dict, count: int) -> list:
    if "values" in line:
        values = line["values"]
    else:
        runs = line.get("runs")
        if not isinstance(runs, list) or any(not isinstance(run, list) or len(run) != 2 or not isinstance(run[0], int) or run[0] < 1 for run in runs):
            raise ValueError("invalid dex column record")
        if sum(run[0] for run in runs) != count:
            raise ValueError("dex column count differs from the manifest")
        return [json.loads(_text(value)) if isinstance(value, (dict, list)) else value for many, value in runs for _ in range(many)]
    if not isinstance(values, list) or len(values) != count:
        raise ValueError("dex column count differs from the manifest")
    return values


def decoded(raw: bytes, *, rows: int, columns: list[str]) -> list[dict]:
    with _undisturbed():
        return _decoded(raw, rows, columns)


def _decoded(raw: bytes, rows: int, columns: list[str]) -> list[dict]:
    lines = [json.loads(text) for text in raw.decode("utf-8").splitlines() if text.strip()]
    if any(not isinstance(line, dict) or not isinstance(line.get("at"), list) or not line["at"] for line in lines):
        raise ValueError("invalid dex table record")
    if sorted({line["at"][0] for line in lines}) != columns or (rows and not columns):
        raise ValueError("dex columns differ from the manifest")
    out: list[dict] = [{} for _ in range(rows)]
    held: dict[tuple, list[dict]] = {(): out}
    later = []
    for line in lines:
        path = tuple(line["at"])
        parents = held.get(path[:-1])
        if parents is None:
            raise ValueError("a dex column stands outside its table")
        absent = _places(line.get("absent"), len(parents))
        here = [parent for place, parent in enumerate(parents) if place not in absent]
        if "how" in line:
            later.append((path, line, here))
            for parent in here:
                parent[path[-1]] = None
        elif "keys" in line:
            none = _places(line.get("none"), len(here))
            many = iter(line["many"]) if isinstance(line.get("many"), list) else None
            made = held[path if many is None else (*path, EACH)] = []
            for place, parent in enumerate(here):
                if place in none:
                    parent[path[-1]] = None
                elif many is None:
                    made.append(parent.setdefault(path[-1], {}))
                else:
                    parent[path[-1]] = [{} for _ in range(_whole(next(many, None)))]
                    made.extend(parent[path[-1]])
            if many is not None and next(many, None) is not None:
                raise ValueError("dex column count differs from the manifest")
        else:
            for parent, value in zip(here, _listed(line, len(here)), strict=True):
                parent[path[-1]] = value
    if later:
        _remade(out, later)
    return out


def _remade(out: list[dict], later: list[tuple]) -> None:
    for path, line, here in sorted(later, key=lambda one: len(one[0])):
        rule = (line["how"], tuple(line.get("of") or ()))
        if SAME.get(path) != rule:
            raise ValueError("a dex column is made in a way this build does not know")
        but = {int(place): value for place, value in line.get("but") or []}
        rows = [row for row in out if _at(row, path) is not MISSING]
        if len(rows) != len(here):
            raise ValueError("dex column count differs from the manifest")
        for place, (row, parent) in enumerate(zip(rows, here, strict=True)):
            value = but[place] if place in but else _made(rule[0], row, rule[1])
            if value is MISSING:
                raise ValueError("a dex column cannot be made from what it names")
            parent[path[-1]] = value


__all__ = ["LAYOUT", "MOST_KEYS", "SAME", "decoded", "encoded"]
