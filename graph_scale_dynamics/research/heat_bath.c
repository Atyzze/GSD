#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

enum { EDGES, DEGREE_SQUARES, WEDGES, TRIANGLES, TRIANGLE_OVERLAP, SQUARES, SQUARE_OVERLAP, INDUCED_SQUARES,
       NEIGHBOUR_GRADIENT, ANCHOR, ANCHOR_ABS, DEGREE_CUBES, DEGREE_FOURTHS, TERMS };
enum { ENDED_BY_SPAN, ENDED_BY_EVENTS, ENDED_BY_CAP, ENDED_BY_SECONDS, ENDED_AT_REST };
enum { TIME, KEPT_EDGES, KEPT_DEGREE_SQUARES, KEPT_TRIANGLES, KEPT_SQUARES, KEPT_ENERGY, KEPT };

#define LARGEST 1024
#define WORDS (LARGEST / 64)
#define NOTHING_LEFT 1e-300
#define ROUNDING 1e-12

typedef struct {
    int n, words, anchor, anchor_abs, zero_temperature;
    double coupling[TERMS], beta;
    uint64_t row[LARGEST][WORDS], random[2];
    int degree[LARGEST];
} Graph;

#define EACH(x, bits, words)                                                                  \
    for (int w_##x = 0; w_##x < (words); w_##x++)                                             \
        for (uint64_t m_##x = (bits)[w_##x]; m_##x; m_##x &= m_##x - 1)                       \
            for (int x = w_##x * 64 + __builtin_ctzll(m_##x), once_##x = 1; once_##x; once_##x = 0)

static int has(const Graph *g, int a, int b) { return (int)(g->row[a][b >> 6] >> (b & 63) & 1); }
static double pairs(double x) { return x * (x - 1) / 2; }

static double uniform(Graph *g) {
    uint64_t a = g->random[0], b = g->random[1];
    g->random[0] = b;
    a ^= a << 23;
    g->random[1] = a ^ b ^ (a >> 17) ^ (b >> 26);
    return (double)((g->random[1] + b) >> 11) * 0x1p-53;
}

static void flip(Graph *g, int a, int b) {
    int step = has(g, a, b) ? -1 : 1;
    g->row[a][b >> 6] ^= 1ull << (b & 63);
    g->row[b][a >> 6] ^= 1ull << (a & 63);
    g->degree[a] += step;
    g->degree[b] += step;
}

static int common(const Graph *g, int a, int b) {
    int found = 0;
    for (int w = 0; w < g->words; w++) found += __builtin_popcountll(g->row[a][w] & g->row[b][w]);
    return found;
}

static int squares_on(const Graph *g, int a, int b) {
    int found = 0;
    EACH(x, g->row[a], g->words) {
        if (x != b) found += common(g, x, b) - has(g, a, b);
    }
    return found;
}

static double triangle_overlap(const Graph *g, int a, int b, int triangles) {
    double change = pairs(triangles);
    uint64_t both[WORDS];
    for (int w = 0; w < g->words; w++) both[w] = g->row[a][w] & g->row[b][w];
    EACH(x, both, g->words) change += common(g, a, x) + common(g, b, x);
    return change;
}

static double square_overlap(const Graph *g, int a, int b, int squares) {
    double change = pairs(squares);
    for (int side = 0; side < 2; side++) {
        int near = side ? b : a, far = side ? a : b;
        EACH(x, g->row[near], g->words) {
            int gained = common(g, x, far);
            if (gained) {
                int before = squares_on(g, near, x);
                change += pairs(before + gained) - pairs(before);
            }
        }
    }
    EACH(x, g->row[a], g->words) {
        uint64_t across[WORDS];
        for (int w = 0; w < g->words; w++) across[w] = g->row[x][w] & g->row[b][w];
        EACH(y, across, g->words) {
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
    uint64_t both[WORDS];
    for (int w = 0; w < g->words; w++) both[w] = g->row[a][w] & g->row[b][w];
    EACH(x, g->row[a], g->words) {
        if (!has(g, b, x))
            for (int w = 0; w < g->words; w++)
                made += __builtin_popcountll(g->row[x][w] & g->row[b][w] & ~g->row[a][w]);
    }
    EACH(x, both, g->words) {
        int joined = 0;
        for (int w = 0; w < g->words; w++) joined += __builtin_popcountll(both[w] & g->row[x][w]);
        broken += triangles - 1 - joined;
    }
    return made - broken / 2;
}

static double neighbour_gradient(const Graph *g, int a, int b) {
    double da = g->degree[a], db = g->degree[b], change = (da - db) * (da - db);
    EACH(x, g->row[a], g->words) change += 2 * (da - g->degree[x]) + 1;
    EACH(y, g->row[b], g->words) change += 2 * (db - g->degree[y]) + 1;
    return change;
}

static double with_less_without(Graph *g, int a, int b, int *triangles, int *squares) {
    int present = has(g, a, b);
    if (present) flip(g, a, b);
    const double *c = g->coupling;
    double da = g->degree[a], db = g->degree[b], part[TERMS] = {0}, energy = 0, size = 0;
    int t = common(g, a, b), s = 0;
    if (squares || c[SQUARES] || c[SQUARE_OVERLAP]) EACH(x, g->row[a], g->words) s += common(g, x, b);
    part[EDGES] = 1;
    part[DEGREE_SQUARES] = 2 * (da + db) + 2;
    part[WEDGES] = da + db;
    part[TRIANGLES] = t;
    part[SQUARES] = s;
    part[DEGREE_CUBES] = 3 * (da * da + da + db * db + db) + 2;
    part[DEGREE_FOURTHS] = 4 * (da * da * da + db * db * db) + 6 * (da * da + db * db) + 4 * (da + db) + 2;
    part[ANCHOR] = 2 * (da + db - 2 * g->anchor) + 2;
    part[ANCHOR_ABS] = (da >= g->anchor_abs ? 1 : -1) + (db >= g->anchor_abs ? 1 : -1);
    if (c[TRIANGLE_OVERLAP]) part[TRIANGLE_OVERLAP] = triangle_overlap(g, a, b, t);
    if (c[SQUARE_OVERLAP]) part[SQUARE_OVERLAP] = square_overlap(g, a, b, s);
    if (c[INDUCED_SQUARES]) part[INDUCED_SQUARES] = induced_squares(g, a, b, t);
    if (c[NEIGHBOUR_GRADIENT]) part[NEIGHBOUR_GRADIENT] = neighbour_gradient(g, a, b);
    if (present) flip(g, a, b);
    for (int i = 0; i < TERMS; i++) {
        energy += c[i] * part[i];
        size += fabs(c[i] * part[i]);
    }
    if (triangles) *triangles = t;
    if (squares) *squares = s;
    return fabs(energy) <= ROUNDING * size ? 0 : energy;
}

static double rate(Graph *g, int a, int b) {
    double change = with_less_without(g, a, b, 0, 0);
    if (has(g, a, b)) change = -change;
    if (g->zero_temperature) return change < 0 ? 1 : change == 0 ? 0.5 : 0;
    return 1 / (1 + exp(g->beta * change));
}

static double sum(const double *values, int from, int to) {
    double lane[8] = {0}, total = 0;
    int i = from;
    for (; i + 8 <= to; i += 8)
        for (int k = 0; k < 8; k++) lane[k] += values[i + k];
    for (; i < to; i++) total += values[i];
    for (int k = 0; k < 8; k++) total += lane[k];
    return total;
}

static Graph *opened(int n, int m, const int *edges, const double *coupling, int anchor, int anchor_abs, double beta,
                     int zero_temperature, uint64_t seed) {
    Graph *g = calloc(1, sizeof *g);
    if (!g) return 0;
    g->n = n;
    g->words = (n + 63) / 64;
    g->anchor = anchor;
    g->anchor_abs = anchor_abs;
    g->beta = beta;
    g->zero_temperature = zero_temperature;
    memcpy(g->coupling, coupling, sizeof g->coupling);
    g->random[0] = seed * 0x9E3779B97F4A7C15ull + 1;
    g->random[1] = seed ^ 0xD1B54A32D192ED03ull;
    for (int i = 0; i < 20; i++) uniform(g);
    for (int i = 0; i < m; i++) flip(g, edges[2 * i], edges[2 * i + 1]);
    return g;
}

int gsd_heat_bath_changes(int n, int m, const int *edges, const double *coupling, int anchor, int anchor_abs, double *out) {
    Graph *g = opened(n, m, edges, coupling, anchor, anchor_abs, 1, 0, 1);
    if (!g) return -1;
    for (int a = 0, i = 0; a < n; a++)
        for (int b = a + 1; b < n; b++) out[i++] = with_less_without(g, a, b, 0, 0);
    free(g);
    return 0;
}

static void keep(double *out, int batches, double span, double from, double to, const double *now) {
    if (to > span) to = span;
    if (from < 0) from = 0;
    while (from < to) {
        int batch = (int)(from / span * batches);
        if (batch >= batches) return;
        double until = (batch + 1) * span / batches;
        if (until > to) until = to;
        if (until <= from) until = nextafter(from, INFINITY);
        double *row = out + KEPT * batch;
        row[TIME] += until - from;
        for (int k = 1; k < KEPT; k++) row[k] += (until - from) * now[k];
        from = until;
    }
}

int gsd_heat_bath_run(int n, int m, const int *edges, const double *coupling, int anchor, int anchor_abs, double beta,
                      int zero_temperature, uint64_t seed, double burn, double span, int batches, int64_t most, int most_edges,
                      double seconds, double *out, int *edges_out, int *m_out, int64_t *events, int64_t *last_fall,
                      double *rate_left, int *ended) {
    Graph *g = opened(n, m, edges, coupling, anchor, anchor_abs, beta, zero_temperature, seed);
    double *rates = calloc((size_t)n * n, sizeof *rates), *of_row = calloc(n, sizeof *of_row);
    if (!g || !rates || !of_row) {
        free(g);
        free(rates);
        free(of_row);
        return -1;
    }
    double now[KEPT] = {0}, at = -burn, total = 0, stop = (double)clock() / CLOCKS_PER_SEC + seconds;
    now[KEPT_EDGES] = m;
    for (int a = 0; a < n; a++) {
        now[KEPT_DEGREE_SQUARES] += (double)g->degree[a] * g->degree[a];
        EACH(b, g->row[a], g->words) if (a < b) {
            now[KEPT_TRIANGLES] += common(g, a, b);
            now[KEPT_SQUARES] += squares_on(g, a, b);
        }
        for (int b = a + 1; b < n; b++) rates[(size_t)a * n + b] = rate(g, a, b);
        of_row[a] = sum(rates + (size_t)a * n, a + 1, n);
    }
    now[KEPT_TRIANGLES] /= 3;
    now[KEPT_SQUARES] /= 4;
    memset(out, 0, sizeof(double) * KEPT * batches);
    *events = *last_fall = 0;
    for (;;) {
        total = sum(of_row, 0, n);
        double until = total > NOTHING_LEFT ? at + 1 / total : INFINITY;
        keep(out, batches, span, at, until, now);
        at = until;
        *ended = total <= NOTHING_LEFT ? ENDED_AT_REST : at >= span ? ENDED_BY_SPAN : *events >= most ? ENDED_BY_EVENTS
                 : now[KEPT_EDGES] > most_edges ? ENDED_BY_CAP : (double)clock() / CLOCKS_PER_SEC > stop ? ENDED_BY_SECONDS : -1;
        if (*ended >= 0) break;
        double pick = uniform(g) * total;
        int a = 0, b;
        while (a < n - 2 && pick >= of_row[a]) pick -= of_row[a++];
        const double *row = rates + (size_t)a * n;
        for (b = a + 1; b < n - 1 && pick >= row[b]; b++) pick -= row[b];
        if (row[b] <= 0) continue;
        int triangles, squares, sign = has(g, a, b) ? -1 : 1;
        double change = sign * with_less_without(g, a, b, &triangles, &squares);
        double before = (double)g->degree[a] * g->degree[a] + (double)g->degree[b] * g->degree[b];
        flip(g, a, b);
        now[KEPT_EDGES] += sign;
        now[KEPT_DEGREE_SQUARES] += (double)g->degree[a] * g->degree[a] + (double)g->degree[b] * g->degree[b] - before;
        now[KEPT_TRIANGLES] += sign * triangles;
        now[KEPT_SQUARES] += sign * squares;
        now[KEPT_ENERGY] += change;
        *events += 1;
        if (change < 0) *last_fall = *events;
        uint64_t near[WORDS];
        for (int w = 0; w < g->words; w++) near[w] = g->row[a][w] | g->row[b][w];
        near[a >> 6] |= 1ull << (a & 63);
        near[b >> 6] |= 1ull << (b & 63);
        if (g->coupling[SQUARE_OVERLAP]) {
            uint64_t wider[WORDS];
            memcpy(wider, near, sizeof wider);
            EACH(x, near, g->words) for (int w = 0; w < g->words; w++) wider[w] |= g->row[x][w];
            memcpy(near, wider, sizeof near);
        }
        EACH(u, near, g->words) for (int v = 0; v < n; v++) {
            if (v == u || (v < u && (near[v >> 6] >> (v & 63) & 1))) continue;
            int low = u < v ? u : v, high = u < v ? v : u;
            rates[(size_t)low * n + high] = rate(g, low, high);
        }
        for (int u = 0; u < n; u++) of_row[u] = sum(rates + (size_t)u * n, u + 1, n);
    }
    *rate_left = total;
    *m_out = 0;
    for (int u = 0; u < n; u++)
        EACH(v, g->row[u], g->words) if (u < v) {
            edges_out[2 * *m_out] = u;
            edges_out[2 * *m_out + 1] = v;
            *m_out += 1;
        }
    free(g);
    free(rates);
    free(of_row);
    return 0;
}
