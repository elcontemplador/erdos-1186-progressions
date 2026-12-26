#ifndef FIVE_SEEDS_IMPLEMENTED
#define FIVE_SEEDS_IMPLEMENTED
/* Enumerate the first parity of a 2-colouring. No numerical optimization.
   The most recent symbol is the low bit. Each extraction represents one
   preceding position per possible step. */
#include <stdint.h>
#include <stddef.h>
#ifdef __BMI2__
#include <immintrin.h>
static inline uint32_t compress_bits(uint64_t u, uint64_t m) {
    return (uint32_t)_pext_u64(u, m);
}
#else
static inline uint32_t compress_bits(uint64_t u, uint64_t m) {
    uint32_t ans = 0, v = 1;
    while (m) {
        uint64_t bit = m & -m;
        if (u & bit)
            ans |= v;
        m -= bit;
        v <<= 1;
    }
    return ans;
}
#endif
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
typedef uint64_t word;
typedef uint32_t mask;

typedef struct {
    word *data, *counts, max, used;
    int length, limit;
} Engine;

static inline mask m2(word lo) { return compress_bits(lo, UINT64_C(0xaaaaaaaaaaaa)); }
static inline mask m3(word lo) { return compress_bits(lo, UINT64_C(0x4924924924924924)); }
static inline mask m4(word lo) { return compress_bits(lo, UINT64_C(0x8888888888888888)); }

static inline void flags(int n, word lo, word hi, mask *zero, mask *one) {
    mask active = (1u << (n >> 2)) - 1;
    mask a = (mask)lo, b = m2(lo), c = m3(lo), d = m4(lo);
    if (n >= 68) {
        c |= compress_bits(hi, UINT64_C(0x92)) << 21;
        d |= compress_bits(hi, UINT64_C(0x88888888)) << 16;
    }
    *one = (a & b & c & d) & active;
    *zero = ~(a | b | c | d) & active;
}

API word inspect5(int n, word lo, word hi) {
    if (n < 0 || n > 96)
        return UINT64_MAX;
    mask zero, one;
    flags(n, lo, hi, &zero, &one);
    return ((word)one << 32) | zero;
}

static void grow(Engine *engine, int n, word lo, word hi, int left) {
    engine->counts[8 * n + engine->limit - left]++;
    if (n == engine->length) {
        if (engine->used < engine->max) {
            engine->data[engine->used * 2] = lo;
            engine->data[engine->used * 2 + 1] = hi | ((word)(engine->limit - left) << 56);
        }
        engine->used++;
        return;
    }
    mask zero, one;
    flags(n, lo, hi, &zero, &one);
    word next = (hi << 1) | (lo >> 63);
    int cost = __builtin_popcount(zero);
    if (cost <= left)
        grow(engine, n + 1, lo << 1, next, left - cost);
    cost = __builtin_popcount(one);
    if (cost <= left)
        grow(engine, n + 1, (lo << 1) | 1, next, left - cost);
}

API word seeds5(int n, int limit, int initial, word pattern, word *data, word max,
                word *counts) {
    if (n < 1 || n > 96 || limit < 0 || limit > 7 || initial < 1 || initial > n ||
        initial > 32 || (pattern >> initial) != 0)
        return UINT64_MAX;
    int used = 0;
    for (int h = 1; 4 * h < initial; h++)
        for (int j = 0; j + 4 * h < initial; j++) {
            word same = 1;
            for (int k = 1; k <= 4; k++)
                same &= 1 - (((pattern >> j) ^ (pattern >> (j + k * h))) & 1);
            used += (int)same;
        }
    Engine engine = {data, counts, max, 0, n, limit};
    if (used <= limit)
        grow(&engine, initial, pattern, 0, limit - used);
    return engine.used;
}
#endif
