#include <immintrin.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define SLOTS 8
#define TWO_MOST 56
#define NEAR_MOST 512
#define INDUCED (-6)

typedef int32_t spot;
typedef struct { spot y; uint8_t cn, mask; int16_t vs; } Two;

typedef struct {
    int count;
    spot a, c[NEAR_MOST];
    int16_t p[NEAR_MOST], f[NEAR_MOST], r[NEAR_MOST][SLOTS];
} Ego;

typedef struct {
    int n, m, triangles;
    uint8_t *used, *two_count, (*back)[SLOTS], (*s)[SLOTS], (*t)[SLOTS], (*corner)[SLOTS][SLOTS];
    int16_t (*price)[SLOTS];
    spot (*nb)[SLOTS];
    Two (*two)[TWO_MOST];
    int16_t *cn_of, *vs_of, *vt_of;
    int32_t *at[2];

} World;

#define EACH(k, mask) for (unsigned k##_left = (mask), k; k##_left && (k = (unsigned)__builtin_ctz(k##_left), 1); k##_left &= k##_left - 1)

static inline int two(int x) { return x * (x - 1) / 2; }
static inline int slot_of(const World *w, spot a, spot b) { EACH(k, w->used[a]) if (w->nb[a][k] == b) return (int)k; return -1; }

static World *world_new(int n) {
    World *w = calloc(1, sizeof *w);
    w->n = n;
    size_t N = (size_t)n;
    w->used = calloc(N, 1); w->two_count = calloc(N, 1);
    w->back = calloc(N, SLOTS); w->s = calloc(N, SLOTS); w->t = calloc(N, SLOTS);
    w->corner = calloc(N, SLOTS * SLOTS);
    w->price = calloc(N, sizeof *w->price);
    w->nb = malloc(N * sizeof *w->nb);
    memset(w->nb, 0xff, N * sizeof *w->nb);
    w->two = calloc(N, sizeof *w->two);
    w->cn_of = calloc(N, 2); w->vs_of = calloc(N, 2); w->vt_of = calloc(N, 2);
    for (int i = 0; i < 2; i++) { w->at[i] = malloc(4 * N); memset(w->at[i], 0xff, 4 * N); }
    return w;
}

static void world_free(World *w) {
    free(w->used); free(w->two_count); free(w->back); free(w->s); free(w->t); free(w->corner); free(w->price); free(w->nb); free(w->two); free(w->cn_of); free(w->vs_of); free(w->vt_of); free(w->at[0]); free(w->at[1]); free(w);
}

static int link_on(World *w, spot a, spot b) {
    if (__builtin_popcount(w->used[a]) >= SLOTS - 1 || __builtin_popcount(w->used[b]) >= SLOTS - 1) return 0;
    int i = __builtin_ctz(~(unsigned)w->used[a]), j = __builtin_ctz(~(unsigned)w->used[b]);
    w->used[a] |= (uint8_t)(1 << i); w->used[b] |= (uint8_t)(1 << j);
    w->nb[a][i] = b; w->nb[b][j] = a;
    w->back[a][i] = (uint8_t)j; w->back[b][j] = (uint8_t)i;
    w->m++;
    return 1;
}

static void link_off(World *w, spot a, spot b) {
    int i = slot_of(w, a, b), j = w->back[a][i];
    w->used[a] &= (uint8_t)~(1 << i); w->used[b] &= (uint8_t)~(1 << j);
    w->nb[a][i] = -1; w->nb[b][j] = -1;
    w->m--;
}

static inline int common_of(const World *w, spot a, spot b) {
    int found = 0;
    EACH(k, w->used[a]) found += slot_of(w, b, w->nb[a][k]) >= 0;
    return found;
}

static void corners(World *w, spot x) {
    memset(w->corner[x], 0, SLOTS * SLOTS);
    EACH(k, w->used[x]) EACH(l, w->used[x]) if (l < k) w->corner[x][k][l] = w->corner[x][l][k] = (uint8_t)common_of(w, w->nb[x][k], w->nb[x][l]);
    EACH(k, w->used[x]) {
        int s = 0;
        EACH(l, w->used[x]) if (l != k) s += w->corner[x][k][l] - 1;
        w->s[x][k] = (uint8_t)s;
    }
}

static void triangles_on(World *w, spot x) { EACH(k, w->used[x]) w->t[x][k] = (uint8_t)common_of(w, x, w->nb[x][k]); }

static void two_away(World *w, spot x) {
    Two *l = w->two[x];
    int count = 0;
    EACH(k, w->used[x]) {
        spot z = w->nb[x][k];
        int here = w->s[x][k];
        EACH(q, w->used[z]) {
            spot y = w->nb[z][q];
            if (y == x) continue;
            int i = 0;
            while (i < count && l[i].y != y) i++;
            if (i == count) l[count++] = (Two){y, 0, 0, 0};
            l[i].cn++;
            l[i].mask |= (uint8_t)(1 << w->back[z][q]);
            l[i].vs = (int16_t)(l[i].vs + here + w->s[z][q]);
        }
    }
    w->two_count[x] = (uint8_t)count;
}

static int inner_links(const World *w, spot x, spot y) {
    int found = 0;
    spot both[SLOTS];
    int count = 0;
    EACH(k, w->used[x]) if (slot_of(w, y, w->nb[x][k]) >= 0) both[count++] = w->nb[x][k];
    for (int i = 0; i < count; i++) for (int j = 0; j < i; j++) found += slot_of(w, both[i], both[j]) >= 0;
    return found;
}

static int triangles_beside(const World *w, spot x, spot y) {
    int found = 0;
    EACH(k, w->used[x]) { int j = slot_of(w, y, w->nb[x][k]); if (j >= 0) found += w->t[x][k] + w->t[y][j]; }
    return found;
}

static int shared_by(const World *w, spot x, spot y, spot z) {
    int found = 0;
    EACH(k, w->used[x]) found += slot_of(w, y, w->nb[x][k]) >= 0 && slot_of(w, z, w->nb[x][k]) >= 0;
    return found;
}

static int price_of_removal(const World *w, spot a, int k) {
    spot b = w->nb[a][k];
    int j = w->back[a][k], s = w->s[a][k], t = w->t[a][k], all = 0, squared = s;
    EACH(i, w->used[a]) if ((int)i != k) {
        int g = w->corner[a][k][i] - 1;
        spot u = w->nb[a][i];
        squared += g * g;
        all += g * w->s[a][i];
        if (g) EACH(q, w->used[u]) if (w->nb[u][q] != a && slot_of(w, b, w->nb[u][q]) >= 0) all += w->s[u][q];
    }
    EACH(i, w->used[b]) if ((int)i != j) {
        int g = w->corner[b][j][i] - 1;
        squared += g * g;
        all += g * w->s[b][i];
    }
    int loss = INDUCED * s;
    if (t) {
        int k4 = inner_links(w, a, b);
        squared += 2 * k4;
        loss += 3 * INDUCED * k4 - INDUCED * (two(t) + triangles_beside(w, a, b) - 2 * t);
    }
    return -(loss + all - (squared + 3 * s) / 2 + two(s));
}

static void ego_of(World *w, spot a, Ego *e, int which) {
    int32_t *at = w->at[which];
    int16_t *cn = w->cn_of, *vs = w->vs_of;
    const Two *l = w->two[a];
    int many = w->two_count[a], count = 0;
    int16_t own_two[NEAR_MOST], z1[NEAR_MOST][SLOTS];
    uint8_t own_mask[NEAR_MOST];
    e->a = a;
    at[a] = -2;
    EACH(k, w->used[a]) at[w->nb[a][k]] = -2;
    for (int i = 0; i < many; i++) {
        cn[l[i].y] = l[i].cn;
        vs[l[i].y] = l[i].vs;
        if (at[l[i].y] == -1) { at[l[i].y] = count; own_two[count] = 0; own_mask[count] = l[i].mask; memset(z1[count], 0, sizeof z1[count]); e->c[count++] = l[i].y; }
    }
    for (int i = 0; i < many; i++) EACH(k, w->used[l[i].y]) {
        spot c = w->nb[l[i].y][k];
        if (at[c] == -1) { at[c] = count; own_two[count] = 0; own_mask[count] = 0; memset(z1[count], 0, sizeof z1[count]); e->c[count++] = c; }
    }
    e->count = count;
    EACH(k, w->used[a]) {
        spot v = w->nb[a][k];
        const Two *q = w->two[v];
        for (int i = 0; i < w->two_count[v]; i++) {
            int c = at[q[i].y];
            if (c < 0) continue;
            own_two[c] = (int16_t)(own_two[c] + two(q[i].cn));
            if (q[i].cn != 2) EACH(d, q[i].mask) z1[c][d] = (int16_t)(z1[c][d] + 2 - q[i].cn);
        }
    }
    for (int i = 0; i < count; i++) {
        spot c = e->c[i];
        int g[SLOTS] = {0}, v[SLOTS] = {0}, p = 0, sum = 0, here = cn[c];
        EACH(k, w->used[c]) {
            spot d = w->nb[c][k];
            g[k] = cn[d];
            v[k] = vs[d];
            p += g[k];
            sum += v[k] + w->s[c][k] * g[k] + two(g[k]);
        }
        int joined = INDUCED * (p - two(here)) + sum + own_two[i] + two(p);
        e->p[i] = (int16_t)p;
        e->f[i] = (int16_t)joined;
        EACH(k, w->used[c]) {
            int one = -INDUCED * g[k] - v[k] - g[k] * (w->s[c][k] + p) + z1[i][k];
            EACH(q, w->used[c]) if (q != k) one -= g[q] * (w->corner[c][q][k] - 1);
            if (own_mask[i] >> k & 1) one += -INDUCED * (1 - here);
            e->r[i][k] = (int16_t)(joined + one);
        }
    }
    if (w->triangles) for (int i = 0; i < count; i++) {
        spot c = e->c[i];
        int here = cn[c], more = 0;
        if (here) more = (3 * INDUCED + 1) * inner_links(w, a, c) - INDUCED * triangles_beside(w, a, c);
        e->f[i] = (int16_t)(e->f[i] + more);
        EACH(k, w->used[c]) {
            spot d = w->nb[c][k];
            int one = more, t = w->t[c][k], linked = own_mask[i] >> k & 1, three = t && here ? shared_by(w, c, d, a) : 0;
            if (linked) one += -INDUCED * -(t + w->t[d][slot_of(w, d, a)]) - 3 * INDUCED * three;
            one -= -INDUCED * three;
            if (t) EACH(x, w->used[c]) {
                spot y = w->nb[c][x];
                if (slot_of(w, d, y) < 0) continue;
                EACH(u, w->used[c]) if (w->nb[c][u] != d && slot_of(w, y, w->nb[c][u]) >= 0) one -= (slot_of(w, a, w->nb[c][u]) >= 0) + linked;
            }
            if (linked) {
                int many_ = 0;
                EACH(u, w->used[c]) if (w->nb[c][u] != d && slot_of(w, a, w->nb[c][u]) >= 0) many_ += w->t[c][u];
                one -= many_ + (here - 1) * t;
            }
            e->r[i][k] = (int16_t)(e->r[i][k] + one);
        }
    }
    for (int i = 0; i < many; i++) cn[l[i].y] = 0, vs[l[i].y] = 0;
}

static void ego_done(World *w, const Ego *e, int which) {
    int32_t *at = w->at[which];
    at[e->a] = -1;
    EACH(k, w->used[e->a]) at[w->nb[e->a][k]] = -1;
    for (int i = 0; i < e->count; i++) at[e->c[i]] = -1;
}

static void joining(const World *w, const Ego *e, const int32_t *at, int k, int16_t *u) {
    spot a = e->a, b = w->nb[a][k];
    int j = w->back[a][k], s = w->s[a][k], t = w->t[a][k];
    memset(u, 0, 2 * (size_t)e->count);
    const Two *l = w->two[b];
    for (int i = 0; i < w->two_count[b]; i++) {
        int c = at[l[i].y];
        if (c >= 0) u[c] = (int16_t)(u[c] - INDUCED * l[i].cn - l[i].vs - l[i].cn * (s + e->p[c]));
    }
    EACH(q, w->used[b]) if ((int)q != j) {
        spot v = w->nb[b][q];
        int c = at[v], many = 2 - w->corner[b][j][q];
        if (c >= 0) u[c] = (int16_t)(u[c] - INDUCED * (1 - w->corner[b][j][q]));
        if (many) EACH(x, w->used[v]) { c = at[w->nb[v][x]]; if (c >= 0) u[c] = (int16_t)(u[c] + many); }
    }
    EACH(q, w->used[a]) if ((int)q != k) {
        int g = w->corner[a][k][q] - 1;
        if (!g) continue;
        const Two *f = w->two[w->nb[a][q]];
        for (int i = 0; i < w->two_count[w->nb[a][q]]; i++) { int c = at[f[i].y]; if (c >= 0) u[c] = (int16_t)(u[c] - g * f[i].cn); }
    }
    if (!w->triangles) return;
    EACH(q, w->used[b]) if ((int)q != j) {
        spot v = w->nb[b][q];
        int c = at[v];
        if (c < 0) continue;
        int three = t ? shared_by(w, a, b, v) : 0, many = 0;
        u[c] = (int16_t)(u[c] + INDUCED * (t + w->t[b][q]) - 3 * INDUCED * three);
        EACH(x, w->used[a]) if ((int)x != k && slot_of(w, v, w->nb[a][x]) >= 0) many += w->t[a][x];
        u[c] = (int16_t)(u[c] - many - (w->corner[b][j][q] - 1) * t);
    }
    if (t) EACH(x, w->used[a]) {
        spot y = w->nb[a][x];
        if (slot_of(w, b, y) < 0) continue;
        EACH(z, w->used[y]) { int c = at[w->nb[y][z]]; if (c >= 0) u[c] = (int16_t)(u[c] + INDUCED); }
        EACH(q, w->used[a]) if ((int)q != k && slot_of(w, y, w->nb[a][q]) >= 0) {
            spot v = w->nb[a][q];
            EACH(z, w->used[v]) { int c = at[w->nb[v][z]]; if (c >= 0) u[c]--; }
            EACH(z, w->used[b]) { int c = at[w->nb[b][z]]; if (c >= 0) u[c]--; }
        }
    }
}

static inline void beside_link(const World *w, const int32_t *at, int16_t (*x)[SLOTS], spot p, int k, int many) {
    int c = at[p], j = w->back[p][k];
    spot q = w->nb[p][k];
    if (c >= 0) x[c][k] = (int16_t)(x[c][k] + many);
    c = at[q];
    if (c >= 0) x[c][j] = (int16_t)(x[c][j] + many);
}

static void squares_beside(const World *w, const int32_t *at, int16_t (*x)[SLOTS], spot p, int k, int many) {
    spot q = w->nb[p][k];
    int j = w->back[p][k];
    EACH(i, w->used[p]) if ((int)i != k) {
        int g = w->corner[p][k][i] - 1;
        if (!g) continue;
        beside_link(w, at, x, p, (int)i, g * many);
        spot u = w->nb[p][i];
        EACH(f, w->used[u]) { spot v = w->nb[u][f]; if (v != p && slot_of(w, q, v) >= 0) beside_link(w, at, x, u, (int)f, many); }
    }
    EACH(i, w->used[q]) if ((int)i != j) { int g = w->corner[q][j][i] - 1; if (g) beside_link(w, at, x, q, (int)i, g * many); }
}

static void together(const World *w, const Ego *ea, const Ego *eb, int k, int16_t (*x)[SLOTS]) {
    const int32_t *at = w->at[0], *bt = w->at[1];
    spot a = ea->a, b = eb->a;
    int j = w->back[a][k];
    memset(x, 0, sizeof *x * (size_t)ea->count);
    if (w->s[a][k]) {
        EACH(i, w->used[a]) if ((int)i != k) {
            int g = w->corner[a][k][i] - 1;
            if (!g) continue;
            spot u = w->nb[a][i];
            squares_beside(w, at, x, a, (int)i, g);
            EACH(f, w->used[u]) {
                spot v = w->nb[u][f];
                int q = slot_of(w, b, v);
                if (v == a || q < 0) continue;
                squares_beside(w, at, x, u, (int)f, 1);
                EACH(z, w->used[v]) {
                    spot c = w->nb[v][z];
                    if (at[c] < 0) continue;
                    EACH(y, w->used[c]) if (slot_of(w, u, w->nb[c][y]) >= 0) x[at[c]][y]++;
                }
                int c = at[v], d = bt[u];
                if (c >= 0 && d >= 0) {
                    int y = w->back[u][f];
                    x[c][y] = (int16_t)(x[c][y] + w->s[a][k] + w->s[u][f] + ea->p[c] + eb->p[d] + 2 * (w->s[b][q] + w->s[a][i]) + 4 * (w->t[a][k] + w->t[u][f] - common_of(w, a, v) - common_of(w, b, u) + 2));
                }
            }
        }
        EACH(i, w->used[b]) if ((int)i != j) { int g = w->corner[b][j][i] - 1; if (g) squares_beside(w, at, x, b, (int)i, g); }
    }
    const Two *l = w->two[b], *f = w->two[a];
    int16_t *cn = w->cn_of;
    for (int i = 0; i < w->two_count[a]; i++) cn[f[i].y] = f[i].cn;
    for (int i = 0; i < w->two_count[b]; i++) {
        spot y = l[i].y;
        int c = at[y];
        if (c >= 0) EACH(z, w->used[y]) x[c][z] = (int16_t)(x[c][z] + 2 * l[i].cn * cn[w->nb[y][z]]);
    }
    for (int i = 0; i < w->two_count[a]; i++) cn[f[i].y] = 0;
    if (!w->triangles) return;
    int t = w->t[a][k];
    for (int i = 0; i < ea->count; i++) {
        spot c = ea->c[i];
        int bc = slot_of(w, b, c) >= 0;
        EACH(z, w->used[c]) {
            spot d = w->nb[c][z];
            int ad = slot_of(w, a, d) >= 0, o = w->t[c][z], more = 0;
            if (!t && !o) continue;
            more += (ad + bc) * t * o;
            if (t && (ad || bc)) EACH(q, w->used[a]) { spot y = w->nb[a][q]; if (slot_of(w, b, y) >= 0) more += ad * common_of(w, y, c) + bc * common_of(w, y, d); }
            if (o && (ad || bc)) EACH(q, w->used[c]) { spot y = w->nb[c][q]; if (slot_of(w, d, y) >= 0) more += ad * common_of(w, y, b) + bc * common_of(w, y, a); }
            if (t && o) EACH(q, w->used[a]) { spot y = w->nb[a][q]; if (slot_of(w, b, y) >= 0) more += shared_by(w, y, c, d); }
            x[i][z] = (int16_t)(x[i][z] + more);
        }
    }
}

typedef struct { spot c; uint8_t slot, off; int16_t part; } Partner;

static int row_of(World *w, spot a, int k, const Ego *ea, const Ego *eb, Partner *out) {
    const int32_t *at = w->at[0], *bt = w->at[1];
    spot b = eb->a;
    int j = w->back[a][k], count = 0;
    int16_t ua[NEAR_MOST], ub[NEAR_MOST], x[NEAR_MOST][SLOTS];
    joining(w, ea, at, k, ua);
    joining(w, eb, bt, j, ub);
    together(w, ea, eb, k, x);
    for (int i = 0; i < ea->count; i++) {
        spot c = ea->c[i];
        EACH(z, w->used[c]) {
            int d = bt[w->nb[c][z]];
            if (d == -2) out[count++] = (Partner){c, (uint8_t)z, 1, 0};
            else out[count++] = (Partner){c, (uint8_t)z, 0, (int16_t)(ea->r[i][z] + ua[i] + x[i][z] + (d >= 0 ? eb->r[d][w->back[c][z]] + ub[d] : 0))};
        }
    }
    for (int i = 0; i < eb->count; i++) {
        spot d = eb->c[i];
        EACH(z, w->used[d]) {
            spot c = w->nb[d][z];
            if (at[c] == -1) out[count++] = (Partner){c, w->back[d][z], 0, (int16_t)(eb->r[i][z] + ub[i])};
        }
    }
    EACH(z, w->used[a]) {
        spot c = w->nb[a][z];
        out[count++] = (Partner){a, (uint8_t)z, 1, 0};
        EACH(q, w->used[c]) out[count++] = (Partner){c, (uint8_t)q, 1, 0};
    }
    EACH(z, w->used[b]) {
        spot d = w->nb[b][z];
        if (at[d] == -1) out[count++] = (Partner){d, w->back[b][z], 1, 0};
        EACH(q, w->used[d]) if (at[w->nb[d][q]] == -1) out[count++] = (Partner){w->nb[d][q], w->back[d][q], 1, 0};
    }
    return count;
}

static void settle_all(World *w) {
    w->triangles = 0;
    for (spot x = 0; x < w->n; x++) { corners(w, x); triangles_on(w, x); }
    for (spot x = 0; x < w->n; x++) { two_away(w, x); EACH(k, w->used[x]) w->triangles += w->t[x][k]; }
    w->triangles /= 6;
    for (spot x = 0; x < w->n; x++) EACH(k, w->used[x]) w->price[x][k] = (int16_t)price_of_removal(w, x, (int)k);
}
