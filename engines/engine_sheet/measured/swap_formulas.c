#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MOST 16
#define FORMULAS 5

typedef struct { int n; uint32_t row[MOST]; } Small;
typedef struct { int64_t value[FORMULAS]; } Counts;

static int has(const Small *g, int a, int b) { return g->row[a] >> b & 1; }
static int cn(const Small *g, int a, int b) { return __builtin_popcount(g->row[a] & g->row[b]); }
static int tri(const Small *g, int a, int b, int c) { return __builtin_popcount(g->row[a] & g->row[b] & g->row[c]); }
static int64_t two(int64_t x) { return x * (x - 1) / 2; }
static void flip(Small *g, int a, int b) { g->row[a] ^= 1u << b; g->row[b] ^= 1u << a; }

#define EACH(v, mask) for (uint32_t v##_left = (mask), v; v##_left && (v = (uint32_t)__builtin_ctz(v##_left), 1); v##_left &= v##_left - 1)

static int64_t steps(const Small *g, int x, int y) {
    int64_t found = 0;
    EACH(u, g->row[x] & ~(1u << y)) found += __builtin_popcount(g->row[u] & g->row[y] & ~(1u << x));
    return found;
}

static int64_t k4(const Small *g, int x, int y) {
    int64_t found = 0;
    uint32_t both = g->row[x] & g->row[y];
    EACH(u, both) found += __builtin_popcount(g->row[u] & both);
    return found / 2;
}

static Counts counted(const Small *g) {
    Counts c = {{0}};
    for (int a = 0; a < g->n; a++) for (int b = a + 1; b < g->n; b++) {
        c.value[1] += two(cn(g, a, b));
        if (!has(g, a, b)) continue;
        c.value[0] += cn(g, a, b);
        c.value[2] += k4(g, a, b);
        c.value[3] += two(cn(g, a, b));
        c.value[4] += two(steps(g, a, b));
    }
    c.value[0] /= 3;
    c.value[1] /= 2;
    c.value[2] /= 6;
    return c;
}

static int64_t Vt(const Small *g, int x, int y) { int64_t f = 0; EACH(z, g->row[x] & g->row[y]) f += cn(g, x, z) + cn(g, z, y); return f; }
static int64_t Vs(const Small *g, int x, int y) { int64_t f = 0; EACH(z, g->row[x] & g->row[y]) f += steps(g, x, z) + steps(g, z, y); return f; }
static int64_t W(const Small *g, int x, int y) { int64_t f = 0; EACH(u, g->row[x]) f += steps(g, x, u) * cn(g, u, y) + Vs(g, u, y); return f; }
static int64_t D(const Small *g, int x, int y) { int64_t f = 0; EACH(u, g->row[x]) f += (int64_t)cn(g, u, y) * cn(g, u, y); return f; }
static int64_t L(const Small *g, int p, int q, int r) { int64_t f = 0; EACH(x, g->row[p] & g->row[q]) f += cn(g, x, r); return f; }

static int64_t G(const Small *g, int x, int y) {
    int64_t p = steps(g, x, y);
    return W(g, x, y) + (D(g, x, y) + D(g, y, x)) / 2 - p + k4(g, x, y) + two(p);
}

static int64_t K(const Small *g, int a, int b, int c, int d) {
    if ((a == c && b == d) || (a == d && b == c)) return 0;
    if (a == c) return cn(g, b, d) - 1;
    if (a == d) return cn(g, b, c) - 1;
    if (b == c) return cn(g, a, d) - 1;
    if (b == d) return cn(g, a, c) - 1;
    return has(g, a, c) * has(g, b, d) + has(g, a, d) * has(g, b, c);
}

static int64_t loss(const Small *g, int a, int b) {
    int64_t w = 0, squared = 0, s = steps(g, a, b);
    for (int x = 0; x < g->n; x++) for (int y = x + 1; y < g->n; y++) if (has(g, x, y)) {
        int64_t on = K(g, a, b, x, y);
        w += on * steps(g, x, y);
        squared += on * on;
    }
    return w - (squared + 3 * s) / 2 + two(s);
}

static int64_t M(const Small *g, int a, int b, int c, int d) {
    int64_t f = 0;
    for (int x = 0; x < g->n; x++) for (int y = x + 1; y < g->n; y++) if (has(g, x, y)) f += K(g, a, b, x, y) * K(g, x, y, c, d);
    return f;
}

static int64_t Z(const Small *g, int p, int q, int r) {
    int64_t f = 0;
    EACH(y, g->row[q] & g->row[r]) f += cn(g, p, y);
    EACH(u, g->row[p] & ~(1u << q)) EACH(v, g->row[u] & g->row[q] & ~(1u << p)) {
        f -= cn(g, u, r) + 2 * has(g, v, r) + has(g, p, v) * (has(g, u, r) + has(g, q, r));
        if ((int)v == r) f -= cn(g, p, u) + cn(g, p, q);
    }
    return f;
}

static int64_t H(const Small *g, int a, int b, int c, int d) {
    int64_t f = 0;
    EACH(u, g->row[a] & ~(1u << b)) EACH(v, g->row[u] & g->row[b] & ~(1u << a)) f += has(g, u, d) * has(g, v, c);
    return f;
}

static int64_t E(const Small *g, int a, int b, int c, int d) {
    int64_t f = 0;
    EACH(x, g->row[a] & g->row[b]) f += __builtin_popcount(g->row[x] & g->row[c] & g->row[d]);
    return f;
}

static Counts by_formula(const Small *g, int a, int b, int c, int d) {
    int bc = has(g, b, c), ad = has(g, a, d), h = bc + ad, r = bc * ad;
    int64_t k = cn(g, b, c) + cn(g, a, d), tab = cn(g, a, b), tcd = cn(g, c, d), sab = steps(g, a, b), scd = steps(g, c, d), nac = cn(g, a, c), nbd = cn(g, b, d), pac = steps(g, a, c), pbd = steps(g, b, d);
    Counts f;
    f.value[0] = nac + nbd - tab - tcd - 2 * h;
    f.value[1] = pac + pbd - sab - scd - 2 * k + 2 * r;
    f.value[2] = k4(g, a, c) + k4(g, b, d) - k4(g, a, b) - k4(g, c, d) - bc * (tri(g, a, b, c) + tri(g, b, c, d)) - ad * (tri(g, a, b, d) + tri(g, a, c, d));
    f.value[3] = two(nac) + Vt(g, a, c) + two(nbd) + Vt(g, b, d) - (two(tab) + Vt(g, a, b) - 2 * tab) - (two(tcd) + Vt(g, c, d) - 2 * tcd) - h * (nac + nbd) + h * (h + 1)
        - tri(g, a, b, c) - tri(g, a, b, d) - tri(g, a, c, d) - tri(g, b, c, d) - bc * (tab + 2 * cn(g, b, c) + tcd) - ad * (tab + 2 * cn(g, a, d) + tcd);
    f.value[4] = G(g, a, c) + G(g, b, d) - loss(g, a, b) - loss(g, c, d) - 2 * Vs(g, b, c) - 2 * Vs(g, a, d) - (k - r) * (sab + scd + pac + pbd) + 2 * r * (steps(g, b, c) + steps(g, a, d))
        + 4 * r * (tab + tcd - nac - nbd + 2) + 2 * (int64_t)cn(g, b, c) * cn(g, a, d) + Z(g, a, b, c) + Z(g, b, a, d) + Z(g, c, d, a) + Z(g, d, c, b) + H(g, a, b, c, d) + E(g, a, b, c, d) + M(g, a, b, c, d)
        + (ad + bc) * tab * tcd + ad * (L(g, a, b, c) + L(g, c, d, b)) + bc * (L(g, c, d, a) + L(g, a, b, d));
    return f;
}

int main(int argc, char **argv) {
    int graphs = argc > 1 ? atoi(argv[1]) : 2000;
    uint64_t state = argc > 2 ? strtoull(argv[2], 0, 10) : 1;
    long tried = 0, wrong[FORMULAS] = {0};
    int64_t largest[FORMULAS] = {0};
    for (int trial = 0; trial < graphs; trial++) {
        Small g = {.n = 8 + trial % 7};
        double share = (double[]){0.12, 0.2, 0.3, 0.45, 0.6, 0.8}[trial / 7 % 6];
        for (int a = 0; a < g.n; a++) for (int b = a + 1; b < g.n; b++) {
            state = state * 6364136223846793005ull + 1442695040888963407ull;
            if ((double)(state >> 11) * 0x1p-53 < share) flip(&g, a, b);
        }
        Counts before = counted(&g);
        for (int a = 0; a < g.n; a++) for (int b = 0; b < g.n; b++) if (a != b && has(&g, a, b)) for (int c = 0; c < g.n; c++) for (int d = c + 1; d < g.n; d++) {
            if (!has(&g, c, d) || a == c || a == d || b == c || b == d || has(&g, a, c) || has(&g, b, d)) continue;
            Counts told = by_formula(&g, a, b, c, d);
            Small then = g;
            flip(&then, a, b); flip(&then, c, d); flip(&then, a, c); flip(&then, b, d);
            Counts after = counted(&then);
            tried++;
            for (int f = 0; f < FORMULAS; f++) {
                int64_t change = after.value[f] - before.value[f];
                wrong[f] += change != told.value[f];
                if (llabs(change) > largest[f]) largest[f] = llabs(change);
            }
        }
    }
    static const char *name[FORMULAS] = {"triangles", "squares", "K4", "triangle overlap", "square overlap"};
    printf("%d graphs, %ld swaps\n", graphs, tried);
    int failed = 0;
    for (int f = 0; f < FORMULAS; f++) {
        printf("%-17s wrong %ld largest change %ld\n", name[f], wrong[f], (long)largest[f]);
        failed |= wrong[f] != 0;
    }
    return failed;
}
