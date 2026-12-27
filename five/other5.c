/* Conditional enumeration of the free parity of a two-colouring.
   Each parity has up to 98 fixed, 98 free positions. All positions are zero-based. */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>
#include "seeds5.c"

typedef __uint128_t Bits;
typedef struct {
    int pos, side, left;
    Bits bit, earlier, later;
    mask internal;
} Stage;
typedef struct {
    int nf, nr, fixed, stop, goal, extra, cap, q;
    Bits all, a, future[98][2], before[98][2];
    word triples[98][2];
    Stage st[98];
    word *out, size, found, nodes, *stats;
} Context;

static inline Bits flag(int i) { return (Bits)1 << i; }
static inline int bit_index(Bits a) {
    return (word)a ? __builtin_ctzll((word)a) : 64 + __builtin_ctzll((word)(a >> 64));
}
static inline int cnt(Bits a) {
    return __builtin_popcountll((word)a) + __builtin_popcountll((word)(a >> 64));
}
static inline int more(Bits a, int lim) {
    return lim == 0 ? a != 0 : lim == 1 ? (a & (a - 1)) != 0 : cnt(a) > lim;
}

/* Place the central index first. Extend an interval, one end at a time. */
static void stages(Context *c) {
    int n = c->nr;
    int L = (n - 1) / 2, R = L - 1;
    Bits used = 0;
    c->all = flag(n) - 1;
    for (int k = 0; k < n; k++) {
        Stage *s = &c->st[k];
        s->left = L;
        s->side = ((k & 1) == 0 && k > 0);
        s->pos = s->side ? --L : ++R;
        s->earlier = used;
        s->bit = flag(s->pos);
        used |= s->bit;
        s->later = used ^ c->all;
        int stop = k / 4;
        if (stop > c->stop / 2)
            stop = c->stop / 2;
        s->internal = (1u << stop) - 1;
    }
}

static void graph(Context *c) {
    int n = c->nr, m = c->nf;
    Bits adj[98][2] = {{0}};
    int rank[98];
    for (int k = 0; k < n; k++)
        rank[c->st[k].pos] = k;
    memset(c->triples, 0, sizeof(c->triples));
    for (int h = 1; h <= c->stop; h += 2) {
        int p = (h + c->fixed) / 2;     /* first free index in F,R,F,R,F */
        int r = (h + 1 - c->fixed) / 2; /* first fixed index in R,F,R,F,R */
        for (int v = 0; v <= 1; v++) {
            Bits a = v ? c->a : ~c->a;
            if (2 * h < m) {
                Bits starts = a & (a >> h) & (a >> (2 * h)) & (flag(m - 2 * h) - 1);
                for (; starts; starts &= starts - 1) {
                    int i = bit_index(starts) + p;
                    adj[i][v] |= flag(i + h);
                    adj[i + h][v] |= flag(i);
                }
            }
            if (2 * h < n) {
                Bits starts = ((a & (a >> h)) >> r) & (flag(n - 2 * h) - 1);
                for (; starts; starts &= starts - 1) {
                    int i = bit_index(starts);
                    int k = rank[i] > rank[i + 2 * h] ? rank[i] : rank[i + 2 * h];
                    c->triples[k][v] |= UINT64_C(1) << (h - 1);
                }
            }
        }
    }
    for (int k = 0; k < n; k++) {
        const Stage *s = c->st + k;
        for (int v = 0; v <= 1; v++) {
            Bits t = adj[s->pos][v];
            c->before[k][v] = (t & s->earlier) >> s->left;
            c->future[k][v] = t & s->later;
        }
    }
}

static inline word second(Bits x) {
    return compress_bits((word)x, UINT64_C(0xaaaaaaaaaaaaaaaa)) |
           ((word)compress_bits((word)(x >> 64), UINT64_C(0xaaaaaaaa)) << 32);
}
static inline mask third(Bits x) {
    return m3((word)x) | (compress_bits((word)(x >> 64), UINT64_C(0x92)) << 21);
}
static inline mask fourth(Bits x) {
    return m4((word)x) | (compress_bits((word)(x >> 64), UINT64_C(0x88888888)) << 16);
}

/* bad[v] marks future positions with an earlier neighbour of colour v
   in a binary constraint of colour v. Multiple obligations at one
   position are charged separately when it is actually assigned. */
static void visit(Context *c, int k, Bits f, Bits b, Bits bad0, Bits bad1, int total,
                  int mixed) {
    c->nodes++;
    if (k == c->nr) {
        if (c->found < c->size) {
            word *o = c->out + 4 * c->found;
            o[0] = (word)c->a;
            o[1] = (word)(c->a >> 64);
            o[2] = (word)f;
            o[3] = (word)(f >> 64);
        }
        c->found++;
        return;
    }
    const Stage *s = c->st + k;
    Bits x = s->side ? f : b;
    word r2 = second(x);
    mask r3 = third(x), r4 = fourth(x);
    Bits z0 = bad0 & ~s->bit, z1 = bad1 & ~s->bit;
    for (int v = 0; v < 2; v++) {
        word pair = v ? ((word)x & r2) : ~((word)x | r2);
        int binary = cnt(c->before[k][v] & (v ? f : ~f));
        int spent = binary + __builtin_popcountll(pair & c->triples[k][v]);
        if (spent > mixed)
            continue;
        int internal =
            __builtin_popcount(((mask)pair) & (v ? (r3 & r4) : ~(r3 | r4)) & s->internal);
        int t = total - spent - internal;
        if (t < 0)
            continue;
        int m = mixed - spent;
        if (m > t)
            m = t;
        Bits p = z0, q = z1;
        if (v)
            q |= c->future[k][1];
        else
            p |= c->future[k][0];
        if (more(p & q, m))
            continue;
        Bits l = s->side ? ((f << 1) | (unsigned)v) : f | ((Bits)v << k);
        Bits r = s->side ? b | ((Bits)v << k) : ((b << 1) | (unsigned)v);
        visit(c, k + 1, l, r, p, q, t, m);
    }
}

static void append(Context *c, Bits a, int n, int used) {
    if (used > c->cap || 2 * used + c->extra > c->goal)
        return;
    if (n == c->nf) {
        word *row = c->stats + 4 * used;
        row[0]++;
        c->q = used;
        c->a = a;
        graph(c);
        word prev = c->found;
        c->nodes = 0;
        visit(c, 0, 0, 0, 0, 0, c->goal - used, c->goal - 2 * used - c->extra);
        row[1] += c->nodes;
        row[2] += c->found - prev;
        row[3] += c->found != prev;
        return;
    }
    mask z, o;
    flags(n, (word)a, (word)(a >> 64), &z, &o);
    mask active = (1u << (c->stop / 2)) - 1;
    append(c, a << 1, n + 1, used + __builtin_popcount(z & active));
    append(c, (a << 1) | 1, n + 1, used + __builtin_popcount(o & active));
}

API word other5(int n, int fixed, int goal, int cutoff, int cap, int extra, int initial,
                word count, const word *seeds, word size, word *out, word *stats) {
    if (n > 195 || n < 10 || fixed < 0 || fixed > 1 || goal < 0 || goal > 24 || cutoff < 1 ||
        cutoff > 48 || cap < 0 || cap > 7 || extra < 0 || extra > 1 || initial < 1 ||
        initial > (n + 1 - fixed) / 2)
        return UINT64_MAX;
    Context *c = calloc(1, sizeof(Context));
    if (!c)
        return UINT64_MAX;
    c->nf = (n + 1 - fixed) / 2;
    c->nr = n - c->nf;
    c->fixed = fixed;
    c->goal = goal;
    c->stop = cutoff;
    c->extra = extra;
    c->cap = cap;
    c->out = out;
    c->size = size;
    c->stats = stats;
    stages(c);
    for (word i = 0; i < count; i++) {
        word high = seeds[2 * i + 1];
        Bits a = ((Bits)(high & UINT64_C(0x3ffffffff)) << 64) | seeds[2 * i];
        if (a >> initial) {
            free(c);
            return UINT64_MAX;
        }
        append(c, a, initial, (int)(high >> 56));
    }
    word ans = c->found;
    free(c);
    return ans;
}
