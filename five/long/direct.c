/* Standalone small reference search.  No production source included.
   A word is an array of 0/1 bytes.  Outputs are ASCII words, left to right. */
#include <stdint.h>

typedef uint64_t U;
#include <string.h>
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif
#define LIMIT 150000000ULL
typedef struct {
    int n, goal, d, e, special, shielded;
    unsigned char a[195];
    U max, count, visits, *stats;
    unsigned char *out;
} Ref;

static void emit(Ref *s) {
    if (s->count < s->max) {
        unsigned char *t = s->out + s->n * s->count;
        for (int i = 0; i < s->n; i++)
            t[i] = 48 + s->a[i];
    }
    ++s->count;
}

/* Each newly installed letter closes all progressions ending there.
   Keep the signed displacement sum z, adding the constant offset only
   when testing whether the remaining hits could absorb this displacement. */
static void fixed(Ref *s, int root, int j, int q, int z, int need) {
    if (s->visits > LIMIT)
        return;
    if (j >= root) {
        ++s->visits;
        s->stats[8 * j + q]++;
    }
    if (j == s->n) {
        if (s->shielded || (q == s->goal && z <= 0 && !need))
            emit(s);
        return;
    }
    int lo = j < root ? s->a[j] : 0, hi = j < root ? s->a[j] : 1;
    for (int v = lo; v <= hi; v++) {
        s->a[j] = (unsigned char)v;
        int nextq = q, nextz = z, invalid = 0, pending = need;
        for (int h = 1; h <= (s->shielded ? 24 : 22) && j >= 4 * h; h++) {
            if (s->a[j - h] != v || s->a[j - 2 * h] != v || s->a[j - 3 * h] != v ||
                s->a[j - 4 * h] != v)
                continue;
            if ((s->shielded ? (j == 4 * h || j == s->n - 1 || h > 22)
                             : (h == 22 && s->goal == 7 && !s->special)) ||
                ++nextq > s->goal) {
                invalid = 1;
                break;
            }
            if (h == 22 && s->special) {
                pending = 0;
                continue;
            }
            int first = j - 4 * h;
            int alignment = first + j - (s->n - 1);
            int mag = alignment < 0 ? -alignment : alignment;
            int charge = (mag > s->d ? s->d : mag) + s->e;
            if (alignment < 0)
                nextz += charge;
            if (alignment > 0)
                nextz -= charge;
        }
        if (!invalid && nextq + pending <= s->goal &&
            nextz <= (s->goal - nextq - pending) * (s->d + s->e))
            fixed(s, root, j + 1, nextq, nextz, pending);
    }
}

EXPORT U direct_tilt(int n, int goal, int d, int e, int b, const unsigned char *head,
                     unsigned char *out, U max, U *stats) {
    if (n != 96 || (goal != 6 && goal != 7 && goal != 8) || d < 0 || d > 500 || e < 0 || e > 500 ||
        b <= 0 || b > 31)
        return UINT64_MAX;
    for (int j = 0; j < b; j++)
        if (head[j] != 48 && head[j] != 49)
            return UINT64_MAX;
    Ref r = {.n = n,
             .goal = goal == 8 ? 7 : goal,
             .special = goal == 8,
             .d = d,
             .e = e,
             .max = max,
             .stats = stats,
             .out = out};
    for (int j = 0; j < b; j++)
        r.a[j] = head[j] - 48;
    fixed(&r, b, 0, 0, 0, r.special);
    return r.visits > LIMIT ? UINT64_MAX : r.count;
}

EXPORT U direct_shield(int n, int goal, int d, int e, int b, const unsigned char *head,
                       unsigned char *out, U max, U *stats) {
    if (n > 97 || n < b || goal < 0 || goal > 7 || d < 0 || d > 500 || e < 0 || e > 500 || b <= 0 ||
        b > 31)
        return UINT64_MAX;
    for (int j = 0; j < b; j++)
        if (head[j] != 48 && head[j] != 49)
            return UINT64_MAX;
    Ref r = {.n = n,
             .goal = goal,
             .shielded = 1,
             .d = d,
             .e = e,
             .max = max,
             .stats = stats,
             .out = out};
    for (int j = 0; j < b; j++)
        r.a[j] = head[j] - 48;
    fixed(&r, b, 0, 0, 0, 0);
    return r.visits > LIMIT ? UINT64_MAX : r.count;
}

/* All APs are generated from their original labels.  Free sites ordered
   greedily by the number of incident, nearly assigned constraints.
   No forward reservations or bit filters are used. */
typedef struct {
    int idx[5], n, mixed, colour;
} AP;
typedef struct {
    Ref s;
    int f, nfree, order[98], done[195], cap, strict;
    AP list[4800];
    int count, last[98][240], size[98];
} Completion;

static void complete(Completion *c, int k, int total, int slack) {
    if (c->s.visits > LIMIT)
        return;
    ++c->s.visits;
    if (k == c->nfree) {
        emit(&c->s);
        return;
    }
    int pos = c->order[k];
    for (int b = 0; b <= 1; b++) {
        c->s.a[pos] = (unsigned char)b;
        int ns = slack, nt = total;
        for (int h = 0; h < c->size[k]; h++) {
            const AP *t = c->list + c->last[k][h];
            if (t->colour >= 0 && t->colour != b)
                continue;
            int match = 1;
            for (int j = 0; j < t->n; j++) {
                if (c->s.a[t->idx[j]] != b) {
                    match = 0;
                    break;
                }
            }
            if (!match)
                continue;
            ns -= t->mixed;
            nt--;
            if (ns < 0 || nt < 0)
                break;
        }
        if (ns >= 0 && nt >= 0)
            complete(c, k + 1, nt, ns);
    }
}

EXPORT U direct_words(int n, int f, int goal, int cap, int strict, const unsigned char *seed,
                      unsigned char *out, U max, U *stat) {
    if ((n != 188 && n != 192 && n != 195) || (f != 0 && f != 1) || goal < 0 || goal > 24 ||
        cap < 0 || cap > 7 || strict < 0 || strict > 1)
        return UINT64_MAX;
    for (int j = 0; j < (n + 1 - f) / 2; j++)
        if (seed[j] != 48 && seed[j] != 49)
            return UINT64_MAX;
    /* The small controls use this routine serially. */
    static Completion c;
    memset(&c, 0, sizeof(c));
    c.f = f;
    c.s.n = n;
    c.s.max = max;
    c.s.out = out;
    for (int i = 0; i < n; i++) {
        if (i % 2 == f)
            c.s.a[i] = seed[i / 2] - 48;
        else
            c.nfree++;
    }
    int q = 0;
    for (int i = 0; i < n; i++)
        for (int h = 1; h <= (n == 195 ? 48 : 45) && i + 4 * h < n; h++) {
            AP x = {.colour = -1, .mixed = h % 2};
            int good = 1;
            for (int y = i; y <= i + 4 * h; y += h) {
                if (y % 2 == f) {
                    if (x.colour < 0)
                        x.colour = c.s.a[y];
                    else if (x.colour != c.s.a[y])
                        good = 0;
                } else
                    x.idx[x.n++] = y;
            }
            if (!good)
                continue;
            if (x.n == 0)
                q++;
            else {
                if (c.count >= 4800)
                    return UINT64_MAX;
                c.list[c.count++] = x;
            }
        }
    stat[0] = q;
    if (q > cap || 2 * q + strict > goal)
        return 0;
    for (int k = 0; k < c.nfree; k++) {
        int scores[195] = {0};
        for (int j = 0; j < c.count; j++) {
            AP *x = &c.list[j];
            int remaining = 0;
            for (int t = 0; t < x->n; t++)
                if (!c.done[x->idx[t]])
                    remaining++;
            for (int t = 0; t < x->n; t++)
                if (!c.done[x->idx[t]])
                    scores[x->idx[t]] += 1 << (15 - 3 * remaining);
        }
        int best = -1;
        for (int i = 1 - f; i < n; i += 2)
            if (!c.done[i] && (best < 0 || scores[i] > scores[best]))
                best = i;
        c.order[k] = best;
        c.done[best] = k + 1;
    }
    for (int j = 0; j < c.count; j++) {
        AP *x = &c.list[j];
        int end = 0;
        for (int t = 0; t < x->n; t++)
            if (c.done[x->idx[t]] > end)
                end = c.done[x->idx[t]];
        if (end <= 0 || c.size[end - 1] >= 240)
            return UINT64_MAX;
        c.last[end - 1][c.size[end - 1]++] = j;
    }
    complete(&c, 0, goal - q, goal - 2 * q - strict);
    stat[1] = c.s.visits;
    return c.s.visits > LIMIT ? UINT64_MAX : c.s.count;
}
