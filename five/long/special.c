/* Seven internal hits, at least one of prescribed step h0.
   The first such hit costs zero, later ones have cost base.
   Reflection changes the sign of the other hit displacements. */
#include "../seeds5.c"
typedef struct {
    Engine p;
    mask special;
    int base;
    int costs[100][24];
    int l[100];
} SpecialSearch;
/* Hits added by installing the bit at site n. */
static inline int special_price(const SpecialSearch *s, int n, mask x) {
    int q = 0;
    while (x) {
        q += s->costs[n][__builtin_ctz(x)];
        x &= x - 1;
    }
    return q;
}
static void special_step(SpecialSearch *s, int n, word lo, word hi, int left, int money, int need) {
    for (;; n++) {
        if (!left && need)
            return;
        s->p.counts[n * 8 + s->p.limit - left]++;
        if (n == s->p.length) {
            if (!left && !need) {
                if (s->p.used < s->p.max) {
                    s->p.data[2 * s->p.used] = lo;
                    s->p.data[2 * s->p.used + 1] = hi;
                }
                s->p.used++;
            }
            return;
        }
        mask z, o;
        flags(n, lo, hi, &z, &o);
        z &= 0x3fffffu;
        o &= 0x3fffffu;
        hi = (hi << 1) | (lo >> 63);
        lo <<= 1;
        if (!left || (!need && money < s->l[n]) ||
            (need && left == 1 && ((z | o) & s->special) == 0)) {
            if (z && o)
                return;
            if (!(z | o))
                special_step(s, n + 1, lo, hi, left, money, need);
            lo |= (o == 0);
            continue;
        }
        int a = __builtin_popcount(z), b = __builtin_popcount(o);
        int c = a <= left ? special_price(s, n, z) : money + 1;
        int d = b <= left ? special_price(s, n, o) : money + 1;
        int v = need && (z & s->special), w = need && (o & s->special);
        if (v && a <= left)
            c -= s->base;
        if (w && b <= left)
            d -= s->base;
        if (c <= money) {
            if (d > money) {
                left -= a;
                money -= c;
                need -= v;
                continue;
            }
            special_step(s, n + 1, lo, hi, left - a, money - c, need - v);
        } else if (d > money)
            return;
        lo |= 1;
        left -= b;
        money -= d;
        need -= w;
    }
}
API word special7(int n, int special, int ramp, int stride, int initial, word head, word *buf,
                  word max, word *stats) {
    if (n > 96 || n < initial || initial > 31 || initial < 2 || (head >> initial) || ramp < 0 ||
        stride < 0 || (special <= 0 || special > 22) || ramp > 500 || stride > 500 ||
        !(ramp + stride))
        return UINT64_MAX;
    int goal = 7;
    SpecialSearch s = {0};
    s.p = (Engine){buf, stats, max, 0, n, goal};
    int base = ramp + stride;
    int left = goal, money = (goal - 1) * base, need = 1;
    s.base = base;
    s.special = 1u << (special - 1);
    for (int j = 0; j < n; j++) {
        s.l[j] = 100000;
        for (int h = 1; 4 * h <= j && h <= 22; h++) {
            int diff = n - 1 - 2 * (j - 2 * h);
            int raw = diff < -ramp ? -ramp : diff > ramp ? ramp : diff;
            int c = base + raw + ((diff > 0) - (diff < 0)) * stride;
            if (h == special)
                c = base;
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
                    if (need && h == special) {
                        money += base;
                        need = 0;
                    }
                }
            }
        }
    }
    if (left >= 0 && money >= 0)
        special_step(&s, initial, head, 0, left, money, need);
    return s.p.used;
}
