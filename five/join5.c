/* Export all 93-term fixed classes from a list of 89-term prefixes. */
#include "seeds5.c"
/* Restrict the terminal extension from length 92 to steps through 22.
   This agrees with append in other5.c when the overall cutoff is 45. */
static void extend(Engine *engine, int n, word lo, word hi, int left) {
    engine->counts[8 * n + 3 - left]++;
    if (n == 93) {
        if (engine->used < engine->max) {
            engine->data[engine->used * 2] = lo;
            engine->data[engine->used * 2 + 1] = hi | ((word)(3 - left) << 56);
        }
        engine->used++;
        return;
    }
    mask zero, one;
    flags(n, lo, hi, &zero, &one);
    const mask active = (1u << 22) - 1;
    word next = (hi << 1) | (lo >> 63);
    int cost = __builtin_popcount(zero & active);
    if (cost <= left)
        extend(engine, n + 1, lo << 1, next, left - cost);
    cost = __builtin_popcount(one & active);
    if (cost <= left)
        extend(engine, n + 1, (lo << 1) | 1, next, left - cost);
}
API word extend93(word count, const word *seeds, word *out, word size, word *nodes) {
    Engine engine = {out, nodes, size, 0, 93, 3};
    for (word row = 0; row < count; row++) {
        word a = seeds[2 * row + 1];
        if ((a >> 56) > 3 || (a & UINT64_C(0x00ffffffff000000)))
            return UINT64_MAX;
        extend(&engine, 89, seeds[2 * row], a & 0xffffff, 3 - (int)(a >> 56));
    }
    return engine.used;
}
