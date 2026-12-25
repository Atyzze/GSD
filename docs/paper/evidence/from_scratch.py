import itertools, json, os, subprocess, sys, tempfile

ENGINE = r"""
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef uint64_t word;
#define BIT(i) (1ull << (i))
#define LINKED(a, b) (near[a] >> (b) & 1)
static word rng[4], near[64];
static int n, links, end_a[2100], end_b[2100], place[64][64], squares_on[64][64];
static double w_degree, w_square, w_overlap, beta;

static word turn(word x, int k) { return (x << k) | (x >> (64 - k)); }
static word draw(void) {
    word out = turn(rng[1] * 5, 7) * 9, t = rng[1] << 17;
    rng[2] ^= rng[0]; rng[3] ^= rng[1]; rng[1] ^= rng[2]; rng[0] ^= rng[3]; rng[2] ^= t; rng[3] = turn(rng[3], 45);
    return out;
}
static double chance(void) { return (draw() >> 11) * 0x1.0p-53; }
static int below(int k) { return (int)(((draw() >> 32) * (word)k) >> 32); }
static int degree(int a) { return __builtin_popcountll(near[a]); }
static double off_four(int d) { return (double)(d - 4) * (d - 4); }
static void count(int a, int b, int by) { squares_on[a][b] += by; squares_on[b][a] += by; }

static double squares_through(int a, int b, int by, int *found) {
    int made = 0, open = 0, spoiled = 0;
    long overlap = 0;
    for (word m = near[b]; m; m &= m - 1) {
        int c = __builtin_ctzll(m);
        for (word far = near[a] & near[c] & ~BIT(b); far; far &= far - 1) {
            int d = __builtin_ctzll(far);
            made++;
            if (by > 0) {
                overlap += squares_on[b][c]; count(b, c, 1);
                overlap += squares_on[c][d]; count(c, d, 1);
                overlap += squares_on[d][a]; count(d, a, 1);
            } else {
                count(b, c, -1); overlap += squares_on[b][c];
                count(c, d, -1); overlap += squares_on[c][d];
                count(d, a, -1); overlap += squares_on[d][a];
            }
            if (!LINKED(a, c) && !LINKED(b, d)) open++;
        }
    }
    word shared = near[a] & near[b];
    for (word m = shared; m; m &= m - 1) {
        int x = __builtin_ctzll(m);
        spoiled += __builtin_popcountll(shared & ~near[x] & ~BIT(x));
    }
    *found = made;
    return w_square * (open - spoiled / 2) + w_overlap * (overlap + (double)made * (made - 1) / 2);
}
static void join(int a, int b, int squares) {
    near[a] |= BIT(b); near[b] |= BIT(a);
    squares_on[a][b] = squares_on[b][a] = squares;
    place[a][b] = place[b][a] = links; end_a[links] = a; end_b[links] = b; links++;
}
static double cost_to_join(int a, int b, int *squares) {
    int x = degree(a), y = degree(b);
    return w_degree * (off_four(x + 1) - off_four(x) + off_four(y + 1) - off_four(y)) + squares_through(a, b, 1, squares);
}
static double cut(int a, int b) {
    int ignored, at = place[a][b];
    near[a] &= ~BIT(b); near[b] &= ~BIT(a);
    squares_on[a][b] = squares_on[b][a] = 0;
    links--; end_a[at] = end_a[links]; end_b[at] = end_b[links];
    place[end_a[at]][end_b[at]] = place[end_b[at]][end_a[at]] = at;
    int x = degree(a), y = degree(b);
    return w_degree * (off_four(x) - off_four(x + 1) + off_four(y) - off_four(y + 1)) - squares_through(a, b, -1, &ignored);
}
static void put_back(int a, int b, int squares) { int ignored; squares_through(a, b, 1, &ignored); join(a, b, squares); }

int main(int argc, char **argv) {
    n = atoi(argv[1]);
    word seed = strtoull(argv[2], 0, 10);
    double limit = atof(argv[3]);
    w_degree = atof(argv[4]); w_square = atof(argv[5]); w_overlap = atof(argv[6]); beta = atof(argv[7]);
    for (int i = 0; i < 4; i++) {
        seed += 0x9e3779b97f4a7c15ull;
        word z = seed;
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
        rng[i] = z ^ (z >> 31);
    }
    double energy = w_degree * 16 * n, lowest = -4.0 * n, pairs = n * (n - 1) / 2.0, next = 1;
    word last = (word)(limit * n), t;
    int there = 0, ignored;
    printf("{\"links_at_start\": %d, \"course\": [[0, %.1f, 0]", links, energy);
    for (t = 1; t <= last; t++) {
        double kind = chance();
        if (kind < 0.425) {
            int a = below(n), b = below(n - 1), squares;
            if (b >= a) b++;
            if (!LINKED(a, b)) {
                double change = cost_to_join(a, b, &squares);
                if (chance() < exp(-beta * change) * pairs / (links + 1)) { join(a, b, squares); energy += change; }
                else squares_through(a, b, -1, &ignored);
            }
        } else if (kind < 0.85) {
            if (links) {
                int at = below(links), a = end_a[at], b = end_b[at], squares = squares_on[a][b], before = links;
                double change = cut(a, b);
                if (chance() < exp(-beta * change) * before / pairs) energy += change;
                else put_back(a, b, squares);
            }
        } else if (links > 1) {
            int one = below(links), two = below(links - 1);
            if (two >= one) two++;
            int a = end_a[one], b = end_b[one], c = end_a[two], d = end_b[two];
            if (a != c && a != d && b != c && b != d) {
                if (chance() < 0.5) { int z = c; c = d; d = z; }
                if (!LINKED(a, c) && !LINKED(b, d)) {
                    int on_ab = squares_on[a][b], on_ac, on_bd;
                    double change = cut(a, b);
                    int on_cd = squares_on[c][d];
                    change += cut(c, d);
                    change += cost_to_join(a, c, &on_ac);
                    join(a, c, on_ac);
                    change += cost_to_join(b, d, &on_bd);
                    if (chance() < exp(-beta * change)) { join(b, d, on_bd); energy += change; }
                    else {
                        squares_through(b, d, -1, &ignored);
                        cut(a, c);
                        put_back(c, d, on_cd);
                        put_back(a, b, on_ab);
                    }
                }
            }
        }
        if ((double)t >= next * n) { printf(", [%.0f, %.1f, %d]", (double)t / n, energy, links); next *= 1.25; }
        if (energy < lowest + 1e-6) { there = 1; break; }
    }
    printf("], \"there\": %d, \"sweeps\": %.1f, \"energy\": %.6f, \"links\": [", there, (double)(t > last ? last : t) / n, energy);
    for (int i = 0; i < links; i++) printf("%s[%d, %d]", i ? ", " : "", end_a[i], end_b[i]);
    printf("]}\n");
}
"""


def built(folder):
    source, program = os.path.join(folder, "engine.c"), os.path.join(folder, "engine")
    with open(source, "w") as out:
        out.write(ENGINE)
    subprocess.run(["gcc", "-O3", "-march=native", "-o", program, source, "-lm"], check=True)
    return program


def run(program, seed, nodes=64, max_sweeps=40_000_000, weights=(5, -6, 1), beta=4):
    asked = [program, nodes, seed, max_sweeps, *weights, beta]
    return dict(json.loads(subprocess.run([str(x) for x in asked], capture_output=True, text=True, check=True).stdout), seed=seed)


def judge(nodes, links):
    near = [set() for _ in range(nodes)]
    for a, b in links:
        near[a].add(b)
        near[b].add(a)
    rings = {}
    for a, c in itertools.combinations(range(nodes), 2):
        for b, d in itertools.combinations(sorted(near[a] & near[c]), 2):
            rings[frozenset(frozenset(side) for side in ((a, b), (b, c), (c, d), (d, a)))] = (a, b, c, d)
    rings = list(rings.values())
    open_rings = sum(c not in near[a] and d not in near[b] for a, b, c, d in rings)
    sides = {}
    for i, ring in enumerate(rings):
        for a, b in zip(ring, ring[1:] + ring[:1]):
            sides.setdefault(frozenset((a, b)), []).append((i, a < b))
    energy = 5 * sum((len(x) - 4) ** 2 for x in near) - 6 * open_rings + sum(len(s) * (len(s) - 1) // 2 for s in sides.values())
    seen, todo = {0}, [0]
    while todo:
        fresh = near[todo.pop()] - seen
        seen |= fresh
        todo += fresh
    four_each = all(len(x) == 4 for x in near)
    closed = four_each and len(sides) == len(links) and all(len(s) == 2 for s in sides.values())
    euler = nodes - len(links) + len(rings)
    shape = "no closed sheet"
    if closed and len(seen) == nodes and euler == 0:
        side_of, todo, two_sided = {0: 1}, [0], True
        while todo:
            i = todo.pop()
            for a, b in zip(rings[i], rings[i][1:] + rings[i][:1]):
                for j, way in sides[frozenset((a, b))]:
                    if j != i:
                        fits = side_of[i] if way != (a < b) else -side_of[i]
                        if j not in side_of:
                            side_of[j] = fits
                            todo.append(j)
                        two_sided &= side_of[j] == fits
        shape = "torus" if two_sided else "Klein bottle"
    return {"energy": energy, "squares": len(rings), "four links at every node": four_each,
            "every link in exactly two squares": closed, "one piece": len(seen) == nodes, "euler number": euler, "shape": shape}


if __name__ == "__main__":
    runs, nodes, most = (int(x) for x in (sys.argv[1:] + ["12", "64", "40000000"][len(sys.argv) - 1:]))
    with tempfile.TemporaryDirectory() as folder:
        program = built(folder)
        for seed in range(101, 101 + runs):
            made = run(program, seed, nodes, most)
            found = judge(nodes, made["links"])
            print(f"run {seed}: {made['links_at_start']} links at the start, {len(made['links'])} at the end, "
                  f"energy {found['energy']} (lowest possible {-4 * nodes}), {found['shape']}, after {made['sweeps']:,.0f} sweeps", flush=True)
