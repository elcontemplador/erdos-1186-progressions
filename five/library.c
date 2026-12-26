/* Build this file only. Both generators and both completions are included.
   An optional census compares the two sorted lists exactly. */
#include "other5.c"
#include "join5.c"
#include "suffix5.c"
#include <limits.h>

_Static_assert(CHAR_BIT == 8 && sizeof(U) == 8 && sizeof(S) == 4 && sizeof(B) == 16,
               "Require 8, 32, 64 and 128 bit types");

typedef struct {
    U lo, hi;
} Record;
_Static_assert(sizeof(Record) == 16, "packed comparison");

static int cmp(const void *p, const void *q) {
    const Record *a = p, *b = q;
    if (a->hi != b->hi)
        return a->hi < b->hi ? -1 : 1;
    return (a->lo > b->lo) - (a->lo < b->lo);
}

EXPORT int arrange(Record *data, U n) {
    qsort(data, n, sizeof(Record), cmp);
    for (U i = 0; i < n; i++) {
        U top = data[i].hi;
        if ((top >> 56) > 3 || (top & UINT64_C(0x00fffffff0000000)))
            return 0;
        if (i && cmp(data + i - 1, data + i) >= 0)
            return 0;
    }
    return 1;
}

EXPORT int equal_records(const Record *a, const Record *b, U n) {
    return memcmp(a, b, n * sizeof(Record)) == 0;
}

/* Given middle-out canonical classes, emit both orientations up to colour
   exchange. Keep the high letter zero and q in the high byte. */
EXPORT U normalize(const U *in, U n, Record *out, U space) {
    U count = 0;
    B mask = ((B)1 << 93) - 1;
    for (U i = 0; i < n; i++) {
        U lo = in[2 * i], hi = in[2 * i + 1];
        B a = lo | ((B)(hi & 0x1fffffff) << 64);
        B r = reverse_bits(a, 93);
        if ((hi >> 56) > 3 || ((hi >> 48) & 255) != (a != r) || ((a >> 46) & 1))
            return UINT64_MAX;
        for (int rev = 0; rev < 1 + (a != r); rev++) {
            if (count == space)
                return UINT64_MAX;
            B b = rev ? r : a;
            if ((b >> 92) & 1)
                b ^= mask;
            out[count++] = (Record){(U)b, (U)(b >> 64) | (hi & UINT64_C(0xff00000000000000))};
        }
    }
    return count;
}

/* Positive control with relative steps through 44 and q at most 2. */
EXPORT U up_to_two(U *in, U n) {
    U r = 0;
    for (U i = 0; i < n; i++) {
        if ((in[2 * i + 1] >> 56) <= 2) {
            in[2 * r] = in[2 * i];
            in[2 * r + 1] = in[2 * i + 1];
            r++;
        }
    }
    return r;
}
