/* Through seven hits with both extreme sites free of hits. */
#include "../seeds5.c"
typedef struct {
    Engine p;
    int costs[100][24];
    int l[100];
} Shield;
/* Hits added by installing the bit at site n. */
static inline int shield_cost(const Shield *s, int n, mask x) {
    int q = 0;
    while (x) {
        q += s->costs[n][__builtin_ctz(x)];
        x &= x - 1;
    }
    return q;
}
static void shield_step(Shield *s, int n, word lo, word hi, int left, int money) {
    for (;; n++) {
        s->p.counts[n * 8 + s->p.limit - left]++;
        if (n == s->p.length) {
            if (left >= 0) {
                if (s->p.used < s->p.max) {
                    s->p.data[2 * s->p.used] = lo;
                    s->p.data[2 * s->p.used + 1] = hi | ((word)(s->p.limit - left) << 56);
                }
                s->p.used++;
            }
            return;
        }
        mask z, o;
        flags(n, lo, hi, &z, &o);
        hi = (hi << 1) | (lo >> 63);
        lo <<= 1;
        if (!left || money < s->l[n]) {
            if (z && o)
                return;
            if (!(z | o))
                shield_step(s, n + 1, lo, hi, left, money);
            lo |= (o == 0);
            continue;
        }
        int a = __builtin_popcount(z), b = __builtin_popcount(o);
        int c = a <= left ? shield_cost(s, n, z) : money + 1;
        int d = b <= left ? shield_cost(s, n, o) : money + 1;
        if (c <= money) {
            if (d > money) {
                left -= a;
                money -= c;
                continue;
            }
            shield_step(s, n + 1, lo, hi, left - a, money - c);
        } else if (d > money)
            return;
        lo |= 1;
        left -= b;
        money -= d;
    }
}
API word shield(int n, int goal, int ramp, int stride, int initial, word head, word *buf, word max,
                word *stats) {
    if (n > 97 || n < initial || initial > 31 || initial < 2 || (head >> initial) || ramp < 0 ||
        stride < 0 || (goal < 0 || goal > 7) || ramp > 500 || stride > 500 || !(ramp + stride))
        return UINT64_MAX;
    Shield s = {0};
    s.p = (Engine){buf, stats, max, 0, n, goal};
    int base = ramp + stride;
    int left = goal, money = goal * base;
    for (int j = 0; j < n; j++) {
        s.l[j] = 100000;
        for (int h = 1; 4 * h <= j && h <= 24; h++) {
            int diff = n - 1 - 2 * (j - 2 * h);
            int raw = diff < -ramp ? -ramp : diff > ramp ? ramp : diff;
            int c = base + raw + ((diff > 0) - (diff < 0)) * stride;
            if (j == 4 * h || j == n - 1 || h > 22)
                c = 8 * base;
            s.costs[j][h - 1] = c;
            if (c < s.l[j])
                s.l[j] = c;
            if (j < initial) {
                int fixed = (head >> (initial - 1 - j)) & 1, good = 1;
                for (int v = 1; v <= 4; v++)
                    if (((int)(head >> (initial - 1 - j + h * v)) & 1) != fixed)
                        good = 0;
                if (good) {
                    left--;
                    money -= c;
                }
            }
        }
    }
    if (left >= 0 && money >= 0)
        shield_step(&s, initial, head, 0, left, money);
    return s.p.used;
}
