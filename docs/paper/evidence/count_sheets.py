import collections
import itertools
import math
import sys
from fractions import Fraction


def euclid(a, b):
    x, u, y, v = 1, 0, 0, 1
    while b:
        q, a, b = a // b, b, a % b
        x, u, y, v = u, x - q * u, v, y - q * v
    return x, y


def folded(across, shift, up, glide=None):
    def home(x, y):
        turns, rest = divmod(x, across)
        return rest, (y - turns * shift) % up

    name, count = {}, 0
    for x in range(across):
        for y in range(up):
            if (x, y) in name:
                continue
            name[x, y] = count
            if glide:
                other = home(*glide(x, y))
                if other == (x, y):
                    return None
                name[other] = count
            count += 1
    links = collections.Counter()
    for (x, y), here in name.items():
        for there in (name[home(x + 1, y)], name[home(x, y + 1)]):
            if here == there:
                return None
            links[min(here, there), max(here, there)] += 1
    if any(times != (2 if glide else 1) for times in links.values()):
        return None
    return count, sorted(links)


def squares_of(nodes, links):
    near = [set() for _ in range(nodes)]
    for a, b in links:
        near[a].add(b)
        near[b].add(a)
    found = set()
    for a in range(nodes):
        between = collections.defaultdict(list)
        for b in near[a]:
            for c in near[b]:
                if c > a:
                    between[c].append(b)
        for c, middle in between.items():
            found |= {(a, b, c, d) for b, d in itertools.combinations(sorted(middle), 2) if a < b}
    return near, sorted(found)


def lowest(nodes, links):
    near, squares = squares_of(nodes, links)
    if len(links) != 2 * nodes or len(squares) != nodes or any(len(one) != 4 for one in near):
        return None
    on = collections.Counter()
    for a, b, c, d in squares:
        if c in near[a] or d in near[b]:
            return None
        on.update(frozenset(side) for side in ((a, b), (b, c), (c, d), (d, a)))
    return squares if len(on) == 2 * nodes and set(on.values()) == {2} else None


def folds(nodes):
    for across in range(1, nodes + 1):
        if nodes % across:
            continue
        up = nodes // across
        for shift in range(up):
            yield "torus", (across, shift, up), Fraction(1, 8 * nodes), folded(across, shift, up)
        for offset in ((0, 1) if up % 2 == 0 else (0,)):
            yield ("Klein bottle", ("along the grid", across, up, offset), Fraction(1, 4 * across * (2 - up % 2)),
                   folded(2 * across, 0, up, lambda x, y, a=across, c=offset: (x + a, c - y)))
        step = math.gcd(across, up)
        high, (x, y) = 2 * across * up // step, euclid(across, up)
        yield ("Klein bottle", ("across the grid", across, up), Fraction(1, 4 * across),
               folded(step, (x * across - y * up) % high, high, lambda u, v, m=across: (v + m, u)))


def named(squares):
    flags, by = [], [collections.defaultdict(list) for _ in range(3)]
    for face, ring in enumerate(squares):
        for at in range(4):
            for way in (1, -1):
                side = tuple(sorted((ring[at], ring[(at + way) % 4])))
                for table, key in zip(by, ((side, face), (ring[at], face), (ring[at], side))):
                    table[key].append(len(flags))
                flags.append((ring[at], side, face))
    turns = [[sum(table[key]) - k for table, key in zip(by, ((side, face), (node, face), (node, side)))]
             for k, (node, side, face) in enumerate(flags)]
    best, times = None, 0
    for first in range(len(flags)):
        number, order, code, sign = {first: 0}, [first], [], 0
        for k in order:
            for other in turns[k]:
                if other not in number:
                    number[other] = len(order)
                    order.append(other)
                code.append(number[other])
                if best is not None and sign == 0 and code[-1] != best[len(code) - 1]:
                    sign = -1 if code[-1] < best[len(code) - 1] else 1
            if sign > 0:
                break
        if best is None or sign < 0:
            best, times = code, 1
        elif sign == 0:
            times += 1
    return tuple(best), times


def shapes(nodes):
    found = {}
    for surface, fold, _, graph in folds(nodes):
        squares = lowest(*graph) if graph and graph[0] == nodes else None
        if squares:
            code, symmetries = named(squares)
            found.setdefault(code, (surface, symmetries, fold, graph[1]))
    return sorted(found.values(), key=lambda one: (one[0], one[1]))


def weights(nodes):
    total = collections.Counter()
    for surface, _, weight, graph in folds(nodes):
        if graph and graph[0] == nodes and lowest(*graph):
            total[surface] += weight
    return total["torus"], total["Klein bottle"]


def by_number_of_sheets(nodes):
    one = [0.0] + [float(sum(weights(m))) for m in range(1, nodes + 1)]
    rows, last = [], [1.0] + [0.0] * nodes
    for pieces in range(1, nodes // 9 + 1):
        last = [sum(last[m - j] * one[j] for j in range(1, m + 1)) / pieces for m in range(nodes + 1)]
        rows.append(last[nodes])
    return [row / sum(rows) for row in rows]


def check():
    apart = 0
    for nodes in [*range(5, 41), 64]:
        brute = collections.Counter()
        for surface, symmetries, _, _ in shapes(nodes):
            brute[surface] += Fraction(1, symmetries)
        apart += (brute["torus"], brute["Klein bottle"]) != weights(nodes)
    print("sizes compared: 37, apart:", apart)


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    else:
        nodes = int(sys.argv[1])
        found = shapes(nodes)
        total = sum(Fraction(1, one[1]) for one in found)
        for surface, symmetries, fold, _ in found:
            print(f"{surface:13s} {symmetries:5d} symmetries, share {float(Fraction(1, symmetries) / total):.4f}   {fold}")
        torus, klein = weights(nodes)
        print(f"{len(found)} shapes; Klein bottles' share {float(klein / (torus + klein)):.4f}")
        print("share by the number of sheets:", [round(share, 4) for share in by_number_of_sheets(nodes)])
