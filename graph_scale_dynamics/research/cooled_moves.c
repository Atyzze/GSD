#include "babe_moves.c"

#define AHEAD 24
#define FIRST_PICKS 2
#define BESIDE 4
#define PATH_MOST 48
#define GROUP_NODES 8
#define GROUP_PAIRS 24
#define ENDED_HELD 7
#define ENDED_BUSY 8
#define A_WINDOW 4096
#define TOLD_A_STAGE 5

typedef struct { uint16_t a, b, c, d; int16_t price; uint8_t swap; } Pick;
typedef struct { uint64_t name, other; double total; uint32_t seen, passed; uint16_t have, next; Pick pick[AHEAD]; } Passed;
typedef struct { uint64_t name, other; } Name;
typedef struct { Name after; Pick by; } Step;
typedef struct { uint64_t s[4]; } Draw;

static inline uint64_t stirred(uint64_t x) {
    x += 0x9E3779B97F4A7C15ull;
    x = (x ^ x >> 30) * 0xBF58476D1CE4E5B9ull;
    x = (x ^ x >> 27) * 0x94D049BB133111EBull;
    return x ^ x >> 31;
}

static inline uint64_t turned(uint64_t x, int k) { return x << k | x >> (64 - k); }

static uint64_t drawn(Draw *d) {
    uint64_t *s = d->s, found = turned(s[0] + s[3], 23) + s[0], t = s[1] << 17;
    s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = turned(s[3], 45);
    return found;
}

static inline double share_drawn(Draw *d) { return ((double)(drawn(d) >> 11) + 0.5) * 0x1p-53; }

typedef struct {
    int n, m;
    uint64_t *row;
    int *degree;
    Name name;
} Links;

static inline int linked(const Links *l, int a, int b) { return (int)(l->row[(size_t)a * (size_t)((l->n + 63) / 64) + (size_t)(b >> 6)] >> (b & 63) & 1); }

static void turned_over(Links *l, int a, int b) {
    size_t wide = (size_t)((l->n + 63) / 64);
    int step = linked(l, a, b) ? -1 : 1;
    l->row[(size_t)a * wide + (size_t)(b >> 6)] ^= 1ull << (b & 63);
    l->row[(size_t)b * wide + (size_t)(a >> 6)] ^= 1ull << (a & 63);
    l->degree[a] += step;
    l->degree[b] += step;
    l->m += step;
    uint64_t pair = a < b ? (uint64_t)a << 32 | (uint64_t)b : (uint64_t)b << 32 | (uint64_t)a;
    l->name.name ^= stirred(pair);
    l->name.other ^= stirred(~pair);
}

static int pairs_of(const Pick *p, int (*pair)[2]) {
    pair[0][0] = p->a; pair[0][1] = p->b;
    if (!p->swap) return 1;
    pair[1][0] = p->c; pair[1][1] = p->d;
    pair[2][0] = p->a; pair[2][1] = p->c;
    pair[3][0] = p->b; pair[3][1] = p->d;
    return 4;
}

static int most_links(const Links *l, const Pick *p) {
    int most = l->degree[p->a] > l->degree[p->b] ? l->degree[p->a] : l->degree[p->b];
    if (p->swap) { most = l->degree[p->c] > most ? l->degree[p->c] : most; most = l->degree[p->d] > most ? l->degree[p->d] : most; }
    return most;
}

static int listed_out(const Links *l, int *edges) {
    int count = 0;
    for (int a = 0; a < l->n; a++) for (int b = a + 1; b < l->n; b++) if (linked(l, a, b)) { edges[2 * count] = a; edges[2 * count++ + 1] = b; }
    return count;
}

typedef struct { int nodes, count; int node[GROUP_NODES]; int pair[GROUP_PAIRS][2]; } Group;

static int fits_in(const Group *g, int (*pair)[2], int count) {
    int nodes = g->nodes, fresh[8], more = 0;
    for (int i = 0; i < count; i++) for (int o = 0; o < 2; o++) {
        int known = 0;
        for (int q = 0; q < g->nodes; q++) known |= g->node[q] == pair[i][o];
        for (int q = 0; q < more; q++) known |= fresh[q] == pair[i][o];
        if (!known) fresh[more++] = pair[i][o];
    }
    return nodes + more <= GROUP_NODES && g->count + count <= GROUP_PAIRS;
}

static void put_in(Group *g, int (*pair)[2], int count) {
    for (int i = 0; i < count; i++) {
        int low = pair[i][0] < pair[i][1] ? pair[i][0] : pair[i][1], high = pair[i][0] ^ pair[i][1] ^ low, found = -1;
        for (int o = 0; o < 2; o++) {
            int known = 0;
            for (int q = 0; q < g->nodes; q++) known |= g->node[q] == pair[i][o];
            if (!known) g->node[g->nodes++] = pair[i][o];
        }
        for (int q = 0; q < g->count; q++) if (g->pair[q][0] == low && g->pair[q][1] == high) found = q;
        if (found >= 0) { g->count--; g->pair[found][0] = g->pair[g->count][0]; g->pair[found][1] = g->pair[g->count][1]; }
        else { g->pair[g->count][0] = low; g->pair[g->count++][1] = high; }
    }
}

static int carried_over(Babe *b, Group *g) {
    spot pair[GROUP_PAIRS][2];
    int count = 0;
    for (int off = 1; off >= 0; off--) for (int i = 0; i < g->count; i++) if ((slot_of(b->w, g->pair[i][0], g->pair[i][1]) >= 0) == off) { pair[count][0] = g->pair[i][0]; pair[count++][1] = g->pair[i][1]; }
    g->nodes = g->count = 0;
    return !count || changed(b, (const spot (*)[2])pair, count);
}

static int brought_along(Babe *b, Step *path, int *steps) {
    Group g = {0};
    for (int i = 0; i < *steps; i++) {
        int pair[4][2], count = pairs_of(&path[i].by, pair);
        if (!fits_in(&g, pair, count) && !carried_over(b, &g)) return 0;
        put_in(&g, pair, count);
    }
    *steps = 0;
    return carried_over(b, &g);
}

static Passed *place_for(Passed *table, uint64_t sets, Name name, int *known, uint32_t now) {
    Passed *row = table + (name.name & (sets - 1)) * BESIDE, *oldest = row;
    for (int i = 0; i < BESIDE; i++) {
        if (row[i].seen && row[i].name == name.name && row[i].other == name.other) { *known = 1; return row + i; }
        if (row[i].seen < oldest->seen) oldest = row + i;
    }
    *known = 0;
    *oldest = (Passed){.name = name.name, .other = name.other, .seen = now};
    return oldest;
}

int gsd_cooled_run(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, const double *mix, uint64_t key, int stages, const double *until, const double *beta, double goal,
                   double held_times, double held_least, double target, int most_edges, double seconds, const char *stop_file, int remembered, int check, int64_t quiet_to, int64_t most, double *last_at, double *energy_at, double *first_at, double *there, int64_t *left_it,
                   double *stage_told, int *edges_out, int *m_out, int *edges_first, int *m_first, int64_t *told, int *ended) {
    double began = (double)clock() / CLOCKS_PER_SEC, polled = began, last = *last_at, energy = *energy_at, first = *first_at, held_to = first >= 0 ? first + (held_times * first > held_least ? held_times * first : held_least) : INFINITY;
    uint64_t sets = 1;
    while (sets * BESIDE < (uint64_t)remembered) sets *= 2;
    Passed *table = calloc(sets * BESIDE, sizeof *table);
    Links l = {n, 0, calloc((size_t)n * (size_t)((n + 63) / 64), 8), calloc((size_t)n, sizeof(int)), {0, 0}};
    Draw d;
    for (int i = 0; i < 4; i++) d.s[i] = stirred(key + 0x632BE59BD9B4E019ull * (uint64_t)(i + 1));
    for (int i = 0; i < m; i++) turned_over(&l, edges[2 * i], edges[2 * i + 1]);
    Step path[PATH_MOST];
    Name base = l.name;
    int steps = 0, stage = 0;
    uint32_t now = 1;
    int64_t changes = 0, weighed = 0, picked = 0, weighed_before = 0;
    Babe *b = 0;
    *ended = -1;
    while (stage < stages - 1 && until[stage] <= last) stage++;
    while (*ended < 0) {
        if (!b) {
            int *listed_now = malloc(sizeof(int[2]) * (size_t)(l.m + 1)), count = listed_out(&l, listed_now);
            b = babe_opened(n, count, listed_now, coupling, degree_change, degree_size, beta[stage], 0, mix);
            free(listed_now);
            base = l.name;
            steps = 0;
            if (b->full) { *ended = ENDED_FOR_ROOM; break; }
        }
        int known;
        Passed *s = place_for(table, sets, (Name){l.name.name + stirred((uint64_t)stage), l.name.other}, &known, now);
        s->seen = now;
        if (++now == UINT32_MAX) { memset(table, 0, sets * BESIDE * sizeof *table); now = 1; continue; }
        s->passed++;
        if (!known || (s->next == s->have && s->total > 0)) {
            if (!brought_along(b, path, &steps)) { *ended = ENDED_FOR_ROOM; break; }
            base = l.name;
            if (check && !same_afresh(b)) { *ended = -2; break; }
            whole sum = babe_summed(b);
            s->total = (double)sum / ONE;
            s->next = 0;
            s->have = (uint16_t)(sum <= 0 ? 0 : s->passed * 2 > AHEAD ? AHEAD : s->passed * 2 > FIRST_PICKS ? s->passed * 2 : FIRST_PICKS);
            for (int i = 0; i < s->have; i++) {
                double left;
                Could v = babe_picked(b, sum, share_drawn(&d), &left);
                egos_gone(b);
                s->pick[i] = (Pick){(uint16_t)v.a, (uint16_t)v.b, (uint16_t)v.c, (uint16_t)v.d, (int16_t)v.price, (uint8_t)(v.swap != 0)};
            }
            weighed++;
            picked += s->have;
        }
        double at_once = s->total < 1 ? s->total : 1 - 1e-16, wait = s->total > 0 ? floor(log(share_drawn(&d)) / log1p(-at_once)) + 1 : INFINITY, to = last + wait, stop = until[stage] < target ? until[stage] : target;
        if (held_to < stop) stop = held_to;
        int over = to > stop;
        double here = (over ? stop : to) - last;
        int on_goal = fabs(energy - goal) < 1e-6;
        double *tell = stage_told + TOLD_A_STAGE * stage;
        tell[0] += here;
        tell[1] += on_goal ? here : 0;
        tell[2] += (energy - goal) * here;
        if (first >= 0) { there[0] += here; there[1] += on_goal ? here : 0; }
        if (over) {
            last = stop;
            if (last >= held_to) *ended = ENDED_HELD;
            else if (last >= target) *ended = ENDED_AT_TARGET;
            else if (!(s->total > 0) && stage == stages - 1) *ended = ENDED_AT_REST;
            else if (stage < stages - 1) { stage++; babe_closed(b); b = 0; }
            continue;
        }
        Pick v = s->pick[s->next++];
        int pair[4][2], count = pairs_of(&v, pair), back = -1;
        last = to;
        energy += v.price;
        changes++;
        tell[3] += 1;
        for (int i = 0; i < count; i++) turned_over(&l, pair[i][0], pair[i][1]);
        if (l.name.name == base.name && l.name.other == base.other) steps = 0;
        else {
            for (int i = steps - 1; i >= 0 && back < 0; i--) if (path[i].after.name == l.name.name && path[i].after.other == l.name.other) back = i;
            if (back >= 0) steps = back + 1;
            else path[steps++] = (Step){l.name, v};
        }
        if (first < 0 && fabs(energy - goal) < 1e-6) {
            first = last;
            tell[4] = 1;
            *m_first = listed_out(&l, edges_first);
            held_to = first + (held_times * first > held_least ? held_times * first : held_least);
            if (held_to <= first) { *ended = ENDED_HELD; break; }
        } else if (first >= 0 && on_goal) left_it[0]++;
        if (l.m > most_edges) { *ended = ENDED_BY_CAP; break; }
        if (most_links(&l, &v) >= SLOTS - 1) { *ended = ENDED_FOR_ROOM; break; }
        if (steps == PATH_MOST) {
            if (!brought_along(b, path, &steps)) { *ended = ENDED_FOR_ROOM; break; }
            base = l.name;
        }
        if (changes >= most) { *ended = ENDED_BY_EVENTS; break; }
        if (changes % A_WINDOW == 0) {
            if (changes >= quiet_to && 10 * (weighed - weighed_before) > 7 * A_WINDOW) { *ended = ENDED_BUSY; break; }
            weighed_before = weighed;
        }
        if ((changes & 63) == 0) {
            double clocked = (double)clock() / CLOCKS_PER_SEC;
            if (clocked - began > seconds) *ended = ENDED_BY_SECONDS;
            else if (stop_file && clocked - polled > POLL) { polled = clocked; if (access(stop_file, F_OK) == 0) *ended = ENDED_BY_STOP; }
        }
    }
    *last_at = last;
    *energy_at = energy;
    *first_at = first;
    *m_out = listed_out(&l, edges_out);
    told[0] = changes; told[1] = weighed; told[2] = picked;
    babe_closed(b);
    free(table); free(l.row); free(l.degree);
    return 0;
}
