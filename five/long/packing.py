"""Verify the window weights using only integers.
The finite inequalities are inputs. See FINITE.md and WEIGHTED.md.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from math import lcm, prod
from pathlib import Path
import sys

W = 10**8
S = 10**27
PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
DENSITY = Fraction(prod(p - 1 for p in PRIMES), prod(PRIMES))
# Width, guaranteed hits in the local inequality, bonus at step 44 in halves.
KINDS = {
    "186": (186, 8, 0),
    "187": (187, 9, 0),
    "188": (188, 10, 0),
    "190": (190, 11, 0),
    "192": (192, 12, 0),
    "194": (194, 14, 0),
    "188B": (188, 12, 2),
    "192B": (192, 15, 1),
}
PLAN = Path(__file__).with_name("plan.txt")


def require(ok, where):
    if not ok:
        raise ArithmeticError(where)


def smooth(u):
    if u < 1:
        return False
    for p in PRIMES:
        while u % p == 0:
            u //= p
    return u == 1


def bands(lines):
    block = None
    for num, line in enumerate(lines, 1):
        a = line.split()
        if not a:
            continue
        if a[0] in ("R", "P"):
            if block is not None:
                yield block
            t, x, y = a
            block = t, int(x), int(y), []
        else:
            require(block is not None and len(a) == (5 if block[0] == "R" else 4), ("format", num))
            u, k = int(a[0]), a[1]
            require(k in KINDS and smooth(u), ("multiplier or type", num))
            data = tuple(map(int, a[2:]))
            require(0 < data[-1] <= W, ("weight", num))
            block[3].append((u, k, *data))
    if block is not None:
        yield block


def position(x, y, rows):
    # The charge on a test of step v changes only at an endpoint.
    require(y > x, "finite position band")
    events = defaultdict(Counter)
    reward = 0
    for u, k, z, a in rows:
        L, b, extra = KINDS[k]
        require(0 <= z <= x - u * L, ("batch does not fit", x, u, k, z))
        reward += a * u * b
        for j in range(1, 46):
            v = u * j
            cost = a * (2 + extra * (j == 44))
            events[v][z] += cost
            events[v][z + u * (L - 4 * j)] -= cost
    for v, row in events.items():
        total = 0
        for t, delta in sorted(row.items()):
            total += delta
            require(0 <= total <= 2 * W, ("position load", x, v, t, total))
        require(total == 0, "unbalanced endpoints")
    lo = x * (x - 1)
    hi = y * (y - 1)
    return S * reward * (hi - lo) // (2 * hi * lo)


def ramp(d, t):
    # Sum (l-d)_+/((l-1)l(l+1)) over l<t, numerator and denominator.
    if not t:
        return 1, 2 * d
    if t <= d + 1:
        return 0, 1
    return (t - d - 1) * (t - d), 2 * d * t * (t - 1)


def segment(d, x, y):
    a, b = ramp(d, x)
    c, e = ramp(d, y)
    return S * (c * b - a * e) // (b * e)


def window(x, y, u, L, m, e):
    if m == L - 4:
        return segment(u * (L - 1), x, y)
    require(y > x, "tail must use full periods")
    value = 0
    for i in range(m):
        d = u * (L - 1 + i * e)
        while d + 1 < y:
            value += max(0, segment(d, x, y) - segment(d + u, x, y) - 1)
            d += u * (L - 4)
    return value


def periodic(x, y, rows):
    require(
        all(0 < m <= 190 and e >= 1 and m * e <= KINDS[k][0] - 4 for u, k, m, e, a in rows),
        ("period", x),
    )
    multiple = lcm(*(m for u, k, m, e, a in rows))
    costs = Counter()
    reward = 0
    for u, k, m, e, a in rows:
        L, b, extra = KINDS[k]
        scale = a * (multiple // m)
        for j in range(1, 46):
            load = min(m, (L - 4 * j + e - 1) // e)
            costs[u * j] += load * scale * (2 + extra * (j == 44))
        reward += a * b * window(x, y, u, L, m, e) // m
    require(max(costs.values()) <= 2 * W * multiple, ("periodic load", x))
    return reward


def verify(lines, verbose=True):
    counts = Counter()
    terms = Counter()
    total = 0
    expected = 186
    for typ, x, y, rows in bands(lines):
        require(x == expected and x >= 186 and (y > x or y == 0) and rows, ("band", x, y))
        expected = y
        counts[typ] += 1
        terms.update(r[1] for r in rows)
        total += (position if typ == "P" else periodic)(x, y, rows)
    require(expected == 0, "last band")
    bound = DENSITY * total / (S * W)
    if verbose:
        print("Bands", dict(counts), "rows", sum(terms.values()), dict(terms))
        print("Lower bound using the local tests", bound)
        print("Floor in units of 10^-15", int(bound * 10**15))
    require(bound >= Fraction(101173486604, 10**15) > Fraction(1, 9900), "target")
    return bound


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else PLAN
    with path.open(encoding="ascii") as f:
        verify(f)
