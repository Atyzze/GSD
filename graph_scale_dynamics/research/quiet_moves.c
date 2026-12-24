#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

enum { EDGES, TRIANGLES, TRIANGLE_OVERLAP, SQUARES, SQUARE_OVERLAP, INDUCED_SQUARES, NEIGHBOUR_GRADIENT, TERMS };
enum { TOGGLE, SWAP };
enum { ENDED_AT_TARGET, ENDED_BY_EVENTS, ENDED_BY_CAP, ENDED_BY_SECONDS, ENDED_AT_REST };
enum { ADDED, DELETED, SWAPPED, ADDED_NEAR, DELETED_NEAR, KINDS };

#define ROUNDING 1e-12
#define FAR 3
#define LEAST 1e-13

typedef uint16_t node;
typedef struct { int a, b, c, d; double change, near; int kind; } Move;

typedef struct {
    int n, m, words, reach, cold, uses_squares, uses_triangles;
    double coupling[TERMS], beta, locality, add, del, swap, *degree_change, *degree_size;
    uint64_t *row, key;
    node *list;
    int *degree, (*edge)[2], *slot, *mark, stamp, *queue;
    double (*loss)[TERMS];
    uint8_t *close;
    double *drop;
    int32_t *paths;
    Move *moves;
    long count, room;
    uint8_t *hit;
    int bounded;
} Graph;


static int has(const Graph *g, int a, int b) { return (int)(g->row[(size_t)a * g->words + (b >> 6)] >> (b & 63) & 1); }
static node *near_of(const Graph *g, int a) { return g->list + (size_t)a * g->n; }
static double pairs(double x) { return x * (x - 1) / 2; }

static void leave(Graph *g, int a, int b) {
    node *l = near_of(g, a);
    int i = 0;
    while (l[i] != b) i++;
    l[i] = l[--g->degree[a]];
}

static void flip(Graph *g, int a, int b) {
    if (has(g, a, b)) {
        leave(g, a, b);
        leave(g, b, a);
    } else {
        near_of(g, a)[g->degree[a]++] = (node)b;
        near_of(g, b)[g->degree[b]++] = (node)a;
    }
    g->row[(size_t)a * g->words + (b >> 6)] ^= 1ull << (b & 63);
    g->row[(size_t)b * g->words + (a >> 6)] ^= 1ull << (a & 63);
}

static int common(const Graph *g, int a, int b) {
    if (g->degree[a] > g->degree[b]) { int t = a; a = b; b = t; }
    const node *l = near_of(g, a);
    const uint64_t *r = g->row + (size_t)b * g->words;
    int found = 0;
    for (int i = 0; i < g->degree[a]; i++) found += (int)(r[l[i] >> 6] >> (l[i] & 63) & 1);
    return found;
}

static int squares_on(const Graph *g, int a, int b) {
    const node *l = near_of(g, a);
    int found = 0, linked = has(g, a, b);
    for (int i = 0; i < g->degree[a]; i++) if (l[i] != b) found += common(g, l[i], b) - linked;
    return found;
}

static double triangle_overlap(const Graph *g, int a, int b, int triangles) {
    double change = pairs(triangles);
    const node *l = near_of(g, a);
    for (int i = 0; i < g->degree[a]; i++) if (has(g, l[i], b)) change += common(g, a, l[i]) + common(g, b, l[i]);
    return change;
}

static double square_overlap(const Graph *g, int a, int b, int squares) {
    double change = pairs(squares);
    for (int side = 0; side < 2; side++) {
        int close = side ? b : a, far = side ? a : b;
        const node *l = near_of(g, close);
        for (int i = 0; i < g->degree[close]; i++) {
            int gained = common(g, l[i], far);
            if (gained) {
                int before = squares_on(g, close, l[i]);
                change += pairs(before + gained) - pairs(before);
            }
        }
    }
    const node *l = near_of(g, a);
    for (int i = 0; i < g->degree[a]; i++) {
        int x = l[i];
        const node *k = near_of(g, x);
        for (int j = 0; j < g->degree[x]; j++) {
            int y = k[j];
            if (!has(g, y, b)) continue;
            int gained = 1 + (has(g, a, y) && has(g, b, x));
            if (gained == 1 || x < y) {
                int before = squares_on(g, x, y);
                change += pairs(before + gained) - pairs(before);
            }
        }
    }
    return change;
}

static double induced_squares(const Graph *g, int a, int b, int triangles) {
    double made = 0, broken = 0;
    const node *l = near_of(g, a);
    for (int i = 0; i < g->degree[a]; i++) {
        int x = l[i];
        const node *k = near_of(g, x);
        if (!has(g, b, x)) {
            for (int j = 0; j < g->degree[x]; j++) made += has(g, k[j], b) && !has(g, k[j], a);
        } else {
            int joined = 0;
            for (int j = 0; j < g->degree[x]; j++) joined += has(g, k[j], a) && has(g, k[j], b);
            broken += triangles - 1 - joined;
        }
    }
    return made - broken / 2;
}

static double leaning(const Graph *g, int a) {
    const node *l = near_of(g, a);
    double found = 0;
    for (int i = 0; i < g->degree[a]; i++) found += 2 * (g->degree[a] - g->degree[l[i]]) + 1;
    return found;
}

static double gap(double a, double b) { return (a - b) * (a - b); }

static void gained(const Graph *g, int a, int b, double sign, double *part) {
    const double *c = g->coupling;
    int t = g->uses_triangles || g->uses_squares ? common(g, a, b) : 0, s = g->uses_squares ? squares_on(g, a, b) : 0;
    part[EDGES] += sign;
    part[TRIANGLES] += sign * t;
    part[SQUARES] += sign * s;
    if (c[TRIANGLE_OVERLAP] && t) part[TRIANGLE_OVERLAP] += sign * triangle_overlap(g, a, b, t);
    if (c[SQUARE_OVERLAP] && s) part[SQUARE_OVERLAP] += sign * square_overlap(g, a, b, s);
    if (c[INDUCED_SQUARES] && (s || t)) part[INDUCED_SQUARES] += sign * induced_squares(g, a, b, t);
    if (c[NEIGHBOUR_GRADIENT]) part[NEIGHBOUR_GRADIENT] += sign * (gap(g->degree[a], g->degree[b]) + leaning(g, a) + leaning(g, b));
}

static double weighed(const Graph *g, const double *part, double energy, double size) {
    for (int i = 0; i < TERMS; i++) {
        energy += g->coupling[i] * part[i];
        size += fabs(g->coupling[i] * part[i]);
    }
    return fabs(energy) <= ROUNDING * size ? 0 : energy;
}

static double toggled(Graph *g, int a, int b) {
    double part[TERMS] = {0};
    int linked = has(g, a, b);
    double sign = linked ? -1 : 1;
    if (linked) flip(g, a, b);
    gained(g, a, b, sign, part);
    int da = g->degree[a], db = g->degree[b];
    double change = weighed(g, part, sign * (g->degree_change[da] + g->degree_change[db]), g->degree_size[da] + g->degree_size[db]);
    if (linked) flip(g, a, b);
    return change;
}

static double lost(const Graph *g, double change) { return g->cold ? (change <= 0 ? 1 : 0) : exp(-g->beta * change); }

static double highest(const Graph *g, double least) { return g->cold ? 0 : -log(least) / g->beta; }

static void keep(Graph *g, Move move) {
    if (g->count == g->room) g->moves = realloc(g->moves, sizeof *g->moves * (size_t)(g->room = 2 * g->room + 1024));
    g->moves[g->count++] = move;
}

static double beside(const Graph *g, int a, int b) {
    const node *l = near_of(g, a);
    double found = 0;
    for (int i = 0; i < g->degree[a]; i++) if (has(g, l[i], b)) found += 2.0 / ((double)g->degree[l[i]] * (g->degree[l[i]] - 1));
    return found;
}

static int around(Graph *g, int a, int b, int steps) {
    int head = 0, tail = 0;
    g->stamp++;
    g->mark[a] = g->stamp;
    g->queue[tail++] = a;
    if (g->mark[b] != g->stamp) {
        g->mark[b] = g->stamp;
        g->queue[tail++] = b;
    }
    for (int step = 0; step < steps; step++) {
        int end = tail;
        for (; head < end; head++) {
            const node *l = near_of(g, g->queue[head]);
            for (int i = 0; i < g->degree[g->queue[head]]; i++) if (g->mark[l[i]] != g->stamp) {
                g->mark[l[i]] = g->stamp;
                g->queue[tail++] = l[i];
            }
        }
    }
    return tail;
}

static double most_kept(const Graph *g) {
    double all = pairs(g->n), hastings = 1;
    if (!g->cold && g->add > 0 && g->del > 0) {
        double up = g->del * (all - g->m) / (g->add * (g->m + 1)), down = g->add * g->m / (g->del * (all - g->m + 1));
        hastings = fmax(1, fmax(up, down));
    }
    return LEAST / hastings;
}

static void weigh_toggle(Graph *g, int a, int b, int close, double least, double limit) {
    double change;
    int linked = has(g, a, b);
    if (!close && !linked && !g->coupling[NEIGHBOUR_GRADIENT]
        && g->coupling[EDGES] + g->degree_change[g->degree[a]] + g->degree_change[g->degree[b]] > limit + 1e-9 * (g->degree_size[g->degree[a]] + g->degree_size[g->degree[b]] + 1)) return;
    if (close || linked) change = toggled(g, a, b);
    else {
        double part[TERMS] = {0};
        part[EDGES] = 1;
        if (g->coupling[NEIGHBOUR_GRADIENT]) part[NEIGHBOUR_GRADIENT] = gap(g->degree[a], g->degree[b]) + leaning(g, a) + leaning(g, b);
        change = weighed(g, part, g->degree_change[g->degree[a]] + g->degree_change[g->degree[b]], g->degree_size[g->degree[a]] + g->degree_size[g->degree[b]]);
    }
    if (lost(g, change) <= least) return;
    keep(g, (Move){a, b, 0, 0, change, g->locality > 0 && close ? beside(g, a, b) : 0, TOGGLE});
}

static void reached(const Graph *g, int a, int32_t *two, int32_t *three) {
    memset(two, 0, sizeof *two * g->n);
    memset(three, 0, sizeof *three * g->n);
    const node *l = near_of(g, a);
    for (int i = 0; i < g->degree[a]; i++) {
        const node *k = near_of(g, l[i]);
        for (int j = 0; j < g->degree[l[i]]; j++) {
            if (k[j] == a) continue;
            two[k[j]]++;
            const node *q = near_of(g, k[j]);
            for (int f = 0; f < g->degree[k[j]]; f++) if (q[f] != l[i] && q[f] != a) three[q[f]]++;
        }
    }
}

static double least_gain(const Graph *g, int t, int s) {
    const double *c = g->coupling;
    double found = 0;
    if (c[TRIANGLES] < 0) found += c[TRIANGLES] * t;
    if (c[SQUARES] < 0) found += c[SQUARES] * s;
    if (c[INDUCED_SQUARES] < 0) found += c[INDUCED_SQUARES] * s;
    if (c[INDUCED_SQUARES] > 0) found -= c[INDUCED_SQUARES] * pairs(t);
    return found;
}

static double rewired(Graph *g, int a, int b, int c, int d, const double *base) {
    double part[TERMS];
    memcpy(part, base, sizeof part);
    gained(g, a, c, 1, part);
    flip(g, a, c);
    gained(g, b, d, 1, part);
    flip(g, a, c);
    return weighed(g, part, 0, 0);
}

static void weigh_swaps(Graph *g, int i, const uint8_t *fresh, double least) {
    int a = g->edge[i][0], b = g->edge[i][1];
    double alone[TERMS];
    around(g, a, b, g->reach);
    int touching = g->stamp;
    for (int q = 0; q < g->n; q++) g->close[q] = (uint8_t)(g->mark[q] == touching);
    around(g, a, b, FAR);
    int stamp = g->stamp;
    flip(g, a, b);
    memset(alone, 0, sizeof alone);
    gained(g, a, b, -1, alone);
    double here = 0, limit = highest(g, least);
    for (int t = 0; t < TERMS; t++) if (t != EDGES) here += g->coupling[t] * alone[t];
    int32_t *two[2] = {g->paths, g->paths + g->n}, *three[2] = {g->paths + 2 * g->n, g->paths + 3 * g->n};
    if (g->bounded) {
        reached(g, a, two[0], three[0]);
        reached(g, b, two[1], three[1]);
    }
    limit += 1e-9 * (1 + fabs(limit) + fabs(here));
    for (int j = 0; j < g->m; j++) {
        if (j == i || (fresh[j] && j < i)) continue;
        int c = g->edge[j][0], d = g->edge[j][1];
        if (g->mark[c] != stamp && g->mark[d] != stamp) {
            if (!g->coupling[NEIGHBOUR_GRADIENT] && here + g->drop[j] > limit) continue;
            double part[TERMS];
            for (int t = 0; t < TERMS; t++) part[t] = alone[t] - g->loss[j][t];
            for (int f = 0; f < 2; f++) {
                if (g->coupling[NEIGHBOUR_GRADIENT]) {
                    double da = g->degree[a] + 1, db = g->degree[b] + 1, dc = g->degree[f ? d : c], dd = g->degree[f ? c : d];
                    part[NEIGHBOUR_GRADIENT] = gap(da, dc) + gap(db, dd) - gap(da, db) - gap(dc, dd);
                }
                part[EDGES] = 0;
                double change = weighed(g, part, 0, 0);
                if (lost(g, change) > least) keep(g, (Move){a, b, f ? d : c, f ? c : d, change, 0, SWAP});
            }
            continue;
        }
        if (a == c || a == d || b == c || b == d) continue;
        int open_[2] = {!has(g, a, c) && !has(g, b, d), !has(g, a, d) && !has(g, b, c)};
        int apart = !g->close[c] && !g->close[d];
        if (g->bounded && apart) for (int f = 0; f < 2; f++) {
            int p = f ? d : c, q = f ? c : d;
            double bound = here + g->drop[j] + least_gain(g, two[0][p], three[0][p]) + least_gain(g, two[1][q], three[1][q] + 1);
            if (bound > limit) open_[f] = 0;
        }
        if (!open_[0] && !open_[1]) continue;
        double base[TERMS], removed = 0;
        memcpy(base, alone, sizeof base);
        flip(g, c, d);
        if (g->close[c] || g->close[d] || g->coupling[NEIGHBOUR_GRADIENT]) gained(g, c, d, -1, base);
        else for (int t = 0; t < TERMS; t++) base[t] -= g->loss[j][t];
        if (g->bounded) for (int t = 0; t < TERMS; t++) if (t != EDGES) removed += g->coupling[t] * base[t];
        for (int f = 0; f < 2; f++) if (open_[f]) {
            if (g->bounded) {
                int p = f ? d : c, q = f ? c : d;
                int t1 = two[0][p], t2 = two[1][q], s1 = three[0][p], s2 = three[1][q] + (has(g, b, p) && has(g, a, q));
                double bound = removed + least_gain(g, t1, s1) + least_gain(g, t2, s2);
                if (bound > limit) continue;
                if (!t1 && !t2 && !s1 && !s2) {
                    double part[TERMS];
                    memcpy(part, base, sizeof part);
                    part[EDGES] = 0;
                    { double change = weighed(g, part, 0, 0); if (lost(g, change) > least) keep(g, (Move){a, b, p, q, change, 0, SWAP}); }
                    continue;
                }
            }
            double change = rewired(g, a, b, f ? d : c, f ? c : d, base);
            if (lost(g, change) > least) keep(g, (Move){a, b, f ? d : c, f ? c : d, change, 0, SWAP});
        }
        flip(g, c, d);
    }
    flip(g, a, b);
}

static void alone_lost(Graph *g, int j) {
    int c = g->edge[j][0], d = g->edge[j][1];
    memset(g->loss[j], 0, sizeof g->loss[j]);
    flip(g, c, d);
    gained(g, c, d, 1, g->loss[j]);
    flip(g, c, d);
    g->drop[j] = 0;
    for (int t = 0; t < TERMS; t++) if (t != EDGES) g->drop[j] -= g->coupling[t] * g->loss[j][t];
}

static void philox(uint64_t key, uint64_t count, double out[2]) {
    uint32_t c[4] = {(uint32_t)count, (uint32_t)(count >> 32), 0x51u, 0}, k[2] = {(uint32_t)key, (uint32_t)(key >> 32)};
    for (int r = 0; r < 10; r++) {
        uint64_t p = 0xD2511F53ull * c[0], q = 0xCD9E8D57ull * c[2];
        uint32_t next[4] = {(uint32_t)(q >> 32) ^ c[1] ^ k[0], (uint32_t)q, (uint32_t)(p >> 32) ^ c[3] ^ k[1], (uint32_t)p};
        memcpy(c, next, sizeof c);
        k[0] += 0x9E3779B9u;
        k[1] += 0xBB67AE85u;
    }
    out[0] = ((((uint64_t)c[0] << 32 | c[1]) >> 11) + 0.5) * 0x1p-53;
    out[1] = ((((uint64_t)c[2] << 32 | c[3]) >> 11) + 0.5) * 0x1p-53;
}

typedef struct { double add, del, swap, near, up, down; } Shares;

static Shares shares(const Graph *g) {
    double all = pairs(g->n), m = g->m, away = 1 - g->locality;
    return (Shares){m < all ? away * g->add / (all - m) : 0, m > 0 ? away * g->del / m : 0, m > 1 ? away * g->swap / (m * (m - 1)) : 0, g->locality / g->n,
                    g->add > 0 ? g->del * (all - m) / (g->add * (m + 1)) : 0, g->del > 0 ? g->add * m / (g->del * (all - m + 1)) : 0};
}

static double chance(const Graph *g, const Shares *s, const Move *move, double *near) {
    double x = lost(g, move->change), plain = x < 1 ? x : 1;
    *near = 0;
    if (move->kind == SWAP) return s->swap * plain;
    int linked = has(g, move->a, move->b);
    double r = g->cold ? x : (linked ? s->down : s->up) * x;
    *near = s->near * move->near * plain;
    return (linked ? s->del : s->add) * (r < 1 ? r : 1) + *near;
}

static void rebuild(Graph *g, int all) {
    uint8_t *close = calloc(g->n, 1), *fresh = calloc(g->m + 1, 1);
    int *near = malloc(sizeof(int) * g->n), count = 0;
    for (int u = 0; u < g->n; u++) if (all || g->hit[u]) { close[u] = 1; near[count++] = u; }
    double least = most_kept(g), limit = highest(g, least);
    long kept = 0;
    for (long i = 0; i < g->count; i++) {
        const Move *m = g->moves + i;
        if (close[m->a] || close[m->b] || (m->kind == SWAP && (close[m->c] || close[m->d]))) continue;
        g->moves[kept++] = *m;
    }
    g->count = kept;
    for (int i = 0; i < count; i++) {
        int u = near[i];
        around(g, u, u, FAR);
        int stamp = g->stamp;
        for (int v = 0; v < g->n; v++) if (v != u && !(close[v] && v < u)) weigh_toggle(g, u, v, g->mark[v] == stamp, least, limit);
    }
    if (g->swap > 0) {
        for (int j = 0; j < g->m; j++) if ((fresh[j] = close[g->edge[j][0]] || close[g->edge[j][1]])) alone_lost(g, j);
        for (int j = 0; j < g->m; j++) if (fresh[j]) weigh_swaps(g, j, fresh, least);
    }
    free(close);
    free(fresh);
    free(near);
}

static void touch(Graph *g, int a, int b) {
    int found = around(g, a, b, g->reach);
    for (int i = 0; i < found; i++) g->hit[g->queue[i]] = 1;
}

static int find(const Graph *g, int a, int b) {
    for (int j = 0; j < g->m; j++) if ((g->edge[j][0] == a && g->edge[j][1] == b) || (g->edge[j][0] == b && g->edge[j][1] == a)) return j;
    return -1;
}

static Graph *opened(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold,
                     const double *mix, double locality, uint64_t seed) {
    Graph *g = calloc(1, sizeof *g);
    const double *c = coupling;
    g->n = n;
    g->words = (n + 63) / 64;
    g->uses_squares = c[SQUARES] || c[SQUARE_OVERLAP] || c[INDUCED_SQUARES];
    g->uses_triangles = c[TRIANGLES] || c[TRIANGLE_OVERLAP] || c[INDUCED_SQUARES];
    g->reach = c[SQUARE_OVERLAP] ? 2 : 1;
    g->beta = beta;
    g->cold = cold;
    g->add = mix[0];
    g->del = mix[1];
    g->swap = mix[2];
    g->locality = locality;
    g->key = seed;
    memcpy(g->coupling, coupling, sizeof g->coupling);
    g->degree_change = malloc(sizeof(double) * n);
    g->degree_size = malloc(sizeof(double) * n);
    memcpy(g->degree_change, degree_change, sizeof(double) * n);
    memcpy(g->degree_size, degree_size, sizeof(double) * n);
    g->row = calloc((size_t)n * g->words, 8);
    g->list = malloc((size_t)n * n * sizeof *g->list);
    g->degree = calloc(n, sizeof(int));
    g->mark = calloc(n, sizeof(int));
    g->queue = malloc(sizeof(int) * n);
    g->hit = calloc(n, 1);
    g->close = calloc(n, 1);
    g->paths = malloc(sizeof(int32_t) * 4 * (size_t)n);
    g->bounded = !c[NEIGHBOUR_GRADIENT] && c[TRIANGLE_OVERLAP] >= 0 && c[SQUARE_OVERLAP] >= 0;
    size_t most = (size_t)(pairs(n) < 40.0 * n ? pairs(n) : 40.0 * n) + 2;
    g->edge = malloc(sizeof(int[2]) * most);
    g->loss = malloc(sizeof(double[TERMS]) * most);
    g->drop = malloc(sizeof(double) * most);
    for (int i = 0; i < m; i++) {
        flip(g, edges[2 * i], edges[2 * i + 1]);
        g->edge[i][0] = edges[2 * i];
        g->edge[i][1] = edges[2 * i + 1];
    }
    g->m = m;
    return g;
}

static void closed(Graph *g) {
    free(g->degree_change); free(g->degree_size); free(g->row); free(g->list); free(g->degree); free(g->mark); free(g->queue); free(g->hit); free(g->close); free(g->paths); free(g->edge); free(g->loss); free(g->drop);
    free(g->moves); free(g);
}

long gsd_quiet_moves(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix,
                     double locality, long room, int *who, double *what) {
    Graph *g = opened(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, 1);
    rebuild(g, 1);
    Shares s = shares(g);
    long count = g->count;
    for (long i = 0; i < count && i < room; i++) {
        const Move *w = g->moves + i;
        int given[5] = {w->kind, w->a, w->b, w->c, w->d};
        double near;
        memcpy(who + 5 * i, given, sizeof given);
        what[2 * i] = w->change;
        what[2 * i + 1] = chance(g, &s, w, &near);
    }
    closed(g);
    return count;
}

int gsd_quiet_run(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix,
                  double locality, uint64_t seed, int check, double target, int64_t most, int most_edges, double seconds, int marks, const double *mark, double *seen,
                  int *edges_out, int *m_out, double *at_out, double *energy_out, int64_t *events, double *last_event, double *chance_left, int64_t *kinds, int *ended) {
    Graph *g = opened(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, seed);
    double at = *at_out, energy = 0, stop = (double)clock() / CLOCKS_PER_SEC + seconds, total = 0;
    int next = 0;
    uint64_t draws = (uint64_t)*events;
    rebuild(g, 1);
    while (next < marks && mark[next] < at) next++;
    for (;;) {
        Shares s = shares(g);
        double near;
        total = 0;
        for (long i = 0; i < g->count; i++) total += chance(g, &s, g->moves + i, &near);
        double u[2];
        philox(g->key, draws, u);
        double wait = total > 0 ? floor(log(u[0]) / log1p(-(total < 1 ? total : 1 - 1e-16))) + 1 : INFINITY, to = at + wait;
        while (next < marks && mark[next] < to && mark[next] <= target) { seen[2 * next] = g->m; seen[2 * next + 1] = energy; next++; }
        *ended = total <= 0 ? ENDED_AT_REST : to > target ? ENDED_AT_TARGET : (int64_t)draws >= most ? ENDED_BY_EVENTS : g->m > most_edges ? ENDED_BY_CAP
                 : (draws & 63) == 0 && (double)clock() / CLOCKS_PER_SEC > stop ? ENDED_BY_SECONDS : -1;
        if (*ended >= 0) { if (*ended == ENDED_AT_TARGET || *ended == ENDED_AT_REST) at = target; break; }
        at = to;
        draws++;
        double pick = u[1] * total, w = 0;
        long i = 0;
        for (;; i++) {
            w = chance(g, &s, g->moves + i, &near);
            if (pick < w || i == g->count - 1) break;
            pick -= w;
        }
        Move v = g->moves[i];
        energy += v.change;
        *last_event = at;
        memset(g->hit, 0, g->n);
        if (v.kind == TOGGLE) {
            int linked = has(g, v.a, v.b), close = pick < near;
            kinds[linked ? (close ? DELETED_NEAR : DELETED) : (close ? ADDED_NEAR : ADDED)]++;
            touch(g, v.a, v.b);
            flip(g, v.a, v.b);
            touch(g, v.a, v.b);
            if (linked) {
                int j = find(g, v.a, v.b);
                g->edge[j][0] = g->edge[g->m - 1][0];
                g->edge[j][1] = g->edge[g->m - 1][1];
                memcpy(g->loss[j], g->loss[g->m - 1], sizeof g->loss[j]);
                g->drop[j] = g->drop[g->m - 1];
                g->m--;
            } else {
                g->edge[g->m][0] = v.a;
                g->edge[g->m++][1] = v.b;
            }
        } else {
            kinds[SWAPPED]++;
            touch(g, v.a, v.b);
            touch(g, v.c, v.d);
            int j = find(g, v.a, v.b), k = find(g, v.c, v.d);
            flip(g, v.a, v.b);
            flip(g, v.c, v.d);
            flip(g, v.a, v.c);
            flip(g, v.b, v.d);
            g->edge[j][0] = v.a; g->edge[j][1] = v.c;
            g->edge[k][0] = v.b; g->edge[k][1] = v.d;
            touch(g, v.a, v.c);
            touch(g, v.b, v.d);
        }
        rebuild(g, 0);
        if (check) {
            long held = g->count;
            double kept = 0, whole = 0;
            Shares t = shares(g);
            for (long q = 0; q < held; q++) kept += chance(g, &t, g->moves + q, &near);
            rebuild(g, 1);
            for (long q = 0; q < g->count; q++) whole += chance(g, &t, g->moves + q, &near);
            if (held != g->count || fabs(whole - kept) > 1e-9 * whole) { *ended = -2 - (int)(held - g->count); break; }
        }
    }
    *events = (int64_t)draws;
    *chance_left = total;
    *at_out = at;
    *energy_out = energy;
    *m_out = g->m;
    for (int i = 0; i < g->m; i++) { edges_out[2 * i] = g->edge[i][0]; edges_out[2 * i + 1] = g->edge[i][1]; }
    closed(g);
    return 0;
}
