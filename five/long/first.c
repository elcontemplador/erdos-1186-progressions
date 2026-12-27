/* Independent census of words with at most five internal hits.
   The first bit is zero. Append one letter at the low end.
   A step of 23 is deliberately excluded even at length 93. */
#include "../seeds5.c"

static void single_end(Engine *p, int n, word lo, word hi, int left) {
    for (;;) {
        p->counts[8 * n + p->limit - left]++;
        if (n == p->length) {
            if (p->used < p->max) {
                p->data[2 * p->used] = lo;
                p->data[2 * p->used + 1] = hi | ((word)(p->limit - left) << 56);
            }
            p->used++;
            return;
        }
        mask z, o;
        flags(n, lo, hi, &z, &o);
        z &= 0x3fffffu;
        o &= 0x3fffffu;
        hi = (hi << 1) | (lo >> 63);
        lo <<= 1;
        if (!left) {
            if (z && o)
                return;
            if (!(z | o))
                single_end(p, n + 1, lo, hi, 0);
            lo |= (o == 0);
        } else {
            int a = __builtin_popcount(z), b = __builtin_popcount(o);
            if (a <= left) {
                if (b > left) {
                    left -= a;
                    n++;
                    continue;
                }
                single_end(p, n + 1, lo, hi, left - a);
            } else if (b > left)
                return;
            lo |= 1;
            left -= b;
        }
        n++;
    }
}

API word first93(int n, int limit, int initial, word head, word *data, word max, word *counts) {
    if (n < 1 || n > 93 || limit < 0 || limit > 5 || initial < 1 || initial > n || initial > 30 ||
        (head >> initial))
        return UINT64_MAX;
    int hits = 0;
    for (int h = 1; 4 * h < initial; h++) {
        word delta = head ^ (head >> h);
        word two = delta | (delta >> h);
        word valid = ((word)1 << (initial - 4 * h)) - 1;
        hits += __builtin_popcountll(valid & ~(two | (two >> (2 * h))));
    }
    Engine p = {data, counts, max, 0, n, limit};
    if (hits <= limit)
        single_end(&p, initial, head, 0, limit - hits);
    return p.used;
}
