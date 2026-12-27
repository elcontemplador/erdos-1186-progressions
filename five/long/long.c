/* Build this file only. Both generators and both completions are included. */
#include "../other5.c"
#include "first.c"
#include "line.c"
#include "tilt.c"
#include "special.c"
#include "shield.c"
#include <limits.h>

_Static_assert(CHAR_BIT == 8 && sizeof(U) == 8 && sizeof(S) == 4 && sizeof(B) == 16,
               "Require 8, 32, 64 and 128 bit types");

/* Group the 93-letter words by eight bits of the first fourteen after
   normalization. Each record contains the full word and its hit count.
   Both 188-site completions take the generator records directly.
   The 192-site completion uses the normalized records from this routine. */
typedef struct {
    U a, b;
} Item;
_Static_assert(sizeof(Item) == 16, "packed record");
static int valid(Item x) { return !(x.b & UINT64_C(0x00fffffff0000000)) && (x.b >> 56) <= 5; }
static unsigned bucket(Item x) { return (unsigned)(x.b >> 15) & 255; }

EXPORT U group93(int central, U n, const U *input, Item *data, U *freq) {
    if ((central != 0 && central != 1) || n > 100000000)
        return UINT64_MAX;
    for (int k = 0; k < 256; k++)
        freq[k] = 0;
    Item *tmp = malloc((size_t)(1 + 2 * n) * sizeof(Item));
    if (!tmp)
        return UINT64_MAX;
    U total = 0;
    for (U i = 0; i < n; i++) {
        U lo = input[2 * i], hi = input[2 * i + 1];
        B a = lo | ((B)(hi & 0x1fffffff) << 64);
        B r = central ? reverse_bits(a, 93) : a;
        if ((hi >> 56) > 5 || ((hi >> 48) & 255) != (a != r) ||
            (hi & UINT64_C(0x0000ffffe0000000)) || (central ? ((a >> 46) & 1) : ((a >> 92) & 1)))
            goto invalid;
        for (int rev = 0; rev < 1 + (a != r); rev++) {
            B v = rev ? r : a;
            if (v >> 92)
                v ^= ((B)1 << 93) - 1;
            Item p = {(U)v, (U)(v >> 64) | (hi & UINT64_C(0xff00000000000000))};
            if (!valid(p))
                goto invalid;
            tmp[total++] = p;
            freq[bucket(p)]++;
        }
    }
    U offsets[256];
    offsets[0] = 0;
    for (int i = 1; i < 256; i++)
        offsets[i] = offsets[i - 1] + freq[i - 1];
    for (U i = 0; i < total; i++)
        data[offsets[bucket(tmp[i])]++] = tmp[i];
    free(tmp);
    return total;
invalid:
    free(tmp);
    return UINT64_MAX;
}
static int compare93(const void *p, const void *q) {
    const Item *x = p, *y = q;
    if (x->b != y->b)
        return x->b < y->b ? -1 : 1;
    return (x->a > y->a) - (x->a < y->a);
}
EXPORT int sort93(Item *data, U n, int index) {
    if (index < 0 || index >= 256)
        return 0;
    qsort(data, n, sizeof(Item), compare93);
    for (U i = 0; i < n; i++) {
        if (!valid(data[i]) || bucket(data[i]) != (unsigned)index)
            return 0;
        if (i && compare93(data + i - 1, data + i) >= 0)
            return 0;
    }
    return 1;
}
