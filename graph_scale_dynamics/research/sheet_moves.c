#include <immintrin.h>
#include "quiet_moves.c"

#ifndef NODES
#define NODES 64
#endif
#define WIDE (NODES / 32)
#define LINKS (8 * NODES)
#define BLOCKS (LINKS / 32)
#define SQUARES_HELD (24 * LINKS)
#define SETS 5
#define FARTHEST 20000
#define MIDDLE 32768
#define WHOLE_IDS 65536
#define MOST_IDS (1 << 20)
#define LOW_BITS 48
#define FINEST 20
#define MOST_FOLLOWED 8
#define HELD_BYTES (192l << 20)

enum { ADDS, DELETES, SWAPS, WAYS };

typedef struct { int16_t at[NODES]; } __attribute__((aligned(64))) Row;
typedef struct { int16_t at[LINKS]; } __attribute__((aligned(64))) Line;
typedef struct { uint32_t at[BLOCKS]; } __attribute__((aligned(64))) Marks;
typedef struct { int triangle, square, four, triangle_pair, square_pair; } Price;
typedef struct { uint8_t u, v; uint16_t on[3]; } Square;
typedef struct { __m128i split; int64_t of; int64_t spare; } Weight;
typedef struct { uint64_t name; int m; long used, toggles, count, room; uint32_t *who; int32_t *what; uint8_t *in; whole bucket[BUCKETS]; } Held;

typedef struct {
    uint64_t row[NODES][NODES / 64], name;
    int n, m, sets, whole_weights, triangles, last_swap, *last_toggle[2], degree[NODES], first[NODES + 1], price_loss[SETS][LINKS], term[SETS];
    double unit, last_change;
    Graph law;
    Price price[SETS];
    int16_t step[NODES + 2];
    uint8_t near[NODES][NODES], c[LINKS], d[LINKS], toggle_in[NODES][NODES];
    uint16_t link[NODES][NODES], from[LINKS + 32] __attribute__((aligned(64))), to[LINKS + 32] __attribute__((aligned(64)));
    Row ones[NODES], cn[NODES], walk[NODES], pairs_of[NODES], pairs_back[NODES], beside_squares[NODES], on_squares[NODES], reach_squares[NODES], beside_triangles[NODES], on_triangles[NODES], four[NODES];
    Row put_in[SETS][NODES], of_link[SETS][LINKS][2], turned[LINKS + 32][2], leaning_to[LINKS];
    Line across[SETS][2][NODES], cn_from[NODES], cn_to[NODES], both[LINKS], extra[SETS][2], shared;
    Marks at_from[NODES], at_to[NODES], shut_from[NODES], shut_to[NODES];
    int square[LINKS], triangle[LINKS], square_from[LINKS + 1];
    Square squares[SQUARES_HELD];
    double *value, *taken;
    Weight *weight[WAYS];
    int ids, id_room, *id_at, id_mask;
    Shares now;
    int64_t now_at;
    Held held[KEPT], *on;
    int kept;
    long used, bytes, weighed, handed;
    Graph *dense;
    char *room;
} Sheet;

static inline __m512i at(const int16_t *p, int i) { return _mm512_load_si512(p + 32 * i); }
static inline void put(int16_t *p, int i, __m512i x) { _mm512_store_si512(p + 32 * i, x); }
static inline __m512i add(__m512i x, __m512i y) { return _mm512_add_epi16(x, y); }
static inline __m512i sub(__m512i x, __m512i y) { return _mm512_sub_epi16(x, y); }
static inline __m512i mul(__m512i x, __m512i y) { return _mm512_mullo_epi16(x, y); }
static inline __m512i all(int x) { return _mm512_set1_epi16((short)x); }
static inline __mmask32 linked_to(const Sheet *e, int x, int i) { return ((const uint32_t *)e->row[x])[i]; }
static inline int joined(const Sheet *e, int a, int b) { return (int)(e->row[a][b >> 6] >> (b & 63) & 1); }
static inline __m512i chosen(__m512i x) { return _mm512_srli_epi16(mul(x, sub(x, all(1))), 1); }

static void change_link(Sheet *e, int a, int b) {
    e->row[a][b >> 6] ^= 1ull << (b & 63);
    e->row[b][a >> 6] ^= 1ull << (a & 63);
    e->name ^= named(a, b);
}

static int laid_out(Sheet *e) {
    int m = 0;
    for (int x = 0; x < e->n; x++) {
        int k = 0;
        for (int w = 0; w < NODES / 64; w++) for (uint64_t left = e->row[x][w]; left; left &= left - 1) e->near[x][k++] = (uint8_t)(64 * w + __builtin_ctzll(left));
        e->degree[x] = k;
    }
    for (int x = 0; x < e->n; x++) {
        e->first[x] = m;
        for (int i = 0; i < e->degree[x]; i++) {
            int y = e->near[x][i];
            if (y < x) continue;
            if (m == LINKS) return 0;
            e->c[m] = (uint8_t)x;
            e->d[m] = (uint8_t)y;
            e->from[m] = (uint16_t)x;
            e->to[m] = (uint16_t)y;
            e->link[x][y] = e->link[y][x] = (uint16_t)m++;
        }
    }
    for (int x = e->n; x <= NODES; x++) e->first[x] = m;
    for (int j = m; j & 31; j++) e->from[j] = e->to[j] = 0;
    return 1;
}

static int counted(Sheet *e, int square_pairs, int triangle_pairs) {
    int n = e->n, m = e->m, triangles = 0;
    for (int x = 0; x < NODES; x++) for (int i = 0; i < WIDE; i++) put(e->ones[x].at, i, _mm512_maskz_set1_epi16(linked_to(e, x, i), 1));
    for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) {
        __m512i sum = _mm512_setzero_si512();
        for (int k = 0; k < e->degree[x]; k++) sum = add(sum, at(e->ones[e->near[x][k]].at, i));
        put(e->cn[x].at, i, sum);
    }
    for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) {
        __m512i sum = _mm512_setzero_si512();
        for (int k = 0; k < e->degree[x]; k++) sum = add(sum, at(e->cn[e->near[x][k]].at, i));
        put(e->walk[x].at, i, sum);
    }
    for (int j = 0; j < m; j++) {
        int a = e->c[j], b = e->d[j];
        e->triangle[j] = e->cn[a].at[b];
        e->square[j] = e->walk[a].at[b] - e->degree[a] - e->degree[b] + 1;
        triangles += e->triangle[j];
    }
    e->triangles = triangles / 3;
    if (e->triangles && (square_pairs || triangle_pairs)) {
        for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) put(e->on_triangles[x].at, i, _mm512_setzero_si512());
        for (int j = 0; j < m; j++) e->on_triangles[e->c[j]].at[e->d[j]] = e->on_triangles[e->d[j]].at[e->c[j]] = (int16_t)e->triangle[j];
        for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) {
            __m512i sum = _mm512_setzero_si512(), inside = sum;
            for (int k = 0; k < e->degree[x]; k++) {
                int u = e->near[x][k];
                sum = add(_mm512_mask_add_epi16(sum, linked_to(e, u, i), sum, all(e->triangle[e->link[x][u]])), at(e->on_triangles[u].at, i));
                for (int l = 0; l < k; l++) if (joined(e, u, e->near[x][l])) inside = _mm512_mask_add_epi16(inside, linked_to(e, u, i) & linked_to(e, e->near[x][l], i), inside, all(1));
            }
            put(e->beside_triangles[x].at, i, sum);
            put(e->four[x].at, i, inside);
        }
    }
    if (!square_pairs) return 1;
    for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) {
        put(e->on_squares[x].at, i, _mm512_setzero_si512());
        put(e->pairs_of[x].at, i, chosen(at(e->cn[x].at, i)));
    }
    for (int j = 0; j < m; j++) e->on_squares[e->c[j]].at[e->d[j]] = e->on_squares[e->d[j]].at[e->c[j]] = (int16_t)e->square[j];
    for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) {
        __m512i sum = _mm512_setzero_si512();
        for (int k = 0; k < e->degree[x]; k++) {
            int u = e->near[x][k];
            sum = add(_mm512_mask_add_epi16(sum, linked_to(e, u, i), sum, all(e->square[e->link[x][u]])), at(e->on_squares[u].at, i));
        }
        put(e->beside_squares[x].at, i, sum);
    }
    for (int x = 0; x < n; x++) for (int i = 0; i < WIDE; i++) {
        __m512i sum = _mm512_setzero_si512();
        for (int k = 0; k < e->degree[x]; k++) {
            int u = e->near[x][k];
            __m512i one = add(mul(at(e->cn[u].at, i), all(e->square[e->link[x][u]])), at(e->beside_squares[u].at, i));
            sum = add(sum, add(one, at(e->pairs_of[u].at, i)));
        }
        put(e->reach_squares[x].at, i, sum);
    }
    for (int x = 0; x < n; x++) {
        __m512i sum[WIDE];
        for (int i = 0; i < WIDE; i++) sum[i] = _mm512_setzero_si512();
        for (int w = 0; w < WIDE; w++) for (uint32_t left = _mm512_cmpgt_epi16_mask(at(e->pairs_of[x].at, w), _mm512_setzero_si512()); left; left &= left - 1) {
            int u = 32 * w + __builtin_ctz(left);
            __m512i many = all(e->pairs_of[x].at[u]);
            for (int i = 0; i < WIDE; i++) sum[i] = _mm512_mask_add_epi16(sum[i], linked_to(e, u, i), sum[i], many);
        }
        for (int i = 0; i < WIDE; i++) put(e->pairs_back[x].at, i, sum[i]);
    }
    int found = 0, blocks = (m + 31) / 32;
    for (int j = 0; j < m; j++) for (int v = 0; v < blocks; v++) put(e->both[j].at, v, _mm512_setzero_si512());
    for (int j = 0; j < m; j++) {
        int a = e->c[j], b = e->d[j];
        e->square_from[j] = found;
        for (int k = 0; k < e->degree[a]; k++) {
            int u = e->near[a][k];
            if (u == b) continue;
            for (int w = 0; w < NODES / 64; w++) for (uint64_t left = e->row[u][w] & e->row[b][w]; left; left &= left - 1) {
                int v = 64 * w + __builtin_ctzll(left);
                if (v == a) continue;
                if (found == SQUARES_HELD) return 0;
                Square one = {(uint8_t)u, (uint8_t)v, {e->link[a][u], e->link[u][v], e->link[v][b]}};
                e->squares[found++] = one;
                for (int o = 0; o < 3; o++) e->both[j].at[one.on[o]]++;
            }
        }
    }
    e->square_from[m] = found;
    for (int x = 0; x < n; x++) for (int v = 0; v < blocks; v++) {
#if WIDE == 2
        __m512i low = at(e->cn[x].at, 0), high = at(e->cn[x].at, 1);
        put(e->cn_from[x].at, v, _mm512_permutex2var_epi16(low, _mm512_load_si512(e->from + 32 * v), high));
        put(e->cn_to[x].at, v, _mm512_permutex2var_epi16(low, _mm512_load_si512(e->to + 32 * v), high));
#else
        for (int k = 0; k < 32; k++) {
            e->cn_from[x].at[32 * v + k] = e->cn[x].at[e->from[32 * v + k]];
            e->cn_to[x].at[32 * v + k] = e->cn[x].at[e->to[32 * v + k]];
        }
#endif
    }
    return 1;
}

static int in_reach(const Sheet *e, const Price *w) {
    int nearest = 1, walks = 1;
    for (int x = 0; x < e->n; x++) for (int i = 0; i < WIDE; i++) {
        nearest = (int)fmax(nearest, _mm512_reduce_max_epi32(_mm512_max_epi32(_mm512_and_si512(at(e->cn[x].at, i), _mm512_set1_epi32(0xffff)), _mm512_srli_epi32(at(e->cn[x].at, i), 16))));
        walks = (int)fmax(walks, _mm512_reduce_max_epi32(_mm512_max_epi32(_mm512_and_si512(at(e->walk[x].at, i), _mm512_set1_epi32(0xffff)), _mm512_srli_epi32(at(e->walk[x].at, i), 16))));
    }
    double c = nearest + 1.0, s = walks + 1.0;
    if (c > 180 || s > 20000) return 0;
    return 2 * c * abs(w->triangle) + 2 * s * abs(w->square) + 6 * c * c * abs(w->triangle_pair) + c * c * abs(w->four) + 10 * s * s * abs(w->square_pair) < FARTHEST;
}

static void put_in_prices(Sheet *e, int set) {
    Price w = e->price[set];
    int inside = e->triangles && (w.four || w.triangle_pair || w.square_pair);
    for (int x = 0; x < e->n; x++) for (int i = 0; i < WIDE; i++) {
        __m512i cn = at(e->cn[x].at, i), walk = at(e->walk[x].at, i), sum = add(mul(cn, all(w.triangle)), mul(walk, all(w.square)));
        if (w.triangle_pair) {
            __m512i one = chosen(cn);
            if (inside) one = add(one, at(e->beside_triangles[x].at, i));
            sum = add(sum, mul(one, all(w.triangle_pair)));
        }
        if (inside) sum = add(sum, mul(at(e->four[x].at, i), all(w.four + w.square_pair)));
        if (w.square_pair) sum = add(sum, mul(add(add(at(e->reach_squares[x].at, i), at(e->pairs_back[x].at, i)), chosen(walk)), all(w.square_pair)));
        put(e->put_in[set][x].at, i, sum);
    }
}

static int square_loss(const Sheet *e, int j) {
    int a = e->c[j], b = e->d[j], s = e->square[j], all_on = 0, squared = s;
    for (int q = e->square_from[j]; q < e->square_from[j + 1]; q++) for (int o = 0; o < 3; o++) all_on += e->square[e->squares[q].on[o]];
    for (int k = 0; k < e->degree[a]; k++) if (e->near[a][k] != b) { int g = e->cn[b].at[e->near[a][k]] - 1; squared += g * g; }
    for (int k = 0; k < e->degree[b]; k++) if (e->near[b][k] != a) { int g = e->cn[a].at[e->near[b][k]] - 1; squared += g * g; }
    if (e->triangles) squared += 2 * e->four[a].at[b];
    return all_on - (squared + 3 * s) / 2 + s * (s - 1) / 2;
}

static void lost_prices(Sheet *e, int set) {
    Price w = e->price[set];
    for (int j = 0; j < e->m; j++) {
        int a = e->c[j], b = e->d[j], t = e->triangle[j], loss = w.triangle * t + w.square * e->square[j];
        if (t && w.four) loss += w.four * e->four[a].at[b];
        if (t && w.triangle_pair) loss += w.triangle_pair * (t * (t - 1) / 2 + e->beside_triangles[a].at[b] - 2 * t);
        if (w.square_pair) loss += w.square_pair * square_loss(e, j);
        e->price_loss[set][j] = loss;
    }
}

static inline __attribute__((always_inline)) void link_prices(Sheet *e, int set, int j, int o, const Price w) {
    int p = o ? e->d[j] : e->c[j], q = o ? e->c[j] : e->d[j], t = e->triangle[j], s = e->square[j];
    __m512i sum[WIDE];
    const int16_t *cn_p = e->cn[p].at, *cn_q = e->cn[q].at;
    if (w.square_pair) {
        for (int i = 0; i < WIDE; i++) sum[i] = sub(_mm512_setzero_si512(), add(at(e->beside_squares[q].at, i), mul(at(cn_q, i), add(at(e->walk[p].at, i), all(s)))));
        for (int k = 0; k < e->degree[q]; k++) {
            int v = e->near[q][k], many = 2 - cn_p[v];
            if (v != p && many) for (int i = 0; i < WIDE; i++) sum[i] = _mm512_mask_add_epi16(sum[i], linked_to(e, v, i), sum[i], all(many));
        }
        for (int k = 0; k < e->degree[p]; k++) {
            int u = e->near[p][k], many = cn_q[u] - 1;
            if (u != q && many) for (int i = 0; i < WIDE; i++) sum[i] = sub(sum[i], mul(at(e->cn[u].at, i), all(many)));
        }
        if (e->triangles) {
            Row *less = &e->leaning_to[0];
            for (int i = 0; i < WIDE; i++) put(less->at, i, _mm512_setzero_si512());
            for (int k = 0; k < e->degree[q]; k++) {
                int v = e->near[q][k], many = 0;
                if (v == p) continue;
                for (int l = 0; l < e->degree[p]; l++) {
                    int u = e->near[p][l];
                    if (u == q || !joined(e, u, v)) continue;
                    many += cn_p[u] + t;
                    if (joined(e, p, v)) for (int i = 0; i < WIDE; i++) sum[i] = sub(sum[i], add(at(e->ones[u].at, i), at(e->ones[q].at, i)));
                }
                less->at[v] = (int16_t)many;
            }
            for (int i = 0; i < WIDE; i++) sum[i] = sub(sum[i], at(less->at, i));
        }
        if (w.square_pair != 1) for (int i = 0; i < WIDE; i++) sum[i] = mul(sum[i], all(w.square_pair));
    } else for (int i = 0; i < WIDE; i++) sum[i] = _mm512_setzero_si512();
    int loss = o ? 0 : e->price_loss[set][j];
    for (int i = 0; i < WIDE; i++) {
        __m512i one = sub(sub(sum[i], mul(at(cn_q, i), all(w.square))), all(loss)), when = all(-w.triangle);
        if (w.triangle_pair) when = add(when, mul(all(w.triangle_pair), sub(all(1 - t), add(at(cn_p, i), at(cn_q, i)))));
        sum[i] = _mm512_mask_add_epi16(one, linked_to(e, q, i), one, when);
    }
    if (t && (w.triangle_pair || w.four)) for (int k = 0; k < e->degree[p]; k++) {
        int y = e->near[p][k];
        if (joined(e, y, q)) for (int i = 0; i < WIDE; i++) {
            sum[i] = _mm512_mask_sub_epi16(sum[i], linked_to(e, y, i), sum[i], all(w.triangle_pair));
            sum[i] = _mm512_mask_sub_epi16(sum[i], linked_to(e, y, i) & linked_to(e, q, i), sum[i], all(w.four));
        }
    }
    for (int i = 0; i < WIDE; i++) {
        put(e->of_link[set][j][o].at, i, sum[i]);
        put(e->turned[j][o].at, i, add(sum[i], at(e->put_in[set][p].at, i)));
    }
}

static inline void turn(__m512i r[32]) {
    __m512i s[32];
    for (int i = 0; i < 32; i += 2) { s[i] = _mm512_unpacklo_epi16(r[i], r[i + 1]); s[i + 1] = _mm512_unpackhi_epi16(r[i], r[i + 1]); }
    for (int i = 0; i < 32; i += 4) for (int k = 0; k < 2; k++) { r[i + 2 * k] = _mm512_unpacklo_epi32(s[i + k], s[i + k + 2]); r[i + 2 * k + 1] = _mm512_unpackhi_epi32(s[i + k], s[i + k + 2]); }
    for (int i = 0; i < 32; i += 8) for (int k = 0; k < 4; k++) { s[i + 2 * k] = _mm512_unpacklo_epi64(r[i + k], r[i + k + 4]); s[i + 2 * k + 1] = _mm512_unpackhi_epi64(r[i + k], r[i + k + 4]); }
    for (int i = 0; i < 32; i += 16) for (int k = 0; k < 8; k++) { r[i + k] = _mm512_shuffle_i32x4(s[i + k], s[i + k + 8], 0x88); r[i + k + 8] = _mm512_shuffle_i32x4(s[i + k], s[i + k + 8], 0xdd); }
    for (int k = 0; k < 16; k++) { s[k] = _mm512_shuffle_i32x4(r[k], r[k + 16], 0x88); s[k + 16] = _mm512_shuffle_i32x4(r[k], r[k + 16], 0xdd); }
    memcpy(r, s, sizeof s);
}

static void turned_round(Sheet *e, int set) {
    for (int j = e->m; j & 31; j++) for (int o = 0; o < 2; o++) for (int i = 0; i < WIDE; i++) put(e->turned[j][o].at, i, _mm512_setzero_si512());
    for (int o = 0; o < 2; o++) for (int v = 0; 32 * v < e->m; v++) for (int i = 0; 32 * i < e->n; i++) {
        __m512i r[32];
        for (int k = 0; k < 32; k++) r[k] = at(e->turned[32 * v + k][o].at, i);
        turn(r);
        for (int k = 0; k < 32; k++) put(e->across[set][o][32 * i + k].at, v, r[k]);
    }
}

static void marked(Sheet *e) {
    int blocks = (e->m + 31) / 32;
    for (int x = 0; x < e->n; x++) memset(e->at_from[x].at, 0, sizeof(uint32_t) * (size_t)blocks), memset(e->at_to[x].at, 0, sizeof(uint32_t) * (size_t)blocks);
    for (int j = 0; j < e->m; j++) {
        e->at_from[e->c[j]].at[j >> 5] |= 1u << (j & 31);
        e->at_to[e->d[j]].at[j >> 5] |= 1u << (j & 31);
    }
    for (int x = 0; x < e->n; x++) for (int v = 0; v < blocks; v += 16) {
        __m512i from = _mm512_load_si512(e->at_from[x].at + v), to = _mm512_load_si512(e->at_to[x].at + v);
        for (int k = 0; k < e->degree[x]; k++) {
            from = _mm512_or_si512(from, _mm512_load_si512(e->at_from[e->near[x][k]].at + v));
            to = _mm512_or_si512(to, _mm512_load_si512(e->at_to[e->near[x][k]].at + v));
        }
        _mm512_store_si512(e->shut_from[x].at + v, from);
        _mm512_store_si512(e->shut_to[x].at + v, to);
    }
}

static inline __m512i looked_up(const Row *r, const uint16_t *which) {
    __m512i w = _mm512_load_si512(which), found = _mm512_permutex2var_epi16(at(r->at, 0), w, at(r->at, 1));
#if WIDE > 2
    found = _mm512_mask_mov_epi16(found, _mm512_test_epi16_mask(w, all(64)), _mm512_permutex2var_epi16(at(r->at, 2), w, at(r->at, 3)));
#endif
#if WIDE > 4
    __m512i far_ = _mm512_permutex2var_epi16(at(r->at, 4), w, at(r->at, 5));
    far_ = _mm512_mask_mov_epi16(far_, _mm512_test_epi16_mask(w, all(64)), _mm512_permutex2var_epi16(at(r->at, 6), w, at(r->at, 7)));
    found = _mm512_mask_mov_epi16(found, _mm512_test_epi16_mask(w, all(128)), far_);
#endif
    return found;
}

static inline void onto(Sheet *e, int set, int c, int d, int value) {
    e->extra[set][c > d].at[e->link[c][d]] += (int16_t)value;
}

static void triangle_extras(Sheet *e, int set, int j, int each) {
    int a = e->c[j], b = e->d[j], t = e->triangle[j];
    for (int side = 0; side < 2; side++) {
        int x = side ? b : a;
        for (int k = 0; k < e->degree[x]; k++) {
            int y = e->near[x][k];
            for (int l = 0; l < e->degree[y]; l++) {
                int z = e->near[y][l], other = e->triangle[e->link[y][z]], value = t * other;
                if (!t && !other) continue;
                if (z == a || z == b || y == a || y == b) continue;
                if (t) for (int i = 0; i < e->degree[a]; i++) if (joined(e, e->near[a][i], b)) value += e->cn[e->near[a][i]].at[z];
                if (other) for (int i = 0; i < e->degree[y]; i++) if (joined(e, e->near[y][i], z)) value += e->cn[e->near[y][i]].at[side ? a : b];
                if (side) onto(e, set, y, z, each * value);
                else onto(e, set, z, y, each * value);
            }
        }
    }
    if (t) for (int i = 0; i < e->degree[a]; i++) {
        int x = e->near[a][i];
        if (!joined(e, x, b)) continue;
        for (int k = 0; k < e->degree[x]; k++) {
            int y = e->near[x][k];
            for (int l = 0; l < e->degree[y]; l++) for (int o = 0; o < e->degree[y]; o++) if (joined(e, e->near[y][l], e->near[y][o])) onto(e, set, e->near[y][l], e->near[y][o], each);
        }
    }
}

static void extras(Sheet *e, int set, int j, int from) {
    Price w = e->price[set];
    int a = e->c[j], b = e->d[j], blocks = (e->m + 31) / 32;
    for (int o = 0; o < 2; o++) for (int v = from; v < blocks; v++) put(e->extra[set][o].at, v, _mm512_setzero_si512());
    if (!w.square_pair) {
        int each = 2 * (w.square + w.triangle_pair);
        if (each) for (int k = 0; k < e->degree[a]; k++) for (int l = 0; l < e->degree[b]; l++) {
            int d = e->near[a][k], c = e->near[b][l];
            if (d != b && c != a && joined(e, c, d)) onto(e, set, c, d, each);
        }
        return;
    }
    for (int v = from; v < blocks; v++) put(e->shared.at, v, _mm512_setzero_si512());
    for (int q = e->square_from[j]; q < e->square_from[j + 1]; q++) {
        Square one = e->squares[q];
        const int16_t *x = e->both[one.on[0]].at, *y = e->both[one.on[1]].at, *z = e->both[one.on[2]].at;
        for (int v = from; v < blocks; v++) put(e->shared.at, v, add(add(at(e->shared.at, v), at(x, v)), add(at(y, v), at(z, v))));
        int c = one.v, d = one.u;
        for (int k = 0; k < e->degree[c]; k++) for (int l = 0; l < e->degree[d]; l++) if (joined(e, e->near[c][k], e->near[d][l])) onto(e, set, e->near[c][k], e->near[d][l], w.square_pair);
        int bc = e->link[b][c], ad = e->link[a][d], cd = e->link[c][d];
        int part = e->square[j] + e->square[cd] + e->walk[a].at[c] + e->walk[b].at[d] + 2 * (e->square[bc] + e->square[ad]) + 4 * (e->triangle[j] + e->triangle[cd] - e->cn[a].at[c] - e->cn[b].at[d] + 2);
        onto(e, set, c, d, 2 * (w.square + w.triangle_pair) + w.square_pair * part);
    }
    if (e->triangles) triangle_extras(e, set, j, w.square_pair);
}

static double value_of(const Sheet *e, int id) { return id < WHOLE_IDS ? (id - MIDDLE) * e->unit : e->value[id - WHOLE_IDS]; }

static double taken_of(Sheet *e, int id) {
    if (e->taken[id] != e->taken[id]) e->taken[id] = lost(&e->law, value_of(e, id));
    return e->taken[id];
}

static double chance_of(Sheet *e, int way, double x, double beside_it, double *near) {
    double plain = x < 1 ? x : 1;
    *near = 0;
    if (way == SWAPS) return x < LEAST ? 0 : e->now.swap * plain;
    double r = e->law.cold ? x : (way == DELETES ? e->now.down : e->now.up) * x;
    if (r < LEAST && x < LEAST) return 0;
    *near = e->now.near * beside_it * plain;
    return (way == DELETES ? e->now.del : e->now.add) * (r < 1 ? r : 1) + *near;
}

static __m128i split_of(whole w) { return _mm_set_epi64x((long long)(w >> LOW_BITS), (long long)(w & ((1ull << LOW_BITS) - 1))); }
static whole joined_up(__m128i s) { return ((whole)(uint64_t)_mm_extract_epi64(s, 1) << LOW_BITS) + (uint64_t)_mm_extract_epi64(s, 0); }

static inline __m128i weight_of(Sheet *e, int way, int id) {
    Weight *w = e->weight[way] + id;
    if (__builtin_expect(w->of != e->now_at, 0)) {
        double near;
        w->split = split_of((whole)(chance_of(e, way, taken_of(e, id), 0, &near) * ONE));
        w->of = e->now_at;
    }
    return w->split;
}

static double beside_pair(const Sheet *e, int a, int b) {
    uint64_t found = 0;
    for (int i = 0; i < e->degree[a]; i++) {
        int u = e->near[a][i];
        if (joined(e, u, b)) found += (uint64_t)(0x1p56 * 2.0 / ((double)e->degree[u] * (e->degree[u] - 1)));
    }
    return (double)found / 0x1p56;
}

static __m128i toggle_weight(Sheet *e, int a, int b, int id, double *near) {
    int way = joined(e, a, b) ? DELETES : ADDS;
    *near = 0;
    if (!(e->law.locality > 0)) return weight_of(e, way, id);
    return split_of((whole)(chance_of(e, way, taken_of(e, id), beside_pair(e, a, b), near) * ONE));
}

static void room_for_ids(Sheet *e, int most) {
    int before = e->id_room;
    if (most <= before) return;
    while (e->id_room < most) e->id_room = e->id_room ? 2 * e->id_room : 2 * WHOLE_IDS;
    e->value = realloc(e->value, sizeof(double) * (size_t)(e->id_room - WHOLE_IDS));
    e->taken = realloc(e->taken, sizeof(double) * (size_t)e->id_room);
    for (int i = before; i < e->id_room; i++) e->taken[i] = NAN;
    for (int way = 0; way < WAYS; way++) {
        Weight *more = aligned_alloc(64, sizeof(Weight) * (size_t)e->id_room);
        if (before) memcpy(more, e->weight[way], sizeof(Weight) * (size_t)before);
        for (int i = before; i < e->id_room; i++) more[i].of = 0;
        free(e->weight[way]);
        e->weight[way] = more;
    }
    e->id_mask = 4 * e->id_room - 1;
    free(e->id_at);
    e->id_at = calloc((size_t)e->id_mask + 1, sizeof(int));
    for (int i = WHOLE_IDS; i < e->ids; i++) {
        uint64_t word;
        memcpy(&word, e->value + i - WHOLE_IDS, 8);
        int h = (int)(mixed(word) & (uint64_t)e->id_mask);
        while (e->id_at[h]) h = (h + 1) & e->id_mask;
        e->id_at[h] = i;
    }
}

static int id_of(Sheet *e, double value) {
    if (e->whole_weights) {
        double at_ = value / e->unit;
        if (fabs(at_) < MIDDLE && at_ == floor(at_)) return (int)at_ + MIDDLE;
    }
    uint64_t word;
    value += 0.0;
    memcpy(&word, &value, 8);
    int h = (int)(mixed(word) & (uint64_t)e->id_mask);
    for (; e->id_at[h]; h = (h + 1) & e->id_mask) if (e->value[e->id_at[h] - WHOLE_IDS] == value) return e->id_at[h];
    if (e->ids == e->id_room) {
        room_for_ids(e, e->ids + 1);
        return id_of(e, value);
    }
    e->value[e->ids - WHOLE_IDS] = value;
    e->id_at[h] = e->ids;
    return e->ids++;
}

static void room_in(Sheet *e, Held *h, long more) {
    if (h->count + more <= h->room) return;
    long before = h->room;
    h->room = 2 * h->room + more + 1024;
    h->who = realloc(h->who, sizeof *h->who * (size_t)(h->room + 64));
    h->what = realloc(h->what, sizeof *h->what * (size_t)(h->room + 64));
    h->in = realloc(h->in, (size_t)(h->room + 64));
    e->bytes += 9 * (h->room - before);
}

static inline void hold_one(Held *h, uint32_t who, int what) {
    h->who[h->count] = who;
    h->what[h->count++] = what;
}

static void hold_toggle(Sheet *e, Held *h, int a, int b, int id) {
    double near;
    __m128i w = toggle_weight(e, a, b, id, &near);
    if (!_mm_testz_si128(w, w)) hold_one(h, (uint32_t)(a << 8 | b), id);
}

static int farthest_step(const Sheet *e, double least) {
    double most = e->law.cold ? 0 : floor(-log(least) / e->law.beta / e->unit) + 2;
    int found = most > MIDDLE - 1 ? MIDDLE - 1 : (int)most;
    while (found > -MIDDLE && lost(&e->law, found * e->unit) <= least) found--;
    return found;
}

static int last_toggle(Sheet *e, int way) {
    int *held = e->last_toggle[way] + e->m;
    if (*held == INT32_MIN) *held = farthest_step(e, e->law.cold ? LEAST : LEAST / fmax(1, 4 * (way == DELETES ? e->now.down : e->now.up)) / 2);
    return *held;
}

static void whole_toggles(Sheet *e, Held *h) {
    int n = e->n, edge = (int)(e->law.coupling[EDGES] / e->unit), last_add = last_toggle(e, ADDS), last_del = last_toggle(e, DELETES);
    Row steps, one;
    for (int i = 0; i < NODES; i++) steps.at[i] = i < n ? e->step[e->degree[i]] : 0;
    for (int a = 0; a + 1 < n; a++) {
        for (int i = a / 32; i < WIDE; i++) put(one.at, i, add(add(at(e->put_in[0][a].at, i), at(steps.at, i)), all(steps.at[a] + edge)));
        for (int j = e->first[a]; j < e->first[a + 1]; j++) one.at[e->d[j]] = (int16_t)(-e->price_loss[0][j] - edge - e->step[e->degree[a] - 1] - e->step[e->degree[e->d[j]] - 1]);
        room_in(e, h, n);
        for (int i = a / 32; 32 * i < n; i++) {
            __mmask32 on = linked_to(e, a, i), wanted = n - 32 * i >= 32 ? ~0u : (1u << (n - 32 * i)) - 1;
            if (i == a / 32) wanted &= (uint32_t)(~1ull << (a & 31));
            uint32_t left = _mm512_mask_cmple_epi16_mask(wanted & ~on, at(one.at, i), all(last_add)) | _mm512_mask_cmple_epi16_mask(wanted & on, at(one.at, i), all(last_del));
            for (; left; left &= left - 1) {
                int b = 32 * i + __builtin_ctz(left);
                hold_toggle(e, h, a, b, one.at[b] + MIDDLE);
            }
        }
    }
}

static void other_toggles(Sheet *e, Held *h) {
    const Graph *g = &e->law;
    for (int a = 0; a + 1 < e->n; a++) {
        room_in(e, h, e->n);
        for (int b = a + 1; b < e->n; b++) {
            double part[TERMS] = {0};
            int on = joined(e, a, b), da = e->degree[a] - on, db = e->degree[b] - on, sign = on ? -1 : 1;
            part[EDGES] = sign;
            for (int set = 0; set < e->sets; set++) part[e->term[set]] = on ? -e->price_loss[set][e->link[a][b]] : e->put_in[set][a].at[b];
            double change = weighed(g, part, sign * (g->degree_change[da] + g->degree_change[db]), g->degree_size[da] + g->degree_size[db]), x = lost(g, change);
            if (x < LEAST && !((on ? e->now.down : e->now.up) * x >= LEAST)) continue;
            hold_toggle(e, h, a, b, id_of(e, change));
        }
    }
}

static inline uint32_t swap_name(int a, int b, int c, int d) { return (uint32_t)a << 24 | (uint32_t)b << 16 | (uint32_t)c << 8 | (uint32_t)d; }

static inline __attribute__((always_inline)) void swaps_held(Sheet *e, Held *h, const int sets, const int whole_weights, const int square_pairs) {
    int m = e->m, blocks = (m + 31) / 32;
    const Graph *g = &e->law;
    float limit = 0, slack = 0;
    __m512 coupling[SETS];
    if (!whole_weights) {
        double most = highest(g, LEAST), size = 1;
        for (int set = 0; set < sets; set++) {
            coupling[set] = _mm512_set1_ps((float)g->coupling[e->term[set]]);
            size += FARTHEST * fabs(g->coupling[e->term[set]]);
        }
        slack = (float)(1e-6 * size + 1e-6 * fabs(most));
        limit = most > 1e30 ? 1e30f : (float)most + slack;
    }
    for (int j = 0; j < m; j++) {
        int a = e->c[j], b = e->d[j], begin = e->first[a + 1], from = begin / 32;
        if (begin >= m) break;
        for (int set = 0; set < sets; set++) extras(e, set, j, from);
        room_in(e, h, 2 * m);
        for (int v = from; v < blocks; v++) {
            uint32_t wanted = (v == from ? ~0u << (begin & 31) : ~0u) & (m - 32 * v >= 32 ? ~0u : (1u << (m - 32 * v)) - 1);
            uint32_t open_[2] = {wanted & ~(e->shut_from[a].at[v] | e->shut_to[b].at[v]), wanted & ~(e->shut_to[a].at[v] | e->shut_from[b].at[v])};
            if (!(open_[0] | open_[1])) continue;
            __m512i p[SETS][2];
            for (int set = 0; set < sets; set++) {
                const Row *ab = &e->of_link[set][j][0], *ba = &e->of_link[set][j][1];
                p[set][0] = add(add(at(e->across[set][0][a].at, v), at(e->across[set][1][b].at, v)), add(looked_up(ab, e->from + 32 * v), looked_up(ba, e->to + 32 * v)));
                p[set][1] = add(add(at(e->across[set][1][a].at, v), at(e->across[set][0][b].at, v)), add(looked_up(ab, e->to + 32 * v), looked_up(ba, e->from + 32 * v)));
                for (int o = 0; o < 2; o++) p[set][o] = add(p[set][o], at(e->extra[set][o].at, v));
                if (square_pairs && e->price[set].square_pair) {
                    __m512i each = all(e->price[set].square_pair), first = mul(at(e->cn_from[b].at, v), at(e->cn_to[a].at, v)), second = mul(at(e->cn_to[b].at, v), at(e->cn_from[a].at, v)), shared = at(e->shared.at, v);
                    p[set][0] = add(p[set][0], mul(each, add(shared, add(first, first))));
                    p[set][1] = add(p[set][1], mul(each, add(shared, add(second, second))));
                }
            }
            for (int o = 0; o < 2; o++) {
                int16_t told[SETS][32] __attribute__((aligned(64)));
                uint32_t left;
                if (whole_weights) left = _mm512_mask_cmple_epi16_mask(open_[o], p[0][o], all(e->last_swap));
                else {
                    __m512 low = _mm512_setzero_ps(), high = low;
                    for (int set = 0; set < sets; set++) {
                        low = _mm512_add_ps(low, _mm512_mul_ps(coupling[set], _mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(_mm512_castsi512_si256(p[set][o])))));
                        high = _mm512_add_ps(high, _mm512_mul_ps(coupling[set], _mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(_mm512_extracti64x4_epi64(p[set][o], 1)))));
                    }
                    left = ((uint32_t)_mm512_cmp_ps_mask(low, _mm512_set1_ps(limit), _CMP_LE_OQ) | (uint32_t)_mm512_cmp_ps_mask(high, _mm512_set1_ps(limit), _CMP_LE_OQ) << 16) & open_[o];
                }
                if (!left) continue;
                for (int set = 0; set < sets; set++) _mm512_store_si512(told[set], p[set][o]);
                for (; left; left &= left - 1) {
                    int k = __builtin_ctz(left), c = e->c[32 * v + k], d = e->d[32 * v + k], id;
                    if (whole_weights) id = told[0][k] + MIDDLE;
                    else {
                        double part[TERMS] = {0};
                        for (int set = 0; set < sets; set++) part[e->term[set]] = told[set][k];
                        double change = weighed(g, part, 0, 0);
                        if (lost(g, change) <= LEAST) continue;
                        id = id_of(e, change);
                    }
                    hold_one(h, o ? swap_name(a, b, d, c) : swap_name(a, b, c, d), id);
                }
            }
        }
    }
}

static void bucketed(Sheet *e, Held *h) {
    __m128i sum[BUCKETS];
    memset(sum, 0, sizeof sum);
    double near;
    for (long i = 0; i < h->toggles; i++) {
        int a = (int)(h->who[i] >> 8), b = (int)(h->who[i] & 255);
        h->in[i] = e->toggle_in[a][b];
        sum[h->in[i]] = _mm_add_epi64(sum[h->in[i]], toggle_weight(e, a, b, h->what[i], &near));
    }
    __m512i by = _mm512_set1_epi64((long long)0x9E3779B97F4A7C15ull), top = _mm512_set1_epi64((long long)(1ull << 63));
    for (long i = h->toggles; i < h->count; i += 8) {
        __m512i name = _mm512_or_si512(top, _mm512_cvtepu8_epi16(_mm256_loadu_si256((const __m256i *)(h->who + i))));
        _mm_storel_epi64((__m128i *)(h->in + i), _mm512_cvtepi64_epi8(_mm512_srli_epi64(_mm512_mullo_epi64(name, by), 56)));
    }
    for (long i = h->toggles; i < h->count; i++) sum[h->in[i]] = _mm_add_epi64(sum[h->in[i]], weight_of(e, SWAPS, h->what[i]));
    for (int i = 0; i < BUCKETS; i++) h->bucket[i] = joined_up(sum[i]);
}

static Graph *quiet_afresh(const Sheet *e) {
    const Graph *w = &e->law;
    int m = 0, (*listed)[2] = malloc(sizeof(int[2]) * (size_t)(e->m + 1));
    for (int a = 0; a < e->n; a++) for (int b = a + 1; b < e->n; b++) if (joined(e, a, b)) { listed[m][0] = a; listed[m++][1] = b; }
    double mix[3] = {w->add, w->del, w->swap};
    Graph *g = opened(e->n, m, listed[0], w->coupling, w->degree_change, w->degree_size, w->beta, w->cold, mix, w->locality, 1);
    free(listed);
    return g;
}

static int quiet_followed(Sheet *e, Graph *g) {
    int pair[MOST_FOLLOWED][2], count = 0;
    for (int a = 0; a < e->n; a++) for (int b = a + 1; b < e->n; b++) if (joined(e, a, b) != has(g, a, b)) {
        if (count == MOST_FOLLOWED) return 0;
        pair[count][0] = a;
        pair[count++][1] = b;
    }
    memset(g->hit, 0, (size_t)g->n);
    for (int i = 0; i < count; i++) touch(g, pair[i][0], pair[i][1]);
    for (int i = 0; i < count; i++) {
        int a = pair[i][0], b = pair[i][1], j = has(g, a, b) ? find(g, a, b) : -1;
        commit(g, a, b);
        if (j < 0) {
            g->edge[g->m][0] = a;
            g->edge[g->m++][1] = b;
            continue;
        }
        g->m--;
        g->edge[j][0] = g->edge[g->m][0];
        g->edge[j][1] = g->edge[g->m][1];
        memcpy(g->loss[j], g->loss[g->m], sizeof g->loss[j]);
        g->drop[j] = g->drop[g->m];
        g->alike[j] = g->alike[g->m];
    }
    for (int i = 0; i < count; i++) touch(g, pair[i][0], pair[i][1]);
    return 1;
}

static void taken_over(Sheet *e, Held *h, const Graph *g) {
    for (int pass = 0; pass < 2; pass++) {
        for (long i = 0; i < g->count; i++) {
            const Move *v = g->moves + i;
            if (v->chance <= 0 || (v->kind == SWAP) != pass) continue;
            room_in(e, h, 1);
            uint64_t name = v->name;
            int id = id_of(e, v->change);
            if (pass) hold_one(h, swap_name((int)(name >> 48 & 255), (int)(name >> 32 & 255), (int)(name >> 16 & 255), (int)(name & 255)), id);
            else hold_one(h, (uint32_t)((name >> 16) << 8 | (name & 255)), id);
        }
        if (!pass) h->toggles = h->count;
    }
}

static int by_quiet(Sheet *e, Held *h, Heed *heed) {
    int followed = e->dense && quiet_followed(e, e->dense);
    if (!followed) {
        if (e->dense) closed(e->dense);
        e->dense = quiet_afresh(e);
    }
    e->handed++;
    if (rebuild(e->dense, !followed || most_kept(e->dense) < e->dense->least, heed)) {
        closed(e->dense);
        e->dense = 0;
        return 0;
    }
    taken_over(e, h, e->dense);
    return 1;
}

static int by_rows(Sheet *e, Held *h) {
    int square_pairs = 0, triangle_pairs = 0;
    for (int set = 0; set < e->sets; set++) {
        square_pairs |= e->price[set].square_pair != 0;
        triangle_pairs |= e->price[set].triangle_pair != 0 || e->price[set].four != 0;
    }
    if (!laid_out(e) || !counted(e, square_pairs, triangle_pairs)) return 0;
    for (int set = 0; set < e->sets; set++) if (!in_reach(e, e->price + set)) return 0;
    if (e->whole_weights) for (int x = 0; x < e->n; x++) if (e->step[e->degree[x]] == INT16_MIN || (e->degree[x] && e->step[e->degree[x] - 1] == INT16_MIN)) return 0;
    for (int set = 0; set < e->sets; set++) {
        put_in_prices(e, set);
        lost_prices(e, set);
    }
    if (e->whole_weights) whole_toggles(e, h);
    else other_toggles(e, h);
    h->toggles = h->count;
    if (!(e->now.swap > 0)) return 1;
    marked(e);
    for (int set = 0; set < e->sets; set++) {
        for (int j = 0; j < e->m; j++) for (int o = 0; o < 2; o++) link_prices(e, set, j, o, e->price[set]);
        turned_round(e, set);
    }
    if (e->whole_weights) {
        if (square_pairs) swaps_held(e, h, 1, 1, 1);
        else swaps_held(e, h, 1, 1, 0);
    } else swaps_held(e, h, e->sets, 0, 1);
    return 1;
}

static void let_slot_go(Sheet *e, Held *h) {
    e->bytes -= 9 * h->room;
    free(h->who); free(h->what); free(h->in);
    *h = (Held){0};
}

static void forget_all(Sheet *e) {
    for (int i = 0; i < e->kept; i++) let_slot_go(e, e->held + i);
    e->kept = 0;
    e->on = 0;
}

static int arrived(Sheet *e, Heed *heed) {
    if (e->now_at != e->m + 1) {
        e->law.m = e->m;
        e->now = shares(&e->law);
        e->now_at = e->m + 1;
    }
    for (int i = 0; i < e->kept; i++) if (e->held[i].name == e->name && e->held[i].m == e->m) {
        e->on = e->held + i;
        e->on->used = ++e->used;
        if (e->law.locality > 0) laid_out(e);
        return 1;
    }
    if (e->ids > MOST_IDS) {
        forget_all(e);
        e->ids = WHOLE_IDS;
        memset(e->id_at, 0, sizeof(int) * ((size_t)e->id_mask + 1));
        for (int i = WHOLE_IDS; i < e->id_room; i++) {
            e->taken[i] = NAN;
            for (int way = 0; way < WAYS; way++) e->weight[way][i].of = 0;
        }
    }
    int at_ = 0;
    if (e->kept < KEPT && e->bytes < HELD_BYTES) at_ = e->kept++;
    else for (int i = 1; i < e->kept; i++) if (e->held[i].used < e->held[at_].used) at_ = i;
    Held *h = e->held + at_;
    if (e->bytes >= HELD_BYTES) let_slot_go(e, h);
    h->name = e->name;
    h->m = e->m;
    h->used = ++e->used;
    h->toggles = h->count = 0;
    room_in(e, h, 64);
    if (!by_rows(e, h)) {
        h->toggles = h->count = 0;
        if (!by_quiet(e, h, heed)) {
            h->m = -1;
            return 0;
        }
        if (e->law.locality > 0) laid_out(e);
    }
    bucketed(e, h);
    e->weighed++;
    e->on = h;
    return 1;
}

static int fitted(Sheet *e) {
    Graph *g = &e->law;
    const double *c = g->coupling;
    for (int fine = 0; fine <= FINEST; fine++) {
        double each = ldexp(1, fine), largest = 0;
        int fits = 1;
        for (int t = 0; t < TERMS; t++) { fits &= c[t] * each == floor(c[t] * each); largest = fmax(largest, fabs(c[t] * each)); }
        for (int d = 0; d < g->n; d++) fits &= g->degree_change[d] * each == floor(g->degree_change[d] * each);
        if (!fits || largest > 4000) continue;
        e->unit = 1 / each;
        for (int d = 0; d < g->n; d++) {
            double step = g->degree_change[d] * each;
            e->step[d] = fabs(step) < 4000 ? (int16_t)step : INT16_MIN;
        }
        int k[TERMS];
        for (int t = 0; t < TERMS; t++) k[t] = (int)(c[t] * each);
        e->price[0] = (Price){k[TRIANGLES], k[SQUARES] + k[INDUCED_SQUARES], 3 * k[INDUCED_SQUARES], k[TRIANGLE_OVERLAP] - k[INDUCED_SQUARES], k[SQUARE_OVERLAP]};
        e->sets = 1;
        return 1;
    }
    static const Price alone[TERMS] = {[TRIANGLES] = {1, 0, 0, 0, 0}, [TRIANGLE_OVERLAP] = {0, 0, 0, 1, 0}, [SQUARES] = {0, 1, 0, 0, 0}, [SQUARE_OVERLAP] = {0, 0, 0, 0, 1}, [INDUCED_SQUARES] = {0, 1, 3, -1, 0}};
    e->unit = 1;
    for (int t = TRIANGLES; t <= INDUCED_SQUARES; t++) if (c[t]) {
        e->term[e->sets] = t;
        e->price[e->sets++] = alone[t];
    }
    return 0;
}

static void sheet_closed(Sheet *e) {
    if (!e) return;
    forget_all(e);
    if (e->dense) closed(e->dense);
    for (int way = 0; way < WAYS; way++) free(e->weight[way]);
    free(e->last_toggle[0]); free(e->last_toggle[1]); free(e->value); free(e->taken); free(e->id_at); free(e->law.degree_change); free(e->law.degree_size);
    free(e->room);
}

static Sheet *sheet_opened(int n, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, double locality) {
    char *room = calloc(1, sizeof(Sheet) + 64);
    Sheet *e = (Sheet *)(((uintptr_t)room + 63) & ~(uintptr_t)63);
    e->room = room;
    e->n = n;
    Graph *g = &e->law;
    g->n = n;
    g->beta = beta;
    g->cold = cold;
    g->add = mix[0];
    g->del = mix[1];
    g->swap = mix[2];
    g->locality = locality;
    memcpy(g->coupling, coupling, sizeof g->coupling);
    g->degree_change = malloc(sizeof(double) * (size_t)n);
    g->degree_size = malloc(sizeof(double) * (size_t)n);
    memcpy(g->degree_change, degree_change, sizeof(double) * (size_t)n);
    memcpy(g->degree_size, degree_size, sizeof(double) * (size_t)n);
    e->ids = WHOLE_IDS;
    room_for_ids(e, 2 * WHOLE_IDS);
    e->whole_weights = fitted(e);
    if (e->whole_weights) e->last_swap = farthest_step(e, LEAST);
    for (int way = 0; way < 2; way++) {
        e->last_toggle[way] = malloc(sizeof(int) * (size_t)(NODES * NODES));
        for (int i = 0; i < NODES * NODES; i++) e->last_toggle[way][i] = INT32_MIN;
    }
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) e->toggle_in[a][b] = (uint8_t)bucket_of((uint64_t)a << 16 | (uint64_t)b);
    return e;
}

static __thread Sheet *open_sheet;

static Sheet *set_up(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, double locality, Heed *heed) {
    Sheet *e = open_sheet;
    const Graph *g = e ? &e->law : 0;
    if (!e || e->n != n || g->beta != beta || g->cold != cold || g->locality != locality || g->add != mix[0] || g->del != mix[1] || g->swap != mix[2] || memcmp(g->coupling, coupling, sizeof g->coupling)
        || memcmp(g->degree_change, degree_change, sizeof(double) * (size_t)n) || memcmp(g->degree_size, degree_size, sizeof(double) * (size_t)n)) {
        sheet_closed(e);
        open_sheet = e = sheet_opened(n, coupling, degree_change, degree_size, beta, cold, mix, locality);
    }
    memset(e->row, 0, sizeof e->row);
    e->name = 0;
    for (int i = 0; i < m; i++) change_link(e, edges[2 * i], edges[2 * i + 1]);
    e->m = m;
    return arrived(e, heed) ? e : 0;
}

void gsd_sheet_let_go(void) {
    sheet_closed(open_sheet);
    open_sheet = 0;
}

static double sheet_summed(const Sheet *e, whole *sum) {
    *sum = 0;
    for (int i = 0; i < BUCKETS; i++) *sum += e->on->bucket[i];
    return (double)*sum / ONE;
}

static Move sheet_picked(Sheet *e, whole sum, double u, double *near, double *left) {
    const Held *h = e->on;
    whole pick = sum * (whole)(u * 0x1p53) >> 53;
    unsigned in = 0;
    while (in < BUCKETS - 1 && pick >= h->bucket[in]) pick -= h->bucket[in++];
    Named few[256], *those = few;
    long count = 0, room = 256, i = 0;
    __m512i wanted = _mm512_set1_epi8((char)in);
    for (long from = 0; from < h->count; from += 64) for (uint64_t found = _mm512_cmpeq_epi8_mask(wanted, _mm512_loadu_si512(h->in + from)); found; found &= found - 1) {
        long at_ = from + __builtin_ctzll(found);
        if (at_ >= h->count) break;
        if (count == room) {
            Named *more = malloc(sizeof *more * (size_t)(room *= 2));
            memcpy(more, those, sizeof *those * (size_t)count);
            if (those != few) free(those);
            those = more;
        }
        those[count++] = (Named){(at_ < h->toggles ? 0 : 1ull << 32) | h->who[at_], at_};
    }
    qsort(those, (size_t)count, sizeof *those, by_name);
    for (;; i++) {
        long at_ = those[i].at;
        uint32_t who = h->who[at_];
        whole w = joined_up(at_ < h->toggles ? toggle_weight(e, (int)(who >> 8), (int)(who & 255), h->what[at_], near) : weight_of(e, SWAPS, h->what[at_]));
        if (pick < w || i == count - 1) break;
        pick -= w;
    }
    long at_ = those[i].at;
    uint32_t who = h->who[at_];
    Move found = {.kind = at_ < h->toggles ? TOGGLE : SWAP, .change = value_of(e, h->what[at_])};
    *near = 0;
    if (found.kind == SWAP) { found.a = (int)(who >> 24); found.b = (int)(who >> 16 & 255); found.c = (int)(who >> 8 & 255); found.d = (int)(who & 255); }
    else {
        found.a = (int)(who >> 8);
        found.b = (int)(who & 255);
        toggle_weight(e, found.a, found.b, h->what[at_], near);
    }
    if (those != few) free(those);
    *left = (double)pick / ONE;
    return found;
}

static int same_as_quiet(Sheet *e) {
    Held whole_again = {0};
    Graph *g = quiet_afresh(e);
    rebuild(g, 1, 0);
    taken_over(e, &whole_again, g);
    closed(g);
    bucketed(e, &whole_again);
    int same = whole_again.count == e->on->count && whole_again.toggles == e->on->toggles && !memcmp(whole_again.bucket, e->on->bucket, sizeof whole_again.bucket);
    let_slot_go(e, &whole_again);
    return same;
}

void gsd_sheet_told(int64_t *weighed, int64_t *handed) {
    *weighed = open_sheet ? open_sheet->weighed : 0;
    *handed = open_sheet ? open_sheet->handed : 0;
}

long gsd_sheet_moves(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, double locality, long room, int *who, double *what) {
    Sheet *e = set_up(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, 0);
    const Held *h = e->on;
    double near;
    for (long i = 0; i < h->count && i < room; i++) {
        uint32_t name = h->who[i];
        int swap = i >= h->toggles, a = (int)(swap ? name >> 24 : name >> 8), b = (int)(swap ? name >> 16 & 255 : name & 255), given[5] = {swap, a, b, swap ? (int)(name >> 8 & 255) : 0, swap ? (int)(name & 255) : 0};
        memcpy(who + 5 * i, given, sizeof given);
        what[2 * i] = value_of(e, h->what[i]);
        what[2 * i + 1] = chance_of(e, swap ? SWAPS : joined(e, a, b) ? DELETES : ADDS, taken_of(e, h->what[i]), !swap && locality > 0 ? beside_pair(e, a, b) : 0, &near);
    }
    return h->count;
}

double gsd_sheet_chance(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, double locality, double enough, const char *stop_file) {
    Heed heed = {enough, 0, (double)clock() / CLOCKS_PER_SEC, stop_file, 0};
    Sheet *e = set_up(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, &heed);
    if (!e) return heed.stopped ? NAN : heed.told;
    whole sum;
    return sheet_summed(e, &sum);
}

int gsd_sheet_run(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix,
                  double locality, uint64_t key, int check, double target, int64_t most, int most_edges, double seconds, const char *stop_file, int marks, const double *mark, double *seen,
                  int *log_who, double *log_what, int *edges_out, int *m_out, double *at_out, double *energy_out, int64_t *events, double *chance_left, int64_t *kinds, int *ended) {
    Heed heed = {0, 0, (double)clock() / CLOCKS_PER_SEC, stop_file, 0};
    Sheet *e = set_up(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, &heed);
    if (!e) {
        *ended = ENDED_BY_STOP;
        *m_out = m;
        memcpy(edges_out, edges, sizeof(int[2]) * (size_t)m);
        return 0;
    }
    double last = *at_out, energy = 0, began = (double)clock() / CLOCKS_PER_SEC, polled = began, total = 0, near, left;
    int next = 0;
    int64_t done = 0;
    long weighed_before = e->weighed;
    whole sum;
    while (next < marks && mark[next] < last) next++;
    for (;;) {
        total = sheet_summed(e, &sum);
        double u[2];
        philox(key, (uint64_t)last, u);
        double wait = total > 0 ? floor(log(u[0]) / log1p(-(total < 1 ? total : 1 - 1e-16))) + 1 : INFINITY, to = last + wait;
        while (next < marks && mark[next] < to && mark[next] <= target) { seen[2 * next] = e->m; seen[2 * next + 1] = energy; next++; }
        *ended = e->m > most_edges ? ENDED_BY_CAP : total <= 0 ? ENDED_AT_REST : to > target ? ENDED_AT_TARGET : done >= most ? ENDED_BY_EVENTS : -1;
        if (*ended < 0 && (done & 15) == 0) {
            double now = (double)clock() / CLOCKS_PER_SEC;
            if (now - began > seconds) *ended = ENDED_BY_SECONDS;
            else if (stop_file && now - polled > POLL) {
                polled = now;
                if (access(stop_file, F_OK) == 0) *ended = ENDED_BY_STOP;
            }
        }
        if (*ended >= 0) break;
        last = to;
        Move v = sheet_picked(e, sum, u[1], &near, &left);
        energy += v.change;
        int kind = SWAPPED;
        if (v.kind == TOGGLE) {
            int linked = joined(e, v.a, v.b), close = left < near;
            kind = linked ? (close ? DELETED_NEAR : DELETED) : (close ? ADDED_NEAR : ADDED);
            change_link(e, v.a, v.b);
            e->m += linked ? -1 : 1;
        } else {
            change_link(e, v.a, v.b);
            change_link(e, v.c, v.d);
            change_link(e, v.a, v.c);
            change_link(e, v.b, v.d);
        }
        kinds[kind]++;
        if (log_who) {
            int given[5] = {kind, v.a, v.b, v.c, v.d};
            memcpy(log_who + 5 * done, given, sizeof given);
            log_what[2 * done] = last;
            log_what[2 * done + 1] = v.change;
        }
        done++;
        if (!arrived(e, &heed)) { *ended = ENDED_BY_STOP; break; }
        if (check && !same_as_quiet(e)) { *ended = -2; break; }
    }
    *events = done;
    kinds[KINDS] = e->weighed - weighed_before;
    *chance_left = total;
    *at_out = last;
    *energy_out = energy;
    int count = 0;
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) if (joined(e, a, b)) { edges_out[2 * count] = a; edges_out[2 * count++ + 1] = b; }
    *m_out = count;
    if (*ended == -2 || heed.stopped) gsd_sheet_let_go();
    return 0;
}
