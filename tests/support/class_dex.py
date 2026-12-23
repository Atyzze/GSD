from __future__ import annotations

STARTS = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
LINE = dict.fromkeys(STARTS, "dark") | {"empty": "a line", "given": "a line"}
KEPT = dict.fromkeys(STARTS, "dark") | {"square": "kept"}


def law(index: int) -> str:
    return f"{index:064x}"


def _spec(index: int, cold: bool) -> dict:
    terms = [{"op": "degree_square_sum", "coeff": {"c0": 0.5 + index / 100, "scale": "one"}}]
    if index % 2:
        terms.append({"op": "triangle_count", "params": {"scale": 2}, "coeff": {"c0": -1.0, "scale": "one"}})
    return {"terms": terms, "dynamics": {"zero_temperature": cold, "beta": None if cold else 1.0 + index / 10, "locality": 0.25}}


def _rung(index: int, n: int, degree: float) -> dict:
    per_start = {start: {"mean_degree": [degree + (0.01 * index if start == "empty" else 0.0), 0.001],
                         "d_s": [1.0, 0.01]} for start in STARTS}
    return {"law": law(index), "n": n, "seeds": 24, "per_start": per_start}


def dex() -> dict:
    laws, numbers, rungs = [], {}, []
    for index in range(12):
        laws.append({"law": law(index), "score": 30 - index, "codes": [f"S195-C1-{index}"], "spec": _spec(index, cold=index < 4)})
        numbers[law(index)] = 1
        far = 9.0 if index == 11 else 2.0
        rungs += [_rung(index, 1024, 2.0), _rung(index, 4096, far)]
    for index in range(12, 15):
        laws.append({"law": law(index), "score": 5, "codes": [f"S195-C1-{index}"], "spec": _spec(index, cold=False)})
        numbers[law(index)] = 2
        rungs.append(_rung(index, 1024, 4.0))
    for index in range(15, 17):
        laws.append({"law": law(index), "score": 0, "codes": [], "spec": _spec(index, cold=False)})
    table = {"classes": [{"number": 1, "words": LINE}, {"number": 2, "words": KEPT}],
             "waiting": [{"words": LINE | {"tesseract": "refused"}, "members": [law(15)]},
                         {"words": KEPT | {"cubic": "unread", "bcc": "a line"}, "members": [law(16)]}],
             "not_classed": {"laws": 7}}
    return {"made_utc": "2026-12-21T22:00:00Z", "study": "196", "laws": laws, "rungs": rungs,
            "classes": {"table": table, "numbers": numbers}}
