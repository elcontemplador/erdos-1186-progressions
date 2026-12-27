/* Alternate generation for odd lengths through 93. Start at an odd
   central interval with central bit 0. Grow by a pair of endpoints.
   Each word and its reversal are represented by a single leaf. */
#include <stdint.h>
#include <stddef.h>
#ifdef __BMI2__
#include <immintrin.h>
#endif
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif
typedef uint64_t U;
typedef __uint128_t B;
typedef unsigned S;

typedef struct {
    int length, limit, cut;
    U *buffer, capacity, leaves, *nodes;
    U step2, step3, below4, above4;
    S mask[95];
} Walk;

static inline S pull(U x, U m) {
#ifdef __BMI2__
    return (S)_pext_u64(x, m);
#else
    S a = 0;
    for (S j = 1; m; j <<= 1, m &= m - 1)
        if (x & (m & -m))
            a |= j;
    return a;
#endif
}

static void setup(Walk *w, int cut) {
    for (int h = 1; h <= cut; h++) {
        w->step2 |= (U)1 << (2 * h - 1);
        w->step3 |= (U)1 << (3 * h - 3);
        if (h <= 16)
            w->below4 |= (U)1 << (4 * h - 1);
        else
            w->above4 |= (U)1 << (4 * h - 65);
        for (int n = 4 * h; n <= 93; n++)
            w->mask[n] |= 1u << (h - 1);
    }
}

/* One bit per step. A monochromatic old quadruple will be charged
   if its colour is used for the adjacent new endpoint. */
static inline void price(const Walk *w, B x, S m, S *zero, S *one) {
    S a = (S)x;
    S b = pull((U)x, w->step2);
    S c = pull((U)(x >> 2), w->step3);
    S d = pull((U)x, w->below4) | (pull((U)(x >> 64), w->above4) << 16);
    *zero = m & ~(a | b | c | d);
    *one = m & a & b & c & d;
}

EXPORT U charges(int n, int cut, U l, U h) {
    if (n < 0 || n > 93 || cut < 1 || cut > 22)
        return UINT64_MAX;
    Walk w = {0};
    setup(&w, cut);
    S zero, one;
    price(&w, ((B)h << 64) | l, w.mask[n], &zero, &one);
    return ((U)one << 32) | zero;
}

static void pairs(Walk *w, int n, B x, B y, int settled, int spare) {
    w->nodes[n * 8 + w->limit - spare]++;
    if (n == w->length) {
        if (w->leaves < w->capacity) {
            U *p = w->buffer + 2 * w->leaves;
            p[0] = (U)x;
            p[1] = (U)(x >> 64) | ((U)settled << 48) | ((U)(w->limit - spare) << 56);
        }
        w->leaves++;
        return;
    }
    S m = w->mask[n];
    S l[2], r[2];
    price(w, x, m, l, l + 1);
    if (!spare && l[0] && l[1])
        return;
    price(w, y, m, r, r + 1);
    if (!spare && r[0] && r[1])
        return;
    /* Possible test involving both new endpoints. Its middle has
       colour 0. The other interior positions are h-1 from each end
       of the old interval. */
    int cross = 0;
    if ((n & 3) == 3 && n + 1 <= 4 * w->cut) {
        cross = !((x | y) & ((B)1 << (n / 4)));
    }
    B xl = x << 1, yr = y << 1;
    B far = (B)1 << (n + 1);
    for (int a = 0; a < 2; a++) {
        int left = spare - __builtin_popcount(l[a]);
        if (left < 0)
            continue;
        for (int b = settled ? 0 : a; b < 2; b++) {
            int rem = left - __builtin_popcount(r[b]) - (cross && !(a | b));
            if (rem >= 0)
                pairs(w, n + 2, xl | a | (b ? far : 0), yr | b | (a ? far : 0), settled | (a ^ b),
                      rem);
        }
    }
}

/* Up to length 61 all old positions and the two new ones fit
   in each of two reversed 64-bit words. Bits from steps > floor(n/4)
   are suppressed, so the top half of the 4h mask is unused. */
static inline void lowcost(const Walk *w, U x, S m, S *zero, S *one) {
    S a = (S)x;
    S b = pull(x, w->step2);
    S c = pull(x >> 2, w->step3);
    S d = pull(x, w->below4);
    *zero = m & ~(a | b | c | d);
    *one = m & a & b & c & d;
}

/* Once the charge is exhausted use only zero-priced pairs.
   An unsettled reversal is handled separately by the general walk. */
static void exhausted(Walk *w, int n, U x, U y) {
    while (n <= 61 && n < w->length) {
        w->nodes[n * 8 + w->limit]++;
        S z, o, p, q, m = w->mask[n];
        lowcost(w, x, m, &z, &o);
        if (z && o)
            return;
        lowcost(w, y, m, &p, &q);
        if (p && q)
            return;
        int cross = (n & 3) == 3 && n + 1 <= 4 * w->cut && !((x | y) & ((U)1 << (n / 4)));
        U hi = (U)1 << (n + 1), l = x << 1, r = y << 1;
        if ((z | o) && (p | q)) {
            if (cross && !(z | p))
                return;
            x = l | (z != 0) | (p ? hi : 0);
            y = r | (p != 0) | (z ? hi : 0);
            n += 2;
            continue;
        }
        if (!z) {
            if (!p && !cross)
                exhausted(w, n + 2, l, r);
            if (!q)
                exhausted(w, n + 2, l | hi, r | 1);
        }
        if (!o) {
            if (!p)
                exhausted(w, n + 2, l | 1, r | hi);
            if (!q)
                exhausted(w, n + 2, l | hi | 1, r | hi | 1);
        }
        return;
    }
    pairs(w, n, x, y, 1, 0);
}

static void compact(Walk *w, int n, U x, U y, int settled, int spare) {
    if (n > 61 || n == w->length) {
        pairs(w, n, x, y, settled, spare);
        return;
    }
    if (!spare && settled) {
        exhausted(w, n, x, y);
        return;
    }
    w->nodes[n * 8 + w->limit - spare]++;
    S m = w->mask[n], l[2], r[2];
    lowcost(w, x, m, l, l + 1);
    lowcost(w, y, m, r, r + 1);
    int cross = (n & 3) == 3 && n + 1 <= 4 * w->cut && !((x | y) & ((U)1 << (n / 4)));
    U far = (U)1 << (n + 1);
    int ca = __builtin_popcount(r[0]), cb = __builtin_popcount(r[1]);
    int t = spare - __builtin_popcount(l[0]);
    if (t >= ca + cross)
        compact(w, n + 2, x << 1, y << 1, settled, t - ca - cross);
    if (t >= cb)
        compact(w, n + 2, (x << 1) | far, (y << 1) | 1, 1, t - cb);
    t = spare - __builtin_popcount(l[1]);
    if (settled && t >= ca)
        compact(w, n + 2, (x << 1) | 1, (y << 1) | far, 1, t - ca);
    if (t >= cb)
        compact(w, n + 2, (x << 1) | far | 1, (y << 1) | far | 1, settled, t - cb);
}

/* Canonical orientation has its first unequal pair (inside to
   outside) equal to 0 on the left and 1 on the right. */
EXPORT U middle(int n, int initial, int cut, int limit, U core, U *buf, U capacity, U *nodes) {
    if (!(n & 1) || !(initial & 1) || n > 93 || initial > n || initial < 1 || initial > 31 ||
        cut < 1 || cut > 22 || limit < 0 || limit > 7 || (core >> initial))
        return UINT64_MAX;
    int c = initial / 2;
    if ((core >> c) & 1)
        return 0;
    int settled = 0;
    for (int i = 1; i <= c; i++) {
        if (((core >> (c - i)) ^ (core >> (c + i))) & 1) {
            if ((core >> (c - i)) & 1)
                return 0;
            settled = 1;
            break;
        }
    }
    U rev = 0;
    for (int i = 0; i < initial; i++)
        rev = (rev << 1) | ((core >> i) & 1);
    int cost = 0;
    for (int h = 1; h <= cut && 4 * h < initial; h++) {
        U y = core;
        for (int k = 1; k <= 4; k++)
            y &= core >> (h * k);
        U z = ~core;
        for (int k = 1; k <= 4; k++)
            z &= ~core >> (h * k);
        cost += __builtin_popcountll((y | z) & (((U)1 << (initial - 4 * h)) - 1));
    }
    if (cost > limit)
        return 0;
    Walk w = {n, limit, cut, buf, capacity, 0, nodes, 0, 0, 0, 0, {0}};
    setup(&w, cut);
    compact(&w, initial, core, rev, settled, limit - cost);
    return w.leaves;
}
