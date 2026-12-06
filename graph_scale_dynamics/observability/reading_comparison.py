from __future__ import annotations

from dataclasses import dataclass

from graph_scale_dynamics.domain.numeric import finite_number


def sides_of(rung: dict | None) -> dict[str, dict]:
    rung = rung or {}
    out = {key: value for key, value in rung.items() if isinstance(value, dict) and key in ("empty", "given")}
    out.update({str(name): value for name, value in (rung.get("more_given") or {}).items() if isinstance(value, dict)})
    return out


@dataclass(frozen=True)
class ReadingComparison:
    names: tuple[str, ...]
    missing_left: tuple[str, ...]
    missing_right: tuple[str, ...]
    same_size: bool
    compared_probes: int
    missing: tuple[dict, ...]
    differences: tuple[dict, ...]
    in_order: tuple[dict, ...] = ()

    @property
    def comparable(self) -> bool:
        return bool(self.names) and self.same_size

    @property
    def complete(self) -> bool:
        return self.comparable and not (self.missing_left or self.missing_right or self.missing)


def shared_starts(left, right):
    return tuple(sorted(set((left or {}).get("starts") or {}) & set((right or {}).get("starts") or {})))


def _level(value):
    return value.get("at") if isinstance(value, dict) else value


def apart(found: ReadingComparison) -> list[dict]:
    return [dict(row, recorded=_level(row["recorded"]), read=_level(row["read"])) for row in found.in_order]


def compare(left, right, probes, tolerance, *, trends=False, scale_floor=0.0, any_size=False):
    theirs, mine = (left or {}).get("starts") or {}, (right or {}).get("starts") or {}
    names = shared_starts(left, right)
    same_size = (left or {}).get("n") == (right or {}).get("n") and (left or {}).get("n") is not None
    missing, differences, in_order, compared = [], [], [], 0
    for name in names if same_size or any_size else ():
        x, y = theirs[name], mine[name]

        def found(what, a, b, *, lacks=False, differs=False, **extra):
            row = dict(start=name, what=what, recorded=a, read=b, **extra)
            if lacks:
                missing.append(row)
            if differs:
                differences.append(row)
            in_order.append(row)

        a, b = x.get("state"), y.get("state")
        if a is None or b is None or a != b:
            found("state", a, b, lacks=a is None or b is None, differs=a != b)
        for probe in probes:
            p, q = (x.get("probes") or {}).get(probe), (y.get("probes") or {}).get(probe)
            if not isinstance(p, dict) or not isinstance(q, dict) or "at" not in p or "at" not in q:
                found(probe, p, q, lacks=True)
                continue
            if trends and p.get("trend") != q.get("trend"):
                found(f"{probe} trend", p.get("trend"), q.get("trend"), differs=True)
            a, b = p["at"], q["at"]
            if (a is None) != (b is None):
                found(probe, a, b, differs=True)
            elif a is not None:
                u, v = finite_number(a), finite_number(b)
                if u is None or v is None:
                    found(probe, a, b, lacks=True)
                    continue
                compared += 1
                allowed = tolerance(probe)
                if abs(u - v) > allowed * max(scale_floor, abs(u), abs(v)):
                    found(probe, a, b, differs=True, tolerance=allowed)
    return ReadingComparison(names, tuple(sorted(set(mine) - set(theirs))), tuple(sorted(set(theirs) - set(mine))),
                             same_size, compared, tuple(missing), tuple(differences), tuple(in_order))
