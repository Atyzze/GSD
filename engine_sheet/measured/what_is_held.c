#include "quiet_moves.c"

void gsd_what_is_held(int n, int m, const int *edges, const double *coupling, const double *degree_change, const double *degree_size, double beta, int cold, const double *mix, double locality, long *told) {
    Graph *g = opened(n, m, edges, coupling, degree_change, degree_size, beta, cold, mix, locality, 1);
    rebuild(g, 1, 0);
    double seen[4096];
    int values = 0;
    memset(told, 0, sizeof(long) * 7);
    for (long i = 0; i < g->count; i++) {
        told[g->moves[i].kind == SWAP]++;
        int k = 0;
        while (k < values && seen[k] != g->moves[i].change) k++;
        if (k == values && values < 4096) seen[values++] = g->moves[i].change;
    }
    told[2] = values;
    for (int j = 0; j < m; j++) {
        told[3] = fmax(told[3], g->loss[j][SQUARES]);
        told[4] = fmax(told[4], g->loss[j][TRIANGLES]);
    }
    for (int i = 0; i < n; i++) told[5] = fmax(told[5], g->degree[i]);
    told[6] = (long)m * (m - 1);
    closed(g);
}
