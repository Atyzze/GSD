import collections
import itertools

import count_sheets


def energy(near):
    on, squares = collections.Counter(), 0
    for a, here in enumerate(near):
        between = collections.defaultdict(list)
        for b in here:
            for c in near[b]:
                if c > a:
                    between[c].append(b)
        for c, middle in between.items():
            for b, d in itertools.combinations(middle, 2):
                if a < b and a < d:
                    squares += c not in here and d not in near[b]
                    for x, y in ((a, b), (b, c), (c, d), (d, a)):
                        on[min(x, y), max(x, y)] += 1
    return 5 * sum((len(one) - 4) ** 2 for one in near) - 6 * squares + sum(times * (times - 1) // 2 for times in on.values())


def cost(near, out, into):
    for (a, b) in out:
        near[a].discard(b)
        near[b].discard(a)
    for (a, b) in into:
        near[a].add(b)
        near[b].add(a)
    found = energy(near)
    for (a, b) in into:
        near[a].discard(b)
        near[b].discard(a)
    for (a, b) in out:
        near[a].add(b)
        near[b].add(a)
    return found


def least(nodes, links, alike):
    near, _ = count_sheets.squares_of(nodes, links)
    lowest, first = energy(near), [link for link in links if 0 in link] if alike else links
    added = min(cost(near, (), ((a, b),)) for a in ([0] if alike else range(nodes)) for b in range(nodes) if b != a and b not in near[a])
    removed = min(cost(near, (link,), ()) for link in first)
    crossed = min(cost(near, ((a, b), (c, d)), (one, two)) for a, b in first for c, d in links if len({a, b, c, d}) == 4
                  for one, two in (((a, c), (b, d)), ((a, d), (b, c))) if one[1] not in near[one[0]] and two[1] not in near[two[0]])
    return lowest, added - lowest, removed - lowest, crossed - lowest


if __name__ == "__main__":
    print("surface, fold: lowest energy, least cost of an added link, of a removed link, of a crossing")
    for surface, _, fold, links in count_sheets.shapes(64):
        print(f"{surface}, {fold}:", *least(64, links, surface == "torus"), flush=True)
    print("torus, 16 by 16:", *least(256, count_sheets.folded(16, 0, 16)[1], True))
