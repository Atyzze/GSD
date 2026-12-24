#include "quiet_moves.c"
#include "babe_core.c"

#define NAMING 0x9E3779B97F4A7C15ull
#define GROUPS 32
#define CLASSES 8
#define LISTS 64
#define LOWEST (-16)
#define TILTS 64
#define LEAST_TILT (-31)
#define DEEPEST 15000
#define REACH 2
#define TOUCHED_MOST 4096
#define SPLIT 32
#define ENDED_FOR_ROOM 6

typedef struct { int count, room; int32_t *link; uint16_t *low, *first, *second[2]; } List;
typedef struct { int count, room; uint32_t *name; int16_t *price; } Adds;
typedef struct { __m512i part[3]; } Limbs;

typedef struct {
    World *w;
    Graph law;
    Shares now;
    uint64_t *first, *second[2], key;
    int32_t *low, *list_of, *at_in, *stamp, *degree, *node_at;
    List list[LISTS], nodes[SLOTS + 1];
    Adds adds[BUCKETS];
    int32_t step[SLOTS + 2];
    int last_swap, last_add, last_delete, most_add, shift, edge, now_for, full;
    uint32_t tally[GROUPS * CLASSES * BUCKETS] __attribute__((aligned(64))), added[TILTS][BUCKETS] __attribute__((aligned(64))), deleted[TILTS][BUCKETS] __attribute__((aligned(64)));
    uint32_t added_in[TILTS], deleted_in[TILTS];
    whole swap_weight[CLASSES], add_weight[TILTS], delete_weight[TILTS], bucket[BUCKETS];
    spot around[TOUCHED_MOST], from[TOUCHED_MOST];
    int slot[TOUCHED_MOST], arounds, links, *mark, marks;
    Ego *ego;
    int32_t *ego_of;
    int egos, ego_room;
    long weighed;
} Babe;

static inline uint64_t first_name(uint64_t a, uint64_t b) { return (1ull << 63 | a << 48 | b << 32) * NAMING; }
static inline uint64_t second_name(uint64_t c, uint64_t d) { return (c << 16 | d) * NAMING; }
static inline int32_t canonical(const World *w, spot a, int k) { spot b = w->nb[a][k]; return a < b ? a * SLOTS + k : b * SLOTS + w->back[a][k]; }
static inline int tilt(int p) { return (p < LEAST_TILT ? LEAST_TILT : p) - LEAST_TILT; }
static inline int class_of(int p) { return p < 0 ? 0 : p; }

static void list_room(List *l) {
    if (l->count < l->room) return;
    l->room = 2 * l->room + 64;
    l->link = realloc(l->link, 4 * (size_t)(l->room + 32));
    l->low = realloc(l->low, 2 * (size_t)(l->room + 32));
    l->first = realloc(l->first, 2 * (size_t)(l->room + 32));
    for (int o = 0; o < 2; o++) l->second[o] = realloc(l->second[o], 2 * (size_t)(l->room + 32));
}

static void list_free(List *l) { free(l->link); free(l->low); free(l->first); free(l->second[0]); free(l->second[1]); *l = (List){0}; }

static inline uint64_t exact_name(const Babe *b, int32_t i, int32_t j, int o) { return b->low[i] < b->low[j] ? b->first[i] + b->second[o][j] : b->first[j] + b->second[o][i]; }

static void against_all(Babe *b, int32_t i, int price, int sign) {
    uint16_t told[32] __attribute__((aligned(64)));
    const __m512i low = _mm512_set1_epi16((short)b->low[i]), first = _mm512_set1_epi16((short)(b->first[i] >> 48)), byte = _mm512_set1_epi16(255);
    for (int at = 0; at < LISTS - 1 && at + LOWEST + price <= b->last_swap; at++) {
        const List *l = b->list + at;
        if (!l->count) continue;
        int class = class_of(at + LOWEST + price);
        for (int from = 0; from < l->count; from += 32) {
            uint32_t there = l->count - from >= 32 ? ~0u : (1u << (l->count - from)) - 1;
            __m512i other = _mm512_loadu_si512(l->low + from);
            uint32_t ahead = _mm512_cmplt_epu16_mask(low, other);
            there &= ~_mm512_cmpeq_epi16_mask(low, other);
            __m512i place = _mm512_or_si512(_mm512_slli_epi16(_mm512_srl_epi16(_mm512_min_epu16(low, other), _mm_cvtsi32_si128(b->shift)), 11), _mm512_set1_epi16((short)(class << 8)));
            for (int o = 0; o < 2; o++) {
                __m512i name = _mm512_mask_blend_epi16(ahead, _mm512_add_epi16(_mm512_loadu_si512(l->first + from), _mm512_set1_epi16((short)(b->second[o][i] >> 48))), _mm512_add_epi16(first, _mm512_loadu_si512(l->second[o] + from)));
                uint32_t unsure = _mm512_mask_cmpeq_epi16_mask(there, _mm512_and_si512(name, byte), byte);
                _mm512_store_si512(told, _mm512_or_si512(place, _mm512_srli_epi16(name, 8)));
                for (; unsure; unsure &= unsure - 1) { int q = __builtin_ctz(unsure); told[q] = (uint16_t)((told[q] & 0xff00) | exact_name(b, i, l->link[from + q], o) >> 56); }
                if (there == ~0u) for (int q = 0; q < 32; q++) b->tally[told[q]] += (uint32_t)sign;
                else for (uint32_t left = there; left; left &= left - 1) b->tally[told[__builtin_ctz(left)]] += (uint32_t)sign;
            }
        }
    }
}

static int listed(Babe *b, int32_t i, int price, int sign) {
    int at = price - LOWEST;
    if (at < 0) { b->full = 1; return 0; }
    if (at > LISTS - 1) at = LISTS - 1;
    if (sign > 0) {
        against_all(b, i, price, 1);
        List *l = b->list + at;
        list_room(l);
        b->list_of[i] = at;
        b->at_in[i] = l->count;
        l->link[l->count] = i;
        l->low[l->count] = (uint16_t)b->low[i];
        l->first[l->count] = (uint16_t)(b->first[i] >> 48);
        for (int o = 0; o < 2; o++) l->second[o][l->count] = (uint16_t)(b->second[o][i] >> 48);
        l->count++;
    } else {
        List *l = b->list + at;
        int hole = b->at_in[i], last = --l->count;
        l->link[hole] = l->link[last];
        l->low[hole] = l->low[last];
        l->first[hole] = l->first[last];
        for (int o = 0; o < 2; o++) l->second[o][hole] = l->second[o][last];
        b->at_in[l->link[hole]] = hole;
        against_all(b, i, price, -1);
    }
    return 1;
}

static inline uint64_t toggle_name(const Babe *b, spot x, spot y) { (void)b; return (uint64_t)(x < y ? x : y) << 16 | (uint64_t)(x < y ? y : x); }

static void nodes_against_all(Babe *b, spot x, int d, int sign) {
    uint16_t told[32] __attribute__((aligned(64)));
    const __m512i low = _mm512_set1_epi16((short)x), first = _mm512_set1_epi16((short)(((uint64_t)x << 16) * NAMING >> 48)), second = _mm512_set1_epi16((short)((uint64_t)x * NAMING >> 48)), byte = _mm512_set1_epi16(255);
    for (int e = 0; e < SLOTS; e++) {
        const List *l = b->nodes + e;
        int p = b->step[d] + b->step[e] + b->edge;
        if (!l->count || p > b->most_add) continue;
        uint32_t *into = b->added[tilt(p)];
        b->added_in[tilt(p)] += (uint32_t)(sign * l->count);
        for (int from = 0; from < l->count; from += 32) {
            uint32_t there = l->count - from >= 32 ? ~0u : (1u << (l->count - from)) - 1;
            __m512i other = _mm512_loadu_si512(l->low + from);
            uint32_t ahead = _mm512_cmplt_epu16_mask(low, other);
            __m512i name = _mm512_mask_blend_epi16(ahead, _mm512_add_epi16(_mm512_loadu_si512(l->first + from), second), _mm512_add_epi16(first, _mm512_loadu_si512(l->second[0] + from)));
            uint32_t unsure = _mm512_mask_cmpeq_epi16_mask(there, _mm512_and_si512(name, byte), byte);
            _mm512_store_si512(told, _mm512_srli_epi16(name, 8));
            for (; unsure; unsure &= unsure - 1) { int q = __builtin_ctz(unsure); told[q] = (uint16_t)bucket_of(toggle_name(b, x, l->low[from + q])); }
            for (uint32_t left = there; left; left &= left - 1) into[told[__builtin_ctz(left)]] += (uint32_t)sign;
        }
    }
}

static void node_listed(Babe *b, spot x, int d, int sign) {
    List *l = b->nodes + d;
    if (sign > 0) {
        nodes_against_all(b, x, d, 1);
        list_room(l);
        b->node_at[x] = l->count;
        l->link[l->count] = x;
        l->low[l->count] = (uint16_t)x;
        l->first[l->count] = (uint16_t)(((uint64_t)x << 16) * NAMING >> 48);
        l->second[0][l->count++] = (uint16_t)((uint64_t)x * NAMING >> 48);
    } else {
        int hole = b->node_at[x], last = --l->count;
        l->link[hole] = l->link[last];
        l->low[hole] = l->low[last];
        l->first[hole] = l->first[last];
        l->second[0][hole] = l->second[0][last];
        b->node_at[l->link[hole]] = hole;
        nodes_against_all(b, x, d, -1);
    }
}

static void add_held(Babe *b, uint64_t name, int p, int sign) {
    unsigned in = bucket_of(name);
    Adds *l = b->adds + in;
    b->added[tilt(p)][in] += (uint32_t)sign;
    b->added_in[tilt(p)] += (uint32_t)sign;
    if (sign > 0) {
        if (l->count == l->room) {
            l->room = 2 * l->room + 32;
            l->name = realloc(l->name, 4 * (size_t)l->room);
            l->price = realloc(l->price, 2 * (size_t)l->room);
        }
        l->name[l->count] = (uint32_t)name;
        l->price[l->count++] = (int16_t)p;
        return;
    }
    int i = 0;
    while (l->name[i] != (uint32_t)name) i++;
    l->count--;
    l->name[i] = l->name[l->count];
    l->price[i] = l->price[l->count];
}

static const Ego *ego_at(Babe *b, spot x) {
    if (b->ego_of[x] >= 0) return b->ego + b->ego_of[x];
    if (b->egos == b->ego_room) {
        b->ego_room = 2 * b->ego_room + 64;
        b->ego = realloc(b->ego, sizeof(Ego) * (size_t)b->ego_room);
    }
    Ego *e = b->ego + b->egos;
    ego_of(b->w, x, e, 0);
    ego_done(b->w, e, 0);
    b->ego_of[x] = b->egos++;
    return e;
}

static void egos_gone(Babe *b) {
    for (int i = 0; i < b->egos; i++) b->ego_of[b->ego[i].a] = -1;
    b->egos = 0;
}

static void ego_open(const World *w, const Ego *e, int which) {
    int32_t *at = w->at[which];
    at[e->a] = -2;
    EACH(k, w->used[e->a]) at[w->nb[e->a][k]] = -2;
    for (int i = 0; i < e->count; i++) at[e->c[i]] = i;
}

static void nearby(Babe *b, int sign) {
    World *w = b->w;
    Partner out[8192];
    for (int q = 0; q < b->links; q++) { ego_at(b, b->from[q]); ego_at(b, w->nb[b->from[q]][b->slot[q]]); }
    spot open = -1;
    const Ego *ea = 0;
    for (int q = 0; q < b->links; q++) {
        spot a = b->from[q];
        int k = b->slot[q];
        if (a != open) {
            if (ea) ego_done(w, ea, 0);
            ea = ego_at(b, a);
            ego_open(w, ea, 0);
            open = a;
        }
        spot z = w->nb[a][k];
        const Ego *eb = ego_at(b, z);
        ego_open(w, eb, 1);
        int count = row_of(w, a, k, ea, eb, out), price = w->price[a][k], reversed = a > z;
        int32_t i = canonical(w, a, k), mine = b->stamp[i];
        ego_done(w, eb, 1);
        for (int r = 0; r < count; r++) {
            Partner one = out[r];
            spot d = w->nb[one.c][one.slot];
            int turned = one.c > d;
            int32_t j = turned ? d * SLOTS + w->back[one.c][one.slot] : one.c * SLOTS + one.slot;
            if (j == i || (b->stamp[j] && b->stamp[j] < mine)) continue;
            int sum = price + w->price[one.c][one.slot], p = sum + one.part, ahead = b->low[i] < b->low[j];
            int by_default = sum <= b->last_swap && b->low[i] != b->low[j], held = !one.off && p <= b->last_swap;
            if (!(by_default | held)) continue;
            unsigned at = (unsigned)((ahead ? b->low[i] : b->low[j]) >> b->shift) << 11 | (unsigned)(exact_name(b, i, j, reversed ^ turned) >> 56);
            if (by_default) b->tally[at | (unsigned)class_of(sum) << 8] -= (uint32_t)sign;
            if (held) b->tally[at | (unsigned)class_of(p) << 8] += (uint32_t)sign;
        }
    }
    if (ea) ego_done(w, ea, 0);
}

static void nearby_adds(Babe *b, int sign) {
    World *w = b->w;
    for (int q = 0; q < b->arounds; q++) {
        spot x = b->around[q];
        const Ego *e = ego_at(b, x);
        int base = b->step[__builtin_popcount(w->used[x])] + b->edge, mine = b->mark[x];
        for (int i = 0; i < e->count; i++) {
            spot y = e->c[i];
            if (!e->f[i] || (b->mark[y] >= b->marks && b->mark[y] < mine)) continue;
            int p = base + b->step[__builtin_popcount(w->used[y])];
            if (p <= b->most_add) { unsigned in = bucket_of(toggle_name(b, x, y)); b->added[tilt(p)][in] -= (uint32_t)sign; b->added_in[tilt(p)] -= (uint32_t)sign; }
            if (p + e->f[i] <= b->most_add) add_held(b, toggle_name(b, x, y), p + e->f[i], sign);
        }
        EACH(k, w->used[x]) {
            spot y = w->nb[x][k];
            if (b->mark[y] >= b->marks && b->mark[y] < mine) continue;
            int p = base + b->step[__builtin_popcount(w->used[y])];
            if (p <= b->most_add) { b->added[tilt(p)][bucket_of(toggle_name(b, x, y))] -= (uint32_t)sign; b->added_in[tilt(p)] -= (uint32_t)sign; }
        }
    }
}

static int price_of_delete(const Babe *b, spot a, int k) {
    const World *w = b->w;
    return w->price[a][k] - b->edge - b->step[__builtin_popcount(w->used[a]) - 1] - b->step[__builtin_popcount(w->used[w->nb[a][k]]) - 1];
}

static void deletes(Babe *b, int sign) {
    for (int q = 0; q < b->links; q++) {
        spot a = b->from[q];
        int p = price_of_delete(b, a, b->slot[q]);
        if (p > TILTS - 1 + LEAST_TILT) continue;
        b->deleted[tilt(p)][bucket_of(toggle_name(b, a, b->w->nb[a][b->slot[q]]))] += (uint32_t)sign;
        b->deleted_in[tilt(p)] += (uint32_t)sign;
    }
}

static void around_these(Babe *b, const spot *these, int count) {
    const World *w = b->w;
    b->marks += TOUCHED_MOST;
    int head = 0, tail = 0;
    for (int i = 0; i < count; i++) if (b->mark[these[i]] < b->marks) { b->mark[these[i]] = b->marks + tail; b->around[tail++] = these[i]; }
    for (int step = 0; step < REACH; step++) for (int end = tail; head < end; head++) EACH(k, w->used[b->around[head]]) {
        spot y = w->nb[b->around[head]][k];
        if (b->mark[y] < b->marks) { b->mark[y] = b->marks + tail; b->around[tail++] = y; }
    }
    b->arounds = tail;
}

static void links_around(Babe *b) {
    const World *w = b->w;
    b->links = 0;
    for (int q = 0; q < b->arounds; q++) {
        spot a = b->around[q];
        EACH(k, w->used[a]) {
            int32_t i = canonical(w, a, (int)k);
            if (b->stamp[i]) continue;
            b->from[b->links] = a;
            b->slot[b->links++] = (int)k;
            b->stamp[i] = b->links;
        }
    }
}

static void links_gone(Babe *b) { for (int q = 0; q < b->links; q++) b->stamp[canonical(b->w, b->from[q], b->slot[q])] = 0; }

static void named_link(Babe *b, int32_t i) {
    uint64_t a = (uint64_t)(i / SLOTS), c = (uint64_t)b->w->nb[i / SLOTS][i % SLOTS];
    b->low[i] = (int32_t)a;
    b->first[i] = first_name(a, c);
    b->second[0][i] = second_name(a, c);
    b->second[1][i] = second_name(c, a);
}

static void bounds(Babe *b) {
    Graph *g = &b->law;
    if (b->now_for == b->w->m + 1) return;
    b->now_for = b->w->m + 1;
    g->m = b->w->m;
    b->now = shares(g);
    for (int k = 0; k < CLASSES; k++) { double x = lost(g, k); b->swap_weight[k] = x < LEAST || k > b->last_swap ? 0 : (whole)(b->now.swap * (x < 1 ? x : 1) * ONE); }
    b->last_add = b->last_delete = LEAST_TILT - 1;
    for (int k = 0; k < TILTS; k++) {
        double x = lost(g, k + LEAST_TILT), up = g->cold ? x : b->now.up * x, down = g->cold ? x : b->now.down * x;
        b->add_weight[k] = up < LEAST && x < LEAST ? 0 : (whole)(b->now.add * (up < 1 ? up : 1) * ONE);
        b->delete_weight[k] = down < LEAST && x < LEAST ? 0 : (whole)(b->now.del * (down < 1 ? down : 1) * ONE);
        if (b->add_weight[k]) b->last_add = k + LEAST_TILT;
        if (b->delete_weight[k]) b->last_delete = k + LEAST_TILT;
    }
}

static void limbs_of(Limbs *l, const uint32_t *many, whole weight) {
    __m512i part[3];
    for (int i = 0; i < 3; i++) part[i] = _mm512_set1_epi64((long long)(uint32_t)(weight >> 32 * i));
    for (int i = 0; i < BUCKETS / 8; i++) {
        __m512i count = _mm512_cvtepu32_epi64(_mm256_loadu_si256((const __m256i *)(many + 8 * i)));
        for (int q = 0; q < 3; q++) l[i].part[q] = _mm512_add_epi64(l[i].part[q], _mm512_mul_epu32(count, part[q]));
    }
}

static whole babe_summed(Babe *b) {
    Limbs l[BUCKETS / 8];
    memset(l, 0, sizeof l);
    bounds(b);
    for (int k = 0; k <= b->last_swap; k++) {
        uint32_t many[BUCKETS] __attribute__((aligned(64)));
        for (int i = 0; i < BUCKETS; i += 16) {
            __m512i sum = _mm512_setzero_si512();
            for (int g = 0; g < GROUPS; g++) sum = _mm512_add_epi32(sum, _mm512_load_si512(b->tally + (g << 11 | k << 8 | i)));
            _mm512_store_si512(many + i, sum);
        }
        limbs_of(l, many, b->swap_weight[k]);
    }
    for (int k = 0; k < TILTS; k++) {
        if (b->added_in[k] && b->add_weight[k]) limbs_of(l, b->added[k], b->add_weight[k]);
        if (b->deleted_in[k] && b->delete_weight[k]) limbs_of(l, b->deleted[k], b->delete_weight[k]);
    }
    whole sum = 0;
    for (int i = 0; i < BUCKETS; i++) {
        const Limbs *one = l + i / 8;
        uint64_t part[3];
        for (int q = 0; q < 3; q++) part[q] = ((const uint64_t *)(one->part + q))[i % 8];
        sum += b->bucket[i] = part[0] + ((whole)part[1] << 32) + ((whole)part[2] << 64);
    }
    return sum;
}

typedef struct { uint64_t name; whole weight; int a, b, c, d, price, swap; } Could;

static int by_could(const void *x, const void *y) { uint64_t a = ((const Could *)x)->name, b = ((const Could *)y)->name; return (a > b) - (a < b); }

static int taken_from(Could *could, long count, whole *pick, int last, Could *found) {
    qsort(could, (size_t)count, sizeof *could, by_could);
    for (long i = 0; i < count; i++) {
        *found = could[i];
        if (*pick < could[i].weight || (last && i == count - 1)) return 1;
        *pick -= could[i].weight;
    }
    return 0;
}

static Could toggle_picked(Babe *b, unsigned in, whole *pick) {
    World *w = b->w;
    long count = 0, room = 1024;
    Could *could = malloc(sizeof *could * (size_t)room), found = {0};
    const Adds *l = b->adds + in;
    for (spot a = 0; a < w->n; a++) EACH(k, w->used[a]) {
        spot c = w->nb[a][k];
        if (a > c || bucket_of(toggle_name(b, a, c)) != in) continue;
        int p = price_of_delete(b, a, (int)k);
        if (p > b->last_delete) continue;
        if (count + l->count + 8 > room) could = realloc(could, sizeof *could * (size_t)(room = 2 * room + l->count));
        could[count++] = (Could){toggle_name(b, a, c), b->delete_weight[tilt(p)], a, c, 0, 0, p, 0};
    }
    if (count + l->count + 8 > room) could = realloc(could, sizeof *could * (size_t)(room = 2 * room + l->count));
    for (int i = 0; i < l->count; i++) if (l->price[i] <= b->last_add) could[count++] = (Could){l->name[i], b->add_weight[tilt(l->price[i])], (int)(l->name[i] >> 16), (int)(l->name[i] & 0xffff), 0, 0, l->price[i], 0};
    for (int d = 0; d < SLOTS; d++) for (int e = d; e < SLOTS; e++) {
        int p = b->step[d] + b->step[e] + b->edge;
        const List *x = b->nodes + d, *y = b->nodes + e;
        if (p > b->most_add || p > b->last_add) continue;
        for (int i = 0; i < x->count; i++) for (int j = d == e ? i + 1 : 0; j < y->count; j++) {
            spot u = x->link[i], v = y->link[j];
            if (bucket_of(toggle_name(b, u, v)) != in) continue;
            const Ego *ego = ego_at(b, u);
            int near = slot_of(w, u, v) >= 0;
            for (int q = 0; q < ego->count && !near; q++) near = ego->c[q] == v && ego->f[q];
            if (near) continue;
            if (count == room) could = realloc(could, sizeof *could * (size_t)(room *= 2));
            could[count++] = (Could){toggle_name(b, u, v), b->add_weight[tilt(p)], u < v ? u : v, u < v ? v : u, 0, 0, p, 0};
        }
    }
    taken_from(could, count, pick, 1, &found);
    free(could);
    return found;
}

static Could swap_picked(Babe *b, unsigned in, whole *pick) {
    World *w = b->w;
    int g = 0;
    for (;; g++) {
        whole here = 0;
        for (int k = 0; k <= b->last_swap; k++) here += b->tally[g << 11 | k << 8 | (int)in] * b->swap_weight[k];
        if (*pick < here || g == GROUPS - 1) break;
        *pick -= here;
    }
    long room = 4096;
    Could *could = malloc(sizeof *could * (size_t)room), found = {0};
    Partner out[8192];
    const __m512i wanted = _mm512_set1_epi16((short)in), byte = _mm512_set1_epi16(255);
    int end = (g + 1) << b->shift, done = 0;
    if (end > w->n) end = w->n;
    for (spot a = g << b->shift; a < end && !done; a++) {
        int order[SLOTS], many = 0;
        EACH(k, w->used[a]) if (w->nb[a][k] > a) {
            int q = many++;
            for (; q > 0 && w->nb[a][order[q - 1]] > w->nb[a][k]; q--) order[q] = order[q - 1];
            order[q] = (int)k;
        }
        for (int q = 0; q < many && !done; q++) {
            int k = order[q], price = w->price[a][k];
            spot z = w->nb[a][k];
            int32_t i = a * SLOTS + k;
            long count = 0, far_ones;
            const __m512i low = _mm512_set1_epi16((short)a), first = _mm512_set1_epi16((short)(b->first[i] >> 48));
            for (int at = 0; at < LISTS - 1 && at + LOWEST + price <= b->last_swap; at++) {
                const List *l = b->list + at;
                for (int from = 0; from < l->count; from += 32) {
                    uint32_t there = (l->count - from >= 32 ? ~0u : (1u << (l->count - from)) - 1) & _mm512_cmplt_epu16_mask(low, _mm512_loadu_si512(l->low + from));
                    if (there) for (int o = 0; o < 2; o++) {
                        __m512i name = _mm512_add_epi16(first, _mm512_loadu_si512(l->second[o] + from));
                        uint32_t hit = _mm512_mask_cmpeq_epi16_mask(there, _mm512_srli_epi16(name, 8), wanted) | _mm512_mask_cmpeq_epi16_mask(there, _mm512_and_si512(name, byte), byte);
                        for (; hit; hit &= hit - 1) {
                            int32_t j = l->link[from + __builtin_ctz(hit)];
                            if ((b->first[i] + b->second[o][j]) >> 56 != in) continue;
                            spot c = j / SLOTS, d = w->nb[c][j % SLOTS];
                            if (count == room) could = realloc(could, sizeof *could * (size_t)(room *= 2));
                            int p = at + LOWEST + price;
                            could[count++] = (Could){(uint64_t)(o ? d : c) << 32 | (uint64_t)(o ? c : d), b->swap_weight[class_of(p)], a, z, o ? d : c, o ? c : d, p, 1};
                        }
                    }
                }
            }
            far_ones = count;
            const Ego *ea = ego_at(b, a);
            ego_at(b, z);
            ea = ego_at(b, a);
            const Ego *eb = ego_at(b, z);
            ego_open(w, ea, 0);
            ego_open(w, eb, 1);
            int near = row_of(w, a, k, ea, eb, out);
            ego_done(w, ea, 0);
            ego_done(w, eb, 1);
            for (int r = 0; r < near; r++) {
                spot c = out[r].c, d = w->nb[c][out[r].slot];
                if (c <= a || d <= a || (b->first[i] + second_name((uint64_t)c, (uint64_t)d)) >> 56 != in) continue;
                uint64_t name = (uint64_t)c << 32 | (uint64_t)d;
                for (long f = 0; f < far_ones; f++) if (could[f].name == name) { could[f].weight = 0; break; }
                int p = price + w->price[c][out[r].slot] + out[r].part;
                if (out[r].off || p > b->last_swap) continue;
                if (count == room) could = realloc(could, sizeof *could * (size_t)(room *= 2));
                could[count++] = (Could){name, b->swap_weight[class_of(p)], a, z, c, d, p, 1};
            }
            long kept = 0;
            for (long f = 0; f < count; f++) if (could[f].weight) could[kept++] = could[f];
            done = taken_from(could, kept, pick, 0, &found);
        }
    }
    free(could);
    return found;
}

static Could babe_picked(Babe *b, whole sum, double u, double *left) {
    whole pick = sum * (whole)(u * 0x1p53) >> 53, toggles = 0;
    unsigned in = 0;
    while (in < BUCKETS - 1 && pick >= b->bucket[in]) pick -= b->bucket[in++];
    for (int k = 0; k < TILTS; k++) toggles += b->added[k][in] * b->add_weight[k] + b->deleted[k][in] * b->delete_weight[k];
    Could found = pick < toggles ? toggle_picked(b, in, &pick) : (pick -= toggles, swap_picked(b, in, &pick));
    *left = (double)pick / ONE;
    return found;
}

static void refreshed(Babe *b) {
    World *w = b->w;
    for (int q = 0; q < b->arounds; q++) if (b->mark[b->around[q]] - b->marks < b->arounds) { corners(w, b->around[q]); triangles_on(w, b->around[q]); }
    for (int q = 0; q < b->arounds; q++) two_away(w, b->around[q]);
}

static int changed(Babe *b, const spot (*pair)[2], int count) {
    World *w = b->w;
    spot these[8];
    int sources = 0, before[SLOTS];
    for (int i = 0; i < count; i++) for (int o = 0; o < 2; o++) { int seen = 0; for (int q = 0; q < sources; q++) seen |= these[q] == pair[i][o]; if (!seen) these[sources++] = pair[i][o]; }
    for (int i = 0; i < sources; i++) before[i] = __builtin_popcount(w->used[these[i]]);
    around_these(b, these, sources);
    links_around(b);
    nearby(b, -1);
    nearby_adds(b, -1);
    deletes(b, -1);
    egos_gone(b);
    int32_t was[TOUCHED_MOST];
    int16_t price[TOUCHED_MOST];
    int old = b->links;
    for (int q = 0; q < old; q++) { was[q] = canonical(w, b->from[q], b->slot[q]); price[q] = w->price[b->from[q]][b->slot[q]]; }
    links_gone(b);
    for (int i = 0; i < count; i++) if (slot_of(w, pair[i][0], pair[i][1]) >= 0) {
        w->triangles -= common_of(w, pair[i][0], pair[i][1]);
        int32_t gone = canonical(w, pair[i][0], slot_of(w, pair[i][0], pair[i][1]));
        for (int q = 0; q < old; q++) if (was[q] == gone) { listed(b, gone, price[q], -1); was[q] = -1; }
        link_off(w, pair[i][0], pair[i][1]);
    } else {
        if (!link_on(w, pair[i][0], pair[i][1])) { b->full = 1; return 0; }
        w->triangles += common_of(w, pair[i][0], pair[i][1]);
        int32_t now = canonical(w, pair[i][0], slot_of(w, pair[i][0], pair[i][1]));
        named_link(b, now);
        b->list_of[now] = -1;
    }
    for (int i = 0; i < sources; i++) { int now = __builtin_popcount(w->used[these[i]]); if (now != before[i]) { node_listed(b, these[i], before[i], -1); node_listed(b, these[i], now, 1); } }
    around_these(b, these, sources);
    refreshed(b);
    links_around(b);
    for (int q = 0; q < b->links; q++) {
        spot a = b->from[q];
        int k = b->slot[q], p = price_of_removal(w, a, k);
        if (p > DEEPEST) { b->full = 1; return 0; }
        w->price[a][k] = w->price[w->nb[a][k]][w->back[a][k]] = (int16_t)p;
    }
    for (int q = 0; q < old; q++) if (was[q] >= 0) {
        int now = w->price[was[q] / SLOTS][was[q] % SLOTS];
        if (now != price[q]) { if (!listed(b, was[q], price[q], -1)) return 0; b->list_of[was[q]] = -1; }
    }
    for (int q = 0; q < b->links; q++) { int32_t i = canonical(w, b->from[q], b->slot[q]); if (b->list_of[i] < 0 && !listed(b, i, w->price[i / SLOTS][i % SLOTS], 1)) return 0; }
    nearby(b, 1);
    nearby_adds(b, 1);
    deletes(b, 1);
    egos_gone(b);
    links_gone(b);
    b->weighed++;
    bounds(b);
    return b->last_add <= b->most_add;
}

static void tallied_afresh(Babe *b) {
    World *w = b->w;
    memset(b->tally, 0, sizeof b->tally);
    memset(b->added, 0, sizeof b->added);
    memset(b->deleted, 0, sizeof b->deleted);
    memset(b->added_in, 0, sizeof b->added_in);
    memset(b->deleted_in, 0, sizeof b->deleted_in);
    for (int i = 0; i < LISTS; i++) b->list[i].count = 0;
    for (int i = 0; i <= SLOTS; i++) b->nodes[i].count = 0;
    for (int i = 0; i < BUCKETS; i++) b->adds[i].count = 0;
    for (spot x = 0; x < w->n; x++) node_listed(b, x, __builtin_popcount(w->used[x]), 1);
    for (spot a = 0; a < w->n; a++) EACH(k, w->used[a]) if (w->nb[a][k] > a) { named_link(b, a * SLOTS + (int)k); if (!listed(b, a * SLOTS + (int)k, w->price[a][k], 1)) return; }
    int32_t seen = 0;
    for (spot a = 0; a < w->n; a++) EACH(k, w->used[a]) if (w->nb[a][k] > a) b->stamp[a * SLOTS + (int)k] = ++seen;
    b->marks += TOUCHED_MOST;
    for (spot a = 0; a < w->n; a++) b->mark[a] = b->marks + a;
    for (spot a = 0; a < w->n; a++) {
        b->links = 0;
        EACH(k, w->used[a]) if (w->nb[a][k] > a) { b->from[b->links] = a; b->slot[b->links++] = (int)k; }
        nearby(b, 1);
        deletes(b, 1);
        b->arounds = 1;
        b->around[0] = a;
        nearby_adds(b, 1);
        egos_gone(b);
    }
    for (spot a = 0; a < w->n; a++) EACH(k, w->used[a]) if (w->nb[a][k] > a) b->stamp[a * SLOTS + (int)k] = 0;
    b->marks += w->n;
}

static void babe_closed(Babe *b) {
    if (!b) return;
    world_free(b->w);
    for (int i = 0; i < LISTS; i++) list_free(b->list + i);
    for (int i = 0; i <= SLOTS; i++) list_free(b->nodes + i);
    for (int i = 0; i < BUCKETS; i++) { free(b->adds[i].name); free(b->adds[i].price); }
    free(b->first); free(b->second[0]); free(b->second[1]); free(b->low); free(b->list_of); free(b->at_in); free(b->stamp); free(b->degree); free(b->node_at); free(b->mark); free(b->ego); free(b->ego_of);
    free(b->law.degree_change); free(b->law.degree_size);
    free(b);
}

static Babe *babe_opened(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix) {
    Babe *b = aligned_alloc(64, (sizeof(Babe) + 63) / 64 * 64);
    memset(b, 0, sizeof *b);
    Graph *g = &b->law;
    size_t N = (size_t)n, E = N * SLOTS;
    g->n = n;
    g->m = m;
    g->beta = beta;
    g->cold = cold;
    g->add = mix[0];
    g->del = mix[1];
    g->swap = mix[2];
    memcpy(g->coupling, coupling, sizeof g->coupling);
    g->degree_change = malloc(8 * N);
    g->degree_size = malloc(8 * N);
    memcpy(g->degree_change, degree_change, 8 * N);
    memcpy(g->degree_size, degree_size, 8 * N);
    b->w = world_new(n);
    b->first = calloc(E, 8); b->second[0] = calloc(E, 8); b->second[1] = calloc(E, 8);
    b->low = calloc(E, 4); b->list_of = calloc(E, 4); b->at_in = calloc(E, 4); b->stamp = calloc(E, 4);
    b->node_at = calloc(N, 4); b->mark = calloc(N, 4); b->ego_of = malloc(4 * N);
    memset(b->ego_of, 0xff, 4 * N);
    b->marks = 1;
    while ((n - 1) >> b->shift >= GROUPS) b->shift++;
    b->edge = (int)coupling[EDGES];
    for (int d = 0; d <= SLOTS; d++) b->step[d] = d < n ? (int32_t)degree_change[d] : 0;
    for (int k = 0; k < CLASSES; k++) if (lost(g, k) > LEAST) b->last_swap = k;
    for (int i = 0; i < m; i++) if (!link_on(b->w, edges[2 * i], edges[2 * i + 1])) { b->full = 1; return b; }
    settle_all(b->w);
    bounds(b);
    b->most_add = b->last_add + 1;
    for (spot a = 0; a < n; a++) EACH(k, b->w->used[a]) if (b->w->price[a][k] < LOWEST) b->full = 1;
    if (!b->full) tallied_afresh(b);
    return b;
}

static __thread Babe *open_babe;

void gsd_babe_let_go(void) {
    babe_closed(open_babe);
    open_babe = 0;
}

static int same_links(const Babe *b, int m, const int *edges) {
    if (b->w->m != m) return 0;
    for (int i = 0; i < m; i++) if (slot_of(b->w, edges[2 * i], edges[2 * i + 1]) < 0) return 0;
    return 1;
}

static Babe *babe_for(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix) {
    Babe *b = open_babe;
    const Graph *g = b ? &b->law : 0;
    if (!b || b->full || g->n != n || g->beta != beta || g->cold != cold || g->add != mix[0] || g->del != mix[1] || g->swap != mix[2] || memcmp(g->coupling, coupling, sizeof g->coupling)
        || memcmp(g->degree_change, degree_change, sizeof(double) * (size_t)n) || !same_links(b, m, edges)) {
        babe_closed(b);
        open_babe = b = babe_opened(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix);
    }
    return b;
}

static int same_afresh(Babe *b) {
    static __thread uint32_t tally[GROUPS * CLASSES * BUCKETS], added[TILTS][BUCKETS], deleted[TILTS][BUCKETS];
    memcpy(tally, b->tally, sizeof tally);
    memcpy(added, b->added, sizeof added);
    memcpy(deleted, b->deleted, sizeof deleted);
    tallied_afresh(b);
    return !memcmp(tally, b->tally, sizeof tally) && !memcmp(added, b->added, sizeof added) && !memcmp(deleted, b->deleted, sizeof deleted);
}

double gsd_babe_chance(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix) {
    Babe *b = babe_for(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix);
    return b->full ? NAN : (double)babe_summed(b) / ONE;
}

int gsd_babe_run(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, uint64_t key, int check, double target, int64_t most,
                 int most_edges, double seconds, const char *stop_file, int marks, const double *mark, double *seen, int *log_who, double *log_what, int *edges_out, int *m_out, double *at_out, double *energy_out, int64_t *events,
                 double *chance_left, int64_t *kinds, int *ended) {
    Babe *b = babe_for(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix);
    double last = *at_out, energy = 0, began = (double)clock() / CLOCKS_PER_SEC, polled = began, total = 0, left;
    int next = 0;
    int64_t done = 0;
    while (next < marks && mark[next] < last) next++;
    *ended = b->full ? ENDED_FOR_ROOM : -1;
    while (*ended < 0) {
        whole sum = babe_summed(b);
        total = (double)sum / ONE;
        double u[2];
        philox(key, (uint64_t)last, u);
        double wait = total > 0 ? floor(log(u[0]) / log1p(-(total < 1 ? total : 1 - 1e-16))) + 1 : INFINITY, to = last + wait;
        while (next < marks && mark[next] < to && mark[next] <= target) { seen[2 * next] = b->w->m; seen[2 * next + 1] = energy; next++; }
        *ended = b->w->m > most_edges ? ENDED_BY_CAP : total <= 0 ? ENDED_AT_REST : to > target ? ENDED_AT_TARGET : done >= most ? ENDED_BY_EVENTS : -1;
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
        Could v = babe_picked(b, sum, u[1], &left);
        egos_gone(b);
        energy += v.price;
        int kind = v.swap ? SWAPPED : slot_of(b->w, v.a, v.b) >= 0 ? DELETED : ADDED, fits;
        if (v.swap) fits = changed(b, (const spot[4][2]){{v.a, v.b}, {v.c, v.d}, {v.a, v.c}, {v.b, v.d}}, 4);
        else fits = changed(b, (const spot[1][2]){{v.a, v.b}}, 1);
        kinds[kind]++;
        if (log_who) {
            int given[5] = {kind, v.a, v.b, v.c, v.d};
            memcpy(log_who + 5 * done, given, sizeof given);
            log_what[2 * done] = last;
            log_what[2 * done + 1] = v.price;
        }
        done++;
        if (!fits) *ended = ENDED_FOR_ROOM;
        else if (check && !same_afresh(b)) *ended = -2;
        if (*ended == -2) break;
    }
    *events = done;
    kinds[KINDS] = done;
    *chance_left = total;
    *at_out = last;
    *energy_out = energy;
    int count = 0;
    for (int a = 0; a < n; a++) EACH(k, b->w->used[a]) if (b->w->nb[a][k] > a) { edges_out[2 * count] = a; edges_out[2 * count++ + 1] = b->w->nb[a][k]; }
    *m_out = count;
    if (*ended == -2 || *ended == ENDED_FOR_ROOM) gsd_babe_let_go();
    return 0;
}
