/* Completion for N positions with the even or odd positions fixed.
   If odd, a virtual fixed position immediately before index 0 is
   omitted by the boundary masks. */
#include "central.c"
typedef struct {
    int length, step, budget, start, offset, fend;
    S pair[96][2], triple[96][2];
    S even[96], next2[96][2], next3[96][2], last3[96][2];
    U *output, capacity, found, visited;
    B pattern;
    Walk masks;
} Line;
static inline int smaller(int a, int b) { return a < b ? a : b; }
static inline S ones(int k) { return k > 0 ? (1u << k) - 1 : 0; }

static B reverse_bits(B a, int n) {
    B r = 0;
    for (int j = 0; j < n; j++, a >>= 1)
        r = (r << 1) | (a & 1);
    return r;
}
static int internal_hits(B a, int n, int step) {
    int count = 0;
    for (int d = 1; d <= step / 2 && 4 * d < n; d++) {
        B changes = a ^ (a >> d);
        B c = changes | (changes >> d);
        c |= c >> (2 * d);
        B hits = (~c) & (((B)1 << (n - 4 * d)) - 1);
        count += __builtin_popcountll((U)hits) + __builtin_popcountll((U)(hits >> 64));
    }
    return count;
}
/* Bit g refers to step 2g+1. If j is the last free position,
   the fixed indices j-g and j-3g-1 occur in both mixed shapes.
   For a binary constraint, the final fixed index is j+g+1. */
static void weights(Line *s, B a, B r) {
    int n = s->length;
    int lo = s->offset, hi = s->fend;
    int steps = (s->step + 1) / 2;
    for (int j = 0; j < n; j++) {
        B x = r >> (hi - 1 - j);
        S left = (S)x;
        S far = pull((U)(x >> 1), UINT64_C(0x9249249249249249)) | (((S)(x >> 67) & 1u) << 22);
        S right = (S)(a >> (j + 1));
        S both = left & far, neither = ~(left | far);
        int k = j - s->start;
        S mb = ones(smaller(steps, smaller((k + 1) / 2, smaller((j + 2 - lo) / 3, hi - 1 - j))));
        S mt = ones(smaller(steps, (k + 2) / 4));
        s->pair[j][0] = mb & neither & ~right;
        s->pair[j][1] = mb & both & right;
        s->triple[j][0] = mt & neither;
        s->triple[j][1] = mt & both;
        /* Binary restrictions with j first now involve the fixed
           positions j-g,j+g+1,j+3g+2. Ternaries with j in the
           middle use j-g,j+g+1 and a previous free position. */
        B z = a >> (j + 2);
        S end = pull((U)z, UINT64_C(0x9249249249249249)) | (((S)(z >> 66) & 1u) << 22);
        S b2 = ones(smaller(steps, smaller(j + 1 - lo, (hi - j) / 3)));
        S b3 = ones(smaller(steps, smaller((k + 1) / 2, (n - j) / 2)));
        s->next2[j][0] = b2 & ~(left | right | end);
        s->next2[j][1] = b2 & left & right & end;
        s->next3[j][0] = b3 & ~(left | right);
        s->next3[j][1] = b3 & left & right;
        /* Last installation in a free triple from the left. */
        S b4 = ones(smaller(steps, (n - j + 1) / 4));
        s->last3[j][0] = b4 & ~(right | end);
        s->last3[j][1] = b4 & right & end;
    }
}

static inline U scatter(S value) {
#ifdef __BMI2__
    return _pdep_u64(value, UINT64_C(0x5555555555555555));
#else
    U result = 0;
    for (int i = 0; i < 23; i++)
        if (value & (1u << i))
            result |= (U)1 << (2 * i);
    return result;
#endif
}
static void line(Line *s, int k, B x, int left, int mixed, U blue, U red) {
    s->visited++;
    int split = s->length - s->start;
    if (k == split)
        x = reverse_bits(x, k);
    if (k == s->length) {
        x = reverse_bits(x, k);
        if (s->found < s->capacity) {
            U *p = s->output + 4 * s->found;
            p[0] = (U)s->pattern;
            p[1] = (U)(s->pattern >> 64);
            p[2] = (U)x;
            p[3] = (U)(x >> 64);
        }
        s->found++;
        return;
    }
    int switched = k >= split;
    int j = switched ? s->length - 1 - k : k + s->start;
    /* x has the most recent free bit in its low position.
       Gather distances 2g+1 and 4g+2 for the mixed tests. */
    S one = pull((U)x, UINT64_C(0x5555555555555555));
    S two =
        pull((U)x, UINT64_C(0x2222222222222222)) | (pull((U)(x >> 64), UINT64_C(0x22222222)) << 16);
    S price_free[2];
    price(&s->masks, x, s->even[k], price_free, price_free + 1);
    for (int v = 0; v <= 1; v++) {
        S before = v ? one : ~one;
        S pair = before & (switched ? s->next2[j][v] : s->pair[j][v]);
        S triple = before & (v ? two : ~two) & (switched ? s->last3[j][v] : s->triple[j][v]);
        int m = __builtin_popcount(pair) + __builtin_popcount(triple);
        if (m > mixed)
            continue;
        int cost = m + __builtin_popcount(price_free[v]);
        if (cost > left)
            continue;
        int room = smaller(left - cost, mixed - m);
        if (switched) {
            line(s, k + 1, (x << 1) | v, left - cost, room, 0, 0);
            continue;
        }
        U restriction = scatter(s->next2[j][v] | (before & s->next3[j][v]));
        U p = (blue >> 1) | (v ? 0 : restriction);
        U r = (red >> 1) | (v ? restriction : 0);
        if (__builtin_popcountll(p & r) > room)
            continue;
        line(s, k + 1, (x << 1) | v, left - cost, room, p, r);
    }
}

/* The low bit comes first in fixed words. Enumerate orientations
   of the initial word, then extend by the remaining high bits. */
EXPORT U straight_ext(int N, int fixed, int initial, int step, int budget, int strict, int maxq,
                      U count, const U *entries, U *out, U capacity, U *stats) {
    if (N < 6 || N > 192 || fixed < 0 || fixed > 1 || step < 1 || step > 45 || budget < 0 ||
        budget > 16 || strict < 0 || strict > 1 || maxq < 0 || maxq > 7)
        return UINT64_MAX;
    int nf = (N + 1 - fixed) / 2, n = N - nf;
    if (initial > nf || initial < 3 || nf - initial > 6)
        return UINT64_MAX;
    Line s = {0};
    s.length = n;
    s.step = step;
    s.budget = budget;
    s.start = n / 3;
    s.offset = fixed;
    s.fend = nf + fixed;
    s.output = out;
    s.capacity = capacity;
    setup(&s.masks, step / 2);
    for (int j = 0; j < n; j++)
        s.even[j] = ones(smaller(j / 4, step / 2));
    for (U i = 0; i < count; i++) {
        U low = entries[2 * i], high = entries[2 * i + 1];
        B a = ((B)(high & UINT64_C(0xffffffffffff)) << 64) | low;
        if (a >> initial)
            return UINT64_MAX;
        B r = reverse_bits(a, initial);
        int q0 = internal_hits(a, initial, step);
        if (q0 != high >> 56 || ((high >> 48) & 255) != (a != r) || q0 > 7)
            return UINT64_MAX;
        if (2 * q0 + strict > budget || q0 > maxq)
            continue;
        for (int rev = 0; rev <= 1; rev++) {
            for (int tail = 0; tail < (1 << (nf - initial)); tail++) {
                B word = a | ((B)tail << initial);
                int q = internal_hits(word, nf, step);
                if (2 * q + strict > budget || q > maxq)
                    continue;
                s.pattern = word;
                weights(&s, word << fixed, reverse_bits(word, nf));
                s.visited = 0;
                U saved = s.found;
                line(&s, 0, 0, budget - q, budget - 2 * q - strict, 0, 0);
                stats[3 * q]++;
                stats[3 * q + 1] += s.visited;
                stats[3 * q + 2] += s.found - saved;
            }
            if (a == r)
                break;
            B t = a;
            a = r;
            r = t;
        }
    }
    return s.found;
}
