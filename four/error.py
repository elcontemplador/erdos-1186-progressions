"""Direct integration bound for errors of the midpoint quadratic form."""

from exact import F, P
from functools import lru_cache


@lru_cache(None)
def crossings(h, i, g):
    # Offset a uniform within the first cell, b within the second.
    # An indicator for the earliest endpoint differs from its centre
    # value only if a weighted sum of these offsets crosses its boundary.
    if not i:
        return F(0)
    k = (i * g) // h
    total = F()
    for j in range(max(0, k - 4), k + 5):
        z = abs((2 * j + 1) * h - 2 * i * g)
        if z >= h + 2 * i:
            continue
        if z <= h:
            total += F(h + i - z, 2 * (h + i))
        else:
            total += F((h + 2 * i - z) ** 2, 8 * i * (h + i))
    return total * (2 if g == 0 else 1)


def error(N, A, M):
    data = A.tolist()
    total = F()
    for h in (1, 2, 3):
        q = M * h
        for i in range(4 - h):
            j = 3 - h - i
            fam = 1 if h == 2 else 2 if h == 3 or i == 1 else 0
            c = data[fam]
            smooth = jump = F()
            for g in range((q + 2) // 3 + 1):
                # If an actual pair is possible, its gap is at most h/3.
                # Nonnegative extension past 1/3 is taken constant.
                lo = min(N, max(0, (g - 1) * 3 * N // q))
                hi = min(N, ((g + 1) * 3 * N + q - 1) // q)
                peak = max(c[lo : hi + 1])
                slope = max((abs(c[k + 1] - c[k]) * 3 * N for k in range(lo, hi)), default=0)
                count = M - g
                for l in (i, j):
                    count -= max(0, (2 * l * g - h + 2 * h - 1) // (2 * h))
                count = max(0, count)
                mul = 2 if g else 1
                smooth += F(mul * count * slope, 3 * q)
                if i or j:
                    jump += mul * peak * (crossings(h, i, g) + crossings(h, j, g))
            denom = 2 * h * M * M * P
            total += (smooth + jump) / denom
    return total
