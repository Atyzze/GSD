#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum { LINKS, CHANGES, SQUARES, INDUCED, OVERLAP, TRIANGLES, BESIDE, PIECES, LARGEST_PIECE, TOLD };
enum { SHAPES = 1, WHOLE = 2 };

typedef struct { int n, wide; int32_t *to, *many; int64_t links; } Graph;
typedef struct { int32_t *shared, *met, *stack; } Room;

static int wider(Graph *g) {
    const int wide = 2 * g->wide;
    int32_t *to = malloc(sizeof(int32_t) * (size_t)g->n * wide);
    if (!to) return 0;
    for (int x = 0; x < g->n; x++) memcpy(to + (size_t)x * wide, g->to + (size_t)x * g->wide, sizeof(int32_t) * g->many[x]);
    free(g->to);
    g->to = to;
    g->wide = wide;
    return 1;
}

static inline int32_t *row(const Graph *g, int x) { return g->to + (size_t)x * g->wide; }

static int linked(const Graph *g, int x, int y) {
    const int32_t *r = row(g, x);
    for (int k = 0; k < g->many[x]; k++) if (r[k] == y) return 1;
    return 0;
}

static int put(Graph *g, int x, int y) {
    if (g->many[x] == g->wide && !wider(g)) return 0;
    row(g, x)[g->many[x]++] = y;
    return 1;
}

static int off(Graph *g, int x, int y) {
    int32_t *r = row(g, x);
    for (int k = 0; k < g->many[x]; k++) if (r[k] == y) { r[k] = r[--g->many[x]]; return 1; }
    return 0;
}

static int added(Graph *g, int a, int b) { g->links++; return put(g, a, b) && put(g, b, a); }
static int dropped(Graph *g, int a, int b) { g->links--; return off(g, a, b) && off(g, b, a); }

static void squares_told(const Graph *g, const Room *room, int64_t *told) {
    int64_t twice = 0, induced = 0, on_links = 0, over = 0, triangles = 0, beside = 0;
    for (int v = 0; v < g->n; v++) {
        const int32_t *near = row(g, v);
        int count = 0;
        for (int k = 0; k < g->many[v]; k++) {
            const int32_t *far = row(g, near[k]);
            for (int l = 0; l < g->many[near[k]]; l++) if (far[l] != v && !room->shared[far[l]]++) room->met[count++] = far[l];
        }
        for (int k = 0; k < g->many[v]; k++) {
            const int u = near[k];
            if (u < v) continue;
            const int32_t *far = row(g, u);
            int64_t on = 0;
            for (int l = 0; l < g->many[u]; l++) if (far[l] != v) on += room->shared[far[l]] - 1;
            on_links += on;
            over += on * (on - 1) / 2;
            triangles += room->shared[u];
            beside += (int64_t)(g->many[u] - 1) * (g->many[v] - 1);
        }
        for (int i = 0; i < count; i++) {
            const int x = room->met[i], held = room->shared[x];
            if (x > v && held > 1) {
                twice += (int64_t)held * (held - 1) / 2;
                if (!linked(g, v, x))
                    for (int k = 0; k < g->many[v]; k++) if (linked(g, near[k], x))
                        for (int l = k + 1; l < g->many[v]; l++) induced += linked(g, near[l], x) && !linked(g, near[k], near[l]);
            }
        }
        for (int i = 0; i < count; i++) room->shared[room->met[i]] = 0;
    }
    told[SQUARES] = twice / 2;
    told[INDUCED] = induced / 2;
    told[OVERLAP] = over;
    told[TRIANGLES] = triangles / 3;
    told[BESIDE] = beside;
    if (on_links != 2 * twice) told[SQUARES] = -1;
}

static void pieces_told(const Graph *g, const Room *room, int64_t *told) {
    int64_t pieces = 0, largest = 0;
    for (int from = 0; from < g->n; from++) {
        if (room->shared[from]) continue;
        int64_t size = 0;
        int depth = 0;
        room->stack[depth++] = from;
        room->shared[from] = 1;
        while (depth) {
            const int x = room->stack[--depth];
            const int32_t *near = row(g, x);
            size++;
            for (int k = 0; k < g->many[x]; k++) if (!room->shared[near[k]]) { room->shared[near[k]] = 1; room->stack[depth++] = near[k]; }
        }
        pieces++;
        if (size > largest) largest = size;
    }
    memset(room->shared, 0, sizeof(int32_t) * (size_t)g->n);
    told[PIECES] = pieces;
    told[LARGEST_PIECE] = largest;
}

int gsd_course(int n, int64_t m, const int32_t *edges, int64_t changes, const double *when, const int32_t *who, const int8_t *step, int marks, const double *upto, const uint8_t *asked, int most_links, int64_t *told, int64_t *degrees) {
    Graph g = {n, 16, malloc(sizeof(int32_t) * (size_t)n * 16), calloc(n, sizeof(int32_t)), 0};
    const Room room = {calloc(n, sizeof(int32_t)), malloc(sizeof(int32_t) * (size_t)n), malloc(sizeof(int32_t) * (size_t)n)};
    int fine = g.to && g.many && room.shared && room.met && room.stack;
    for (int64_t i = 0; fine && i < m; i++) fine = added(&g, edges[2 * i], edges[2 * i + 1]);
    int64_t at = 0, squares_at = -1, pieces_at = -1;
    int squares_in = 0, pieces_in = 0;
    for (int k = 0; fine && k < marks; k++) {
        int64_t *here = told + (size_t)k * TOLD, *of = degrees + (size_t)k * most_links;
        for (; fine && at < changes && when[at] <= upto[k]; at++) {
            const int32_t *v = who + 5 * at;
            if (step[v[0]] > 0) fine = added(&g, v[1], v[2]);
            else if (step[v[0]] < 0) fine = dropped(&g, v[1], v[2]);
            else fine = dropped(&g, v[1], v[2]) && dropped(&g, v[3], v[4]) && added(&g, v[1], v[3]) && added(&g, v[2], v[4]);
        }
        here[LINKS] = g.links;
        here[CHANGES] = at;
        if (asked[k] & SHAPES) {
            if (squares_at == at) {
                memcpy(here + SQUARES, told + (size_t)squares_in * TOLD + SQUARES, sizeof(int64_t) * (BESIDE - SQUARES + 1));
                memcpy(of, degrees + (size_t)squares_in * most_links, sizeof(int64_t) * most_links);
            } else {
                squares_told(&g, &room, here);
                for (int x = 0; x < n; x++) of[g.many[x] < most_links ? g.many[x] : most_links - 1]++;
            }
            squares_at = at;
            squares_in = k;
            if (here[SQUARES] < 0) fine = 0;
        }
        if (asked[k] & WHOLE) {
            if (pieces_at == at) memcpy(here + PIECES, told + (size_t)pieces_in * TOLD + PIECES, 2 * sizeof(int64_t));
            else pieces_told(&g, &room, here);
            pieces_at = at;
            pieces_in = k;
        }
    }
    free(g.to);
    free(g.many);
    free(room.shared);
    free(room.met);
    free(room.stack);
    return fine;
}
