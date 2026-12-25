#include "quiet_moves.c"

enum { ENDED_AT_GOAL = ENDED_BY_STOP + 1 };

#if defined(__x86_64__) && defined(__GLIBC__)
#define WIDE __attribute__((target_clones("avx512f", "avx2", "default")))
#else
#define WIDE
#endif

typedef double lane __attribute__((vector_size(64)));
typedef struct { uint64_t key, count; double held; int holds; } Dice;
typedef struct { int to; long at; whole share, back; } Link;
typedef struct { uint64_t *row, *name; uint8_t *inside; Link *link; int links, room; whole total, out; double energy; long used; uint32_t code; } Stand;
typedef struct { Graph *g; Stand *stand; int held, most, words, start; long bytes, room, used, drawn_again; double *low, *up, *keep, *turn, *leave, *part, *tree, *visits, *arrive, *depart, *leaving, *share; uint64_t *arrived, *departed; Dice dice; } Trap;

static double uniform(Dice *d) {
    if (d->holds) { d->holds = 0; return d->held; }
    double u[2];
    philox(d->key, d->count++, u);
    d->held = u[1];
    d->holds = 1;
    return u[0];
}

static double normal(Dice *d) {
    double r = sqrt(-2 * log(uniform(d))), angle = 6.283185307179586477 * uniform(d);
    return r * cos(angle);
}

static double stirling_error(double n) {
    if (n <= 15) return lgamma(n + 1) - (n + 0.5) * log(n) + n - 0.918938533204672741780329736406;
    double q = n * n;
    return (1.0 / 12 - (1.0 / 360 - (1.0 / 1260 - (1.0 / 1680 - 1.0 / 1188 / q) / q) / q) / q) / n;
}

static double deviance(double x, double mean) {
    if (fabs(x - mean) < 0.1 * (x + mean)) {
        double v = (x - mean) / (x + mean), s = (x - mean) * v, e = 2 * x * v;
        v *= v;
        for (int j = 1; j < 1000; j++) {
            e *= v;
            double next = s + e / (2 * j + 1);
            if (next == s) return next;
            s = next;
        }
    }
    return x * log(x / mean) + mean - x;
}

static double log_poisson(double k, double mean) {
    if (k == 0) return -mean;
    return -stirling_error(k) - deviance(k, mean) - 0.5 * log(6.283185307179586477 * k);
}

static double log_binomial(double k, double n, double p) {
    if (k == 0) return n * log1p(-p);
    if (k == n) return n * log(p);
    return stirling_error(n) - stirling_error(k) - stirling_error(n - k) - deviance(k, n * p) - deviance(n - k, n * (1 - p)) + 0.5 * log(n / (6.283185307179586477 * k * (n - k)));
}

static double poisson(Dice *d, double mean) {
    if (mean <= 0) return 0;
    if (mean < 10) {
        for (;;) {
            double u = uniform(d), p = exp(-mean), k = 0;
            while (u > p && k < 200) { u -= p; p *= mean / ++k; }
            if (k < 200) return k;
        }
    }
    double root = sqrt(mean), b = 0.931 + 2.53 * root, a = -0.059 + 0.02483 * b, over = 1.1239 + 1.1328 / (b - 3.4), quick = 0.9277 - 3.6224 / (b - 2);
    for (;;) {
        double u = uniform(d) - 0.5, v = uniform(d), us = 0.5 - fabs(u), k = floor((2 * a / us + b) * u + mean + 0.43);
        if (us >= 0.07 && v <= quick) return k;
        if (k < 0 || (us < 0.013 && v > us)) continue;
        if (log(v * over / (a / (us * us) + b)) <= log_poisson(k, mean)) return k;
    }
}

static double binomial(Dice *d, double n, double p) {
    if (n <= 0 || p <= 0) return 0;
    if (p >= 1) return n;
    if (p > 0.5) return n - binomial(d, n, 1 - p);
    if (n * p < 10) {
        double ratio = p / (1 - p), top = (n + 1) * ratio, none = exp(n * log1p(-p));
        for (;;) {
            double u = uniform(d), q = none, k = 0;
            while (u > q && k < 200 && k <= n) { u -= q; k++; q *= top / k - ratio; }
            if (k < 200 && k <= n) return k;
        }
    }
    double spread = sqrt(n * p * (1 - p)), b = 1.15 + 2.53 * spread, a = -0.0873 + 0.0248 * b + 0.01 * p, middle = n * p + 0.5, quick = 0.92 - 4.2 / b, over = (2.83 + 5.1 / b) * spread;
    double top = log_binomial(floor((n + 1) * p), n, p);
    for (;;) {
        double u = uniform(d) - 0.5, v = uniform(d), us = 0.5 - fabs(u), k = floor((2 * a / us + b) * u + middle);
        if (us >= 0.07 && v <= quick) return k;
        if (k < 0 || k > n) continue;
        if (log(v * over / (a / (us * us) + b)) <= log_binomial(k, n, p) - top) return k;
    }
}

static double gamma_of(Dice *d, double shape) {
    double w = shape - 1.0 / 3, c = 1 / sqrt(9 * w);
    for (;;) {
        double x = normal(d), t = 1 + c * x;
        if (t <= 0) continue;
        t = t * t * t;
        if (log(uniform(d)) < 0.5 * x * x - deviance(w, w * t)) return w * t;
    }
}

static double misses(Dice *d, double hits, double hit, double miss) {
    if (hits <= 0 || miss <= 0) return 0;
    if (hits <= 6) {
        double found = 0, each = miss < 0.5 ? log(miss) : log1p(-hit);
        for (int i = 0; i < (int)hits; i++) found += floor(log(uniform(d)) / each);
        return found;
    }
    return poisson(d, gamma_of(d, hits) * miss / hit);
}

WIDE static double dot(const double *a, const double *b, int n) {
    lane sum[2] = {{0}, {0}}, x, y;
    int i = 0;
    for (; i + 16 <= n; i += 16) for (int k = 0; k < 2; k++) {
        memcpy(&x, a + i + 8 * k, sizeof x);
        memcpy(&y, b + i + 8 * k, sizeof y);
        sum[k] += x * y;
    }
    sum[0] += sum[1];
    double found = 0;
    for (int k = 0; k < 8; k++) found += sum[0][k];
    for (; i < n; i++) found += a[i] * b[i];
    return found;
}

WIDE static void times(double *to, const double *a, const double *b, int n) { for (int i = 0; i < n; i++) to[i] = a[i] * b[i]; }

static double *low_of(const Trap *t, int i) { return t->low + (size_t)i * t->most; }
static double *up_of(const Trap *t, int j) { return t->up + (size_t)j * t->most; }

static void put(Trap *t, int arrives, int m, int other, double count) {
    double *table = arrives ? t->arrive : t->depart;
    uint64_t *marks = arrives ? t->arrived : t->departed;
    table[(size_t)m * t->most + other] += count;
    marks[(size_t)m * t->words + (other >> 6)] |= 1ull << (other & 63);
}

static void via(Trap *t, int m, int from, int to, double count) {
    put(t, 1, m, from, count);
    if (to < 0) t->leaving[m] += count;
    else put(t, 0, m, to, count);
}

static void among(Trap *t, double count, int lo, int hi, int at, int from, int to) {
    while (count > 0 && lo < hi) {
        int middle = (lo + hi) / 2;
        double left = t->tree[2 * at], right = t->tree[2 * at + 1], here = right <= 0 ? count : left <= 0 ? 0 : binomial(&t->dice, count, left / (left + right));
        among(t, here, lo, middle, 2 * at, from, to);
        count -= here;
        lo = middle + 1;
        at = 2 * at + 1;
    }
    if (count > 0) via(t, lo, from, to, count);
}

static double summed_up(Trap *t, int lo, int hi, int at) {
    if (lo == hi) return t->tree[at] = t->part[lo];
    int middle = (lo + hi) / 2;
    double left = summed_up(t, lo, middle, 2 * at), right = summed_up(t, middle + 1, hi, 2 * at + 1);
    return t->tree[at] = left + right;
}

static double split(Trap *t, double count, int r, const double *a, const double *b, double direct, int from, int to) {
    if (count <= 0) return 0;
    if (r == 0) return count;
    times(t->part, a, b, r);
    if (count <= 4) {
        double all = direct, straight = 0;
        for (int m = 0; m < r; m++) all += t->part[m];
        for (int k = 0; k < (int)count; k++) {
            double u = uniform(&t->dice) * all - direct;
            int found = -1;
            if (u >= 0 || direct <= 0) for (int m = r - 1; m >= 0; m--) if (t->part[m] > 0) {
                found = m;
                if ((u -= t->part[m]) < 0) break;
            }
            if (found < 0) straight++;
            else via(t, found, from, to, 1);
        }
        return straight;
    }
    double through = summed_up(t, 0, r - 1, 1), straight = through <= 0 ? count : direct <= 0 ? 0 : binomial(&t->dice, count, direct / (direct + through));
    among(t, count - straight, 0, r - 1, 1, from, to);
    return straight;
}

static double part_of(whole share, whole total) { return (double)share / (double)total; }

static int joined_last(Trap *t, int r) {
    double *mine = low_of(t, r), *to_me = up_of(t, r);
    memset(mine, 0, sizeof(double) * (size_t)t->most);
    memset(to_me, 0, sizeof(double) * (size_t)t->most);
    Stand *s = t->stand + r;
    whole out = s->out;
    for (int k = 0; k < s->links; k++) {
        const Link *w = s->link + k;
        if (w->to < r) {
            mine[w->to] = part_of(w->share, s->total);
            to_me[w->to] = part_of(w->back, t->stand[w->to].total);
        } else if (w->to > r) out += w->share;
    }
    for (int m = 0; m < r; m++) mine[m] += dot(mine, up_of(t, m), m);
    for (int m = 0; m < r; m++) to_me[m] = (to_me[m] + dot(low_of(t, m), to_me, m)) / t->keep[m];
    t->turn[r] = dot(mine, to_me, r);
    for (int m = 0; m <= r; m++) {
        whole left = t->stand[m].out;
        if (m == r) left = out;
        else for (int k = 0; k < t->stand[m].links; k++) if (t->stand[m].link[k].to > r) left += t->stand[m].link[k].share;
        double leaves = part_of(left, t->stand[m].total) + dot(low_of(t, m), t->leave, m);
        if (m == r) t->keep[r] = leaves;
        t->leave[m] = m == r ? 1 : leaves / t->keep[m];
    }
    return t->keep[r] > 0;
}

static int beside_one(const Trap *t, int i, int r, Move *go, Move *back) {
    const Graph *g = t->g;
    int mi = g->seen[i].m, mr = g->seen[r].m, off[2][2], on[2][2], offs = 0, ons = 0;
    if (mi - mr > 1 || mr - mi > 1) return 0;
    const uint64_t *x = t->stand[i].row, *y = t->stand[r].row;
    for (int u = 0; u < g->n; u++) for (int w = 0; w < g->words; w++) {
        uint64_t apart = x[(size_t)u * g->words + w] ^ y[(size_t)u * g->words + w];
        for (; apart; apart &= apart - 1) {
            int v = 64 * w + __builtin_ctzll(apart);
            if (v < u) continue;
            int was = (int)(x[(size_t)u * g->words + w] >> (v & 63) & 1);
            if ((was ? offs : ons) == 2) return 0;
            int *at = was ? off[offs++] : on[ons++];
            at[0] = u;
            at[1] = v;
        }
    }
    if (offs + ons == 1) {
        int *at = offs ? off[0] : on[0];
        *go = *back = (Move){.a = at[0], .b = at[1], .kind = TOGGLE};
        return 1;
    }
    if (offs != 2 || ons != 2) return 0;
    int a = off[0][0], b = off[0][1], c = off[1][0], d = off[1][1];
    for (int f = 0; f < 2; f++, a = off[0][0], c = off[1][1], d = off[1][0]) {
        uint64_t one = pair_of(a, c), two = pair_of(b, d), p = pair_of(on[0][0], on[0][1]), q = pair_of(on[1][0], on[1][1]);
        if ((one == p && two == q) || (one == q && two == p)) {
            *go = (Move){.a = a, .b = b, .c = c, .d = d, .kind = SWAP};
            *back = (Move){.a = a, .b = c, .c = b, .d = d, .kind = SWAP};
            return 1;
        }
    }
    return 0;
}

static long place_in(const Trap *t, int i, const Move *move) {
    uint64_t name = name_of(move);
    const uint64_t *held = t->stand[i].name;
    long count = t->g->seen[i].count;
    for (long k = 0; k < count; k++) if (held[k] == name) return k;
    return -1;
}

static whole chance_at(const Trap *t, int i, long k) {
    double w = k < 0 ? 0 : t->g->seen[i].moves[k].chance;
    return w > 0 ? (whole)(w * ONE) : 0;
}

static void link_to(Trap *t, int i, int to, long at, whole share, whole back) {
    Stand *s = t->stand + i;
    if (s->links == s->room) s->link = realloc(s->link, sizeof *s->link * (size_t)(s->room = 2 * s->room + 8));
    s->link[s->links++] = (Link){to, at, share, back};
    if (share) {
        s->inside[at] = 1;
        s->out -= share;
    }
}

static long weight_of(const Graph *g) { return (long)(sizeof(Move) + sizeof(Touched) + 2 + 8) * (g->count + 1) + (long)(sizeof(int[2]) + sizeof(int) + sizeof(double[TERMS]) + sizeof(double)) * (g->m + 1) + 8l * g->n * g->words; }

static void hold_graph(Trap *t, double energy, whole total) {
    Graph *g = t->g;
    int at = t->held++;
    size_t moves = (size_t)g->count + 1, edges = (size_t)g->m + 1, rows = (size_t)g->n * g->words;
    Seen *held = g->seen + at;
    *held = (Seen){.name = g->name, .m = g->m, .summed_at = g->summed_at, .likened = g->likened, .count = g->count, .used = ++g->used, .least = g->least, .moves = malloc(sizeof(Move) * moves),
                   .touched = malloc(sizeof(Touched) * moves), .bucket_in = malloc(moves), .edge = malloc(sizeof(int[2]) * edges), .loss = malloc(sizeof(double[TERMS]) * edges), .drop = malloc(sizeof(double) * edges),
                   .alike = malloc(sizeof(int) * edges)};
    memcpy(held->moves, g->moves, sizeof(Move) * (size_t)g->count);
    memcpy(held->touched, g->touched, sizeof(Touched) * (size_t)g->count);
    memcpy(held->bucket_in, g->bucket_in, (size_t)g->count);
    memcpy(held->bucket, g->bucket, sizeof g->bucket);
    memcpy(held->alike, g->alike, sizeof(int) * (size_t)g->m);
    memcpy(held->edge, g->edge, sizeof(int[2]) * (size_t)g->m);
    memcpy(held->loss, g->loss, sizeof(double[TERMS]) * (size_t)g->m);
    memcpy(held->drop, g->drop, sizeof(double) * (size_t)g->m);
    g->kept = t->held;
    Stand *s = t->stand + at;
    *s = (Stand){.row = malloc(8 * rows), .name = malloc(8 * moves), .inside = calloc(moves, 1), .total = total, .out = total, .energy = energy, .used = ++t->used};
    memcpy(s->row, g->row, 8 * rows);
    for (long k = 0; k < g->count; k++) s->name[k] = g->moves[k].name;
    if (g->n <= 6) for (int a = 0, bit = 0; a < g->n; a++) for (int b = a + 1; b < g->n; b++, bit++) s->code |= (uint32_t)has(g, a, b) << bit;
    t->bytes += weight_of(g);
    Move go, back;
    for (int i = 0; i < at; i++) if (beside_one(t, i, at, &go, &back)) {
        long out = place_in(t, i, &go), home = place_in(t, at, &back);
        whole there = chance_at(t, i, out), here = chance_at(t, at, home);
        if (!there && !here) continue;
        link_to(t, i, at, out, there, here);
        link_to(t, at, i, home, here, there);
    }
}

static void let_go_of(Trap *t, int i) {
    Seen *held = t->g->seen + i;
    Stand *s = t->stand + i;
    free(held->moves); free(held->touched); free(held->bucket_in); free(held->alike); free(held->edge); free(held->loss); free(held->drop);
    free(s->row); free(s->name); free(s->inside); free(s->link);
}

static int later_used(const void *a, const void *b) {
    long x = (*(Stand *const *)a)->used, y = (*(Stand *const *)b)->used;
    return (x < y) - (x > y);
}

static int thinned(Trap *t, int most, long room) {
    Stand **order = malloc(sizeof *order * (size_t)t->held);
    int *place = malloc(sizeof(int) * (size_t)t->held), left = 0, whole_ = 1;
    for (int i = 0; i < t->held; i++) order[i] = t->stand + i;
    qsort(order, (size_t)t->held, sizeof *order, later_used);
    for (int i = 0; i < t->held; i++) place[i] = -1;
    long bytes = 0;
    for (int k = 0; k < t->held && k < most; k++) {
        int i = (int)(order[k] - t->stand);
        Graph like = *t->g;
        like.count = t->g->seen[i].count;
        like.m = t->g->seen[i].m;
        long more = weight_of(&like);
        if (bytes + more > room) break;
        bytes += more;
        place[i] = 0;
    }
    for (int i = 0; i < t->held; i++) if (!place[i]) place[i] = left++;
    for (int i = 0; i < t->held; i++) {
        if (place[i] < 0) { let_go_of(t, i); continue; }
        Stand *s = t->stand + i;
        int links = 0;
        for (int k = 0; k < s->links; k++) {
            Link w = s->link[k];
            if (place[w.to] < 0) {
                if (w.share) {
                    s->inside[w.at] = 0;
                    s->out += w.share;
                }
                continue;
            }
            w.to = place[w.to];
            s->link[links++] = w;
        }
        s->links = links;
        if (place[i] != i) {
            t->stand[place[i]] = *s;
            t->g->seen[place[i]] = t->g->seen[i];
        }
    }
    t->held = t->g->kept = left;
    t->bytes = bytes;
    free(order);
    free(place);
    for (int r = 0; r < left && whole_; r++) whole_ = joined_last(t, r);
    return whole_;
}

static int let_out(Trap *t, double *tries, double *gone) {
    int last = t->held - 1, from = -1;
    size_t most = (size_t)t->most;
    memset(t->leaving, 0, sizeof(double) * most);
    t->leaving[last] = 1;
    t->used++;
    for (int r = last; r >= 0; r--) {
        double *arrive = t->arrive + (size_t)r * most, *depart = t->depart + (size_t)r * most, came = r == last;
        uint64_t *arrived = t->arrived + (size_t)r * t->words, *departed = t->departed + (size_t)r * t->words;
        t->visits[r] = 0;
        for (int w = 0; w < t->words; w++) for (uint64_t left = arrived[w]; left; left &= left - 1) came += arrive[64 * w + __builtin_ctzll(left)];
        if (came <= 0) continue;
        const Stand *s = t->stand + r;
        double again = misses(&t->dice, came, t->keep[r], t->turn[r]);
        t->visits[r] = came + again;
        t->stand[r].used = t->used;
        for (int k = 0; k < s->links; k++) t->share[s->link[k].to] = k + 1;
        split(t, again, r, low_of(t, r), up_of(t, r), 0, r, r);
        for (int w = 0; w < t->words; w++) for (uint64_t left = arrived[w]; left; left &= left - 1) {
            int i = 64 * w + __builtin_ctzll(left), k = (int)t->share[i] - 1;
            split(t, arrive[i], r, low_of(t, i), up_of(t, r), k < 0 ? 0 : part_of(s->link[k].back, t->stand[i].total), i, r);
            arrive[i] = 0;
        }
        for (int w = 0; w < t->words; w++) for (uint64_t left = departed[w]; left; left &= left - 1) {
            int j = 64 * w + __builtin_ctzll(left), k = (int)t->share[j] - 1;
            split(t, depart[j], r, low_of(t, r), up_of(t, j), k < 0 ? 0 : part_of(s->link[k].share, s->total), r, j);
            depart[j] = 0;
        }
        if (t->leaving[r] > 0 && split(t, 1, r, low_of(t, r), t->leave, part_of(s->out, s->total), r, -1) > 0) from = r;
        memset(arrived, 0, 8 * (size_t)t->words);
        memset(departed, 0, 8 * (size_t)t->words);
        for (int k = 0; k < s->links; k++) t->share[s->link[k].to] = 0;
        double hit = (double)s->total / ONE;
        if (hit >= 1) hit = 1 - 1e-16;
        *tries += t->visits[r] + misses(&t->dice, t->visits[r], hit, 1 - hit);
        *gone += t->visits[r];
    }
    return from;
}

static int one_step(Trap *t, int at, double *tries) {
    const Stand *s = t->stand + at;
    double hit = (double)s->total / ONE;
    *tries += 1 + misses(&t->dice, 1, hit >= 1 ? 1 - 1e-16 : hit, 1 - hit);
    whole pick = s->total * (whole)(uniform(&t->dice) * 0x1p53) >> 53;
    for (int k = 0; k < s->links; k++) {
        if (pick < s->link[k].share) return s->link[k].to;
        pick -= s->link[k].share;
    }
    return -1;
}

static int stood_at(Trap *t, double last, double target, double *gone) {
    for (;; t->drawn_again++) {
        int at = t->held - 1;
        double tries = last, passed = 0;
        for (;;) {
            int to = one_step(t, at, &tries);
            if (tries > target) { *gone += passed; return at; }
            if (to < 0) break;
            at = to;
            passed++;
        }
    }
}

static void set_on(Trap *t, int i) {
    Graph *g = t->g;
    const uint64_t *to = t->stand[i].row;
    if (g->name == g->seen[i].name) return;
    for (int u = 0; u < g->n; u++) for (int w = 0; w < g->words; w++) for (uint64_t apart = g->row[(size_t)u * g->words + w] ^ to[(size_t)u * g->words + w]; apart; apart &= apart - 1) {
        int v = 64 * w + __builtin_ctzll(apart);
        if (u < v) commit(g, u, v);
    }
    g->m = g->seen[i].m;
    recalled(g);
}

static Move way_out(Trap *t, int i) {
    const Stand *s = t->stand + i;
    const Seen *held = t->g->seen + i;
    whole pick = s->out * (whole)(uniform(&t->dice) * 0x1p53) >> 53;
    long found = -1;
    for (long k = 0; k < held->count; k++) {
        if (s->inside[k] || held->moves[k].chance <= 0) continue;
        whole w = (whole)(held->moves[k].chance * ONE);
        found = k;
        if (pick < w) break;
        pick -= w;
    }
    return held->moves[found];
}

static void changed(Graph *g, const Move *v) {
    memset(g->hit, 0, g->n);
    if (v->kind == TOGGLE) {
        int linked = has(g, v->a, v->b);
        touch(g, v->a, v->b);
        commit(g, v->a, v->b);
        touch(g, v->a, v->b);
        if (linked) {
            int j = find(g, v->a, v->b), last = g->m - 1;
            g->edge[j][0] = g->edge[last][0];
            g->edge[j][1] = g->edge[last][1];
            memcpy(g->loss[j], g->loss[last], sizeof g->loss[j]);
            g->drop[j] = g->drop[last];
            g->alike[j] = g->alike[last];
            g->m--;
        } else {
            g->edge[g->m][0] = v->a;
            g->edge[g->m++][1] = v->b;
        }
        return;
    }
    touch(g, v->a, v->b);
    touch(g, v->c, v->d);
    int j = find(g, v->a, v->b), k = find(g, v->c, v->d);
    commit(g, v->a, v->b);
    commit(g, v->c, v->d);
    commit(g, v->a, v->c);
    commit(g, v->b, v->d);
    g->edge[j][0] = v->a; g->edge[j][1] = v->c;
    g->edge[k][0] = v->b; g->edge[k][1] = v->d;
    touch(g, v->a, v->c);
    touch(g, v->b, v->d);
}

static Trap *made(Graph *g, int most, long room, uint64_t key) {
    Trap *t = calloc(1, sizeof *t);
    size_t k = (size_t)most;
    t->g = g;
    t->most = most;
    t->room = room;
    t->words = (most + 63) / 64;
    t->stand = calloc(k, sizeof *t->stand);
    t->low = calloc(k * k, 8); t->up = calloc(k * k, 8); t->arrive = calloc(k * k, 8); t->depart = calloc(k * k, 8);
    t->arrived = calloc(k * (size_t)t->words, 8); t->departed = calloc(k * (size_t)t->words, 8);
    t->keep = calloc(k, 8); t->turn = calloc(k, 8); t->leave = calloc(k, 8); t->part = calloc(k, 8); t->tree = calloc(4 * k, 8); t->visits = calloc(k, 8); t->leaving = calloc(k, 8); t->share = calloc(k, 8);
    t->dice = (Dice){mixed(key), 0, 0, 0};
    free(g->seen);
    g->seen = calloc(k, sizeof *g->seen);
    g->kept = 0;
    return t;
}

static void unmade(Trap *t) {
    for (int i = 0; i < t->held; i++) let_go_of(t, i);
    t->g->kept = 0;
    closed(t->g);
    free(t->stand); free(t->low); free(t->up); free(t->arrive); free(t->depart); free(t->arrived); free(t->departed); free(t->keep); free(t->turn); free(t->leave); free(t->part); free(t->tree); free(t->visits);
    free(t->leaving); free(t->share); free(t);
}

int gsd_shuttled_run(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, double locality, uint64_t key, int remembered,
                     int64_t bytes, double target, double goal, int64_t most, int most_edges, double seconds, const char *stop_file, double *tally, int *edges_out, int *m_out, double *at, double *energy_out, int64_t *exits,
                     double *gone, int64_t *told, int *ended) {
    double began = (double)clock() / CLOCKS_PER_SEC, polled = began, energy = 0;
    Heed heed = {0, 0, began, stop_file, 0};
    Graph *g = opened(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, key);
    Trap *t = made(g, remembered, bytes, key);
    int stands = -1;
    *exits = 0;
    *gone = 0;
    *ended = rebuild(g, 1, &heed) ? ENDED_BY_STOP : -1;
    while (*ended < 0) {
        whole total;
        summed(g, &total);
        *ended = g->m > most_edges ? ENDED_BY_CAP : energy <= goal ? ENDED_AT_GOAL : total <= 0 ? ENDED_AT_REST : *exits >= most ? ENDED_BY_EVENTS : -1;
        double now = (double)clock() / CLOCKS_PER_SEC;
        if (*ended < 0 && now - began > seconds) *ended = ENDED_BY_SECONDS;
        else if (*ended < 0 && stop_file && now - polled > POLL) {
            polled = now;
            if (access(stop_file, F_OK) == 0) *ended = ENDED_BY_STOP;
        }
        if (*ended >= 0) break;
        if (t->held == t->most || (t->held && t->bytes + weight_of(g) > t->room)) {
            told[1]++;
            if (!thinned(t, t->most / 2, t->room / 2)) { *ended = -3; break; }
        }
        hold_graph(t, energy, total);
        if (!joined_last(t, t->held - 1)) { *ended = ENDED_AT_REST; break; }
        double tries = *at, passed = 0;
        int from = let_out(t, &tries, &passed);
        if (from < 0) { *ended = -3; break; }
        if (tries > target) {
            stands = stood_at(t, *at, target, gone);
            energy = t->stand[stands].energy;
            *at = target;
            *ended = ENDED_AT_TARGET;
            break;
        }
        if (tally) for (int i = 0; i < t->held; i++) if (t->visits[i] > 0) {
            double hit = (double)t->stand[i].total / ONE;
            tally[2 * t->stand[i].code] += t->visits[i];
            tally[2 * t->stand[i].code + 1] += t->visits[i] / hit;
        }
        *at = tries;
        *gone += passed;
        (*exits)++;
        Move v = way_out(t, from);
        energy = t->stand[from].energy + v.change;
        set_on(t, from);
        changed(g, &v);
        for (int i = 0; i < t->held; i++) if (g->seen[i].name == g->name) *ended = -2;
        if (*ended < 0 && *ended != -2 && rebuild(g, most_kept(g) < g->least, &heed)) *ended = ENDED_BY_STOP;
        told[0]++;
        if (*ended == -2) break;
    }
    told[2] = t->drawn_again;
    *energy_out = energy;
    if (stands >= 0) set_on(t, stands);
    *m_out = g->m;
    for (int i = 0; i < g->m; i++) { edges_out[2 * i] = g->edge[i][0]; edges_out[2 * i + 1] = g->edge[i][1]; }
    unmade(t);
    return 0;
}

void gsd_shuttled_draws(uint64_t key, int kind, double one, double two, double three, long count, double *out) {
    Dice d = {mixed(key), 0, 0, 0};
    for (long i = 0; i < count; i++) out[i] = kind == 0 ? binomial(&d, one, two) : kind == 1 ? poisson(&d, one) : misses(&d, one, two, three);
}
