/* Independent census of candidate parity classes for three terminal lengths.
   A worker owns one prefix. No original search data or C sources are used. */
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
#if defined(__BMI2__)
#include <immintrin.h>
#endif
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif

typedef uint64_t U64;
typedef __uint128_t Wide;
typedef uint32_t Mask;

enum { MAX_WIDTH = 96, MAX_STEP = 22, CREDIT = 7 };

typedef struct {
    U64 *data;
    U64 capacity;
    U64 filled;
    U64 *totals;
    int width;
    int cut;
    int radius;
    Mask allowed[MAX_WIDTH+1];
    unsigned char charge[MAX_WIDTH][MAX_STEP];
    int minimum[MAX_WIDTH];
    U64 span2, span3, span4, rest4;
} Walk;

/* The k-th low bit of gather(x,m) is x at the k-th set bit of m. */
static inline Mask gather(U64 x, U64 mask) {
#if defined(__BMI2__)
    return (Mask)_pext_u64(x, mask);
#else
    Mask out = 0;
    for (Mask bit = 1; mask; mask &= mask - 1, bit <<= 1)
        if (x & (mask & -mask)) out |= bit;
    return out;
#endif
}

/* The price of a hit depends only on its centre. Prices in the two
   readings of a word sum to twice the unit, even on a flat part. */
static int value(const Walk *w, int width, int centre) {
    int t = width - 1 - 2*centre;
    int a = t < -w->radius ? -w->radius : t > w->radius ? w->radius : t;
    return w->radius + a;
}

static int choose(const Walk *w, int n, Wide x, int hits, int price) {
    if (n != w->width) {
        price = 0;
        for (int h = 1; h <= w->cut && 4*h < n; h++) {
            Wide different = x ^ (x >> h);
            Wide pair = different | (different >> h);
            Wide same = ~(pair | (pair >> (2*h))) & (((Wide)1 << (n - 4*h)) - 1);
            while (same) {
                int bit = (U64)same ? __builtin_ctzll((U64)same)
                                    : 64 + __builtin_ctzll((U64)(same >> 64));
                price += value(w, n, n - 1 - bit - 2*h);
                same &= same - 1;
            }
        }
    }
    if (price != hits*w->radius) return price < hits*w->radius;

    /* Break ties by the lexicographically earlier word after
       putting the first colour to zero in each reading. */
    unsigned last = (unsigned)x & 1;
    for (int i = 0; i < n; i++) {
        unsigned a = (x >> (n - 1 - i)) & 1;
        unsigned b = ((x >> i) & 1) ^ last;
        if (a != b) return a < b;
    }
    return 1;
}

static void record(Walk *w, int n, Wide x, int hits, int price) {
    if (!choose(w, n, x, hits, price)) return;
    if (w->filled >= w->capacity) {
        w->filled = UINT64_MAX;
        return;
    }
    U64 *row = w->data + 2*w->filled;
    row[0] = (U64)x;
    row[1] = (U64)(x >> 64) | ((U64)n << 32) | ((U64)hits << 40);
    w->totals[8*(w->width-n)+hits]++;
    w->filled++;
}

static inline int cost(const unsigned char *price, Mask steps) {
    int charge = 0;
    while (steps) {
        charge += price[__builtin_ctz(steps)];
        steps &= steps-1;
    }
    return charge;
}

/* Index 0 of x is the last colour placed. Steps are numbered from 1.
   For a new endpoint at n, bit h-1 tests the preceding four sites.
   Span 3 begins after two shifts, so all 22 selected bits fit. */
static inline void choices(const Walk *w, int n, Wide x, Mask *black, Mask *white) {
    Mask a = (Mask)x;
    Mask b = gather((U64)x, w->span2);
    Mask c = gather((U64)(x >> 2), w->span3);
    Mask d = gather((U64)x, w->span4) | (gather((U64)(x >> 64), w->rest4) << 16);
    Mask active = w->allowed[n];
    *black = active & ~(a | b | c | d);
    *white = active & a & b & c & d;
}

/* A step at the cutoff forbids the seven-hit case, while all smaller
   cases remain possible. Thus cap only decreases. Test either new colour. */
static void extend(Walk *w, int n, Wide x, int used, int cap, int spare) {
    for (;;) {
        w->totals[32+n]++;
        if (n >= w->width-3) {
            int diff = w->width - n;
            if (diff == 0 || (diff == 2 && used <= 5) || (diff == 3 && used <= 4))
                record(w, n, x, used, CREDIT*w->radius - spare);
            if (!diff) return;
        }
        Mask z, o;
        choices(w, n, x, &z, &o);
        if (used == cap || spare < w->minimum[n]) {
            if (z && o) return;
            if (!(z | o)) extend(w, n+1, 2*x, used, cap, spare);
            /* When neither colour costs anything, zero was visited
               by the recursive call. In that case continue with one. */
            x = 2*x + (o == 0);
        } else {
            int allow_zero = cap - (cap == 7 && (z >> (w->cut-1)));
            int allow_one = cap - (cap == 7 && (o >> (w->cut-1)));
            int left = used + __builtin_popcount(z);
            int right = used + __builtin_popcount(o);
            int a = left <= allow_zero ? spare - cost(w->charge[n],z) : -1;
            int b = right <= allow_one ? spare - cost(w->charge[n],o) : -1;
            if (b < 0) {
                if (a < 0) return;
                x *= 2;
                used = left;
                cap = allow_zero;
                spare = a;
            } else {
                if (a >= 0) extend(w,n+1,2*x,left,allow_zero,a);
                x = 2*x + 1;
                used = right;
                cap = allow_one;
                spare = b;
            }
        }
        n++;
    }
}

static void masks(Walk *w, int cut) {
    for (int h = 1; h <= cut; h++) {
        w->span2 |= (U64)1 << (2*h-1);
        w->span3 |= (U64)1 << (3*h-3);
        if (h <= 16) w->span4 |= (U64)1 << (4*h-1);
        else w->rest4 |= (U64)1 << (4*h-65);
    }
}

/* A direct entry point for checking the last-site test against scalar code. */
API U64 end_test(int n, int cut, U64 lo, U64 hi) {
    if (n < 0 || n > MAX_WIDTH || cut < 1 || cut > MAX_STEP)
        return UINT64_MAX;
    Walk w = {0};
    masks(&w, cut);
    int s = n/4 < cut ? n/4 : cut;
    w.allowed[n] = ((Mask)1 << s) - 1;
    Mask z, o;
    choices(&w, n, ((Wide)hi << 64) | lo, &z, &o);
    return ((U64)o << 32) | z;
}

API U64 cover(int width, int cut, int radius, int prefix, U64 root,
              U64 *data, U64 capacity, U64 *totals) {
    if (width > MAX_WIDTH || width < 9 || cut < 1 || cut > MAX_STEP ||
        radius < 5 || radius > 100 || prefix < 1 ||
        prefix > 30 || prefix > width-3 || root >> (prefix-1))
        return UINT64_MAX;
    Walk w = {0};
    w.data = data;
    w.capacity = capacity;
    w.totals = totals;
    w.width = width;
    w.cut = cut;
    w.radius = radius;
    masks(&w, cut);
    int hits = 0, cap = CREDIT, spare = CREDIT*w.radius;
    for (int i = 0; i < width; i++) {
        w.minimum[i] = INT_MAX;
        for (int h = 1; h <= cut && 4*h <= i; h++) {
            int a = value(&w, width, i-2*h);
            w.charge[i][h-1] = (unsigned char)a;
            if (a < w.minimum[i]) w.minimum[i] = a;
            w.allowed[i] |= (Mask)1 << (h-1);
            if (i < prefix) {
                int j = prefix-1-i;
                U64 mismatch = 0;
                for (int k = 1; k <= 4; k++)
                    mismatch |= (root >> j) ^ (root >> (j+k*h));
                if (!(mismatch & 1)) {
                    hits++;
                    if (h == cut) cap = 6;
                    spare -= a;
                }
            }
        }
    }
    if (hits <= cap && spare >= 0) extend(&w,prefix,root,hits,cap,spare);
    return w.filled;
}
