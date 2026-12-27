"""Independent check of the weighted packing, conditional on the finite tests.

Recount periodic overlaps on a circle. For positions use a heap of
active intervals with inclusive right endpoints. For the reward use only
finite lengths and monotonicity of the number of window starts.
"""

from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
from heapq import heappop, heappush
from math import lcm
from pathlib import Path
import sys

UNITS = 100000000
MULT = lcm(*range(1, 191))
SCALE = 10**40
# A second transcription. A bonus is expressed as a total price at 44.
VALUES = {
    "186": (8, 2),
    "187": (9, 2),
    "188": (10, 2),
    "190": (11, 2),
    "192": (12, 2),
    "194": (14, 2),
    "188B": (12, 4),
    "192B": (15, 3),
}
prime = [i for i in range(2, 46) if all(i % d for d in range(2, i))]
density = Fraction(1)
for p in prime:
    density *= Fraction(p - 1, p)


def ensure(condition, name):
    if not condition:
        raise ValueError(name)


def term(row):
    u, name, *items = row.split()
    u = int(u)
    e = u
    ensure(e >= 1, "stride")
    for d in range(45, 1, -1):
        while e % d == 0:
            e //= d
    ensure(e == 1 and name in VALUES, "smooth part or tag")
    values = list(map(int, items))
    credit, price = VALUES[name]
    a = values.pop()
    ensure(1 <= a <= UNITS, "numerator")
    return u, int(name[:3]), credit, price, a, values


def lines(stream):
    group = None
    for line in stream:
        if not line.strip():
            continue
        if line.split()[0].isdigit():
            ensure(group is not None, "missing header")
            group[-1].append(term(line))
        else:
            if group is not None:
                yield group
            tag, left, right = line.split()
            ensure(tag in ("P", "R"), "header")
            group = tag, int(left), int(right), []
    if group is not None:
        yield group


def mass(x, y):
    # Floor of the total mass without the prime-density factor.
    a, b = x * (x - 1), y * (y - 1)
    return SCALE * (b - a) // (2 * a * b)


def batches(x, y, rows):
    all_intervals = defaultdict(list)
    earned = 0
    for u, n, c, h, w, params in rows:
        (a,) = params
        # The last window starts at a+u-1.
        end = a + u - 1 + u * (n - 1)
        ensure(a >= 0 and end < x, "outside chain")
        earned += w * c * u
        for d in range(1, 46):
            v = u * d
            all_intervals[v].append((a, end - 4 * v, w * (h if d == 44 else 2)))
    for v, items in all_intervals.items():
        total = 0
        active = []
        for start, end, cost in sorted(items):
            while active and active[0][0] < start:
                total -= heappop(active)[1]
            heappush(active, (end, cost))
            total += cost
            ensure(total <= 2 * UNITS, ("overlap", v, start))
    return earned * mass(x, y) * MULT


@lru_cache(maxsize=None)
def ring(n, m, e):
    period = n - 4
    ensure(min(m, e) > 0 and e * m <= period, "spacing")
    marked = [0] * period
    for i in range(m):
        marked[i * e] = 1
    # For each possible phase take the final n-4d candidate starts.
    sums = [0]
    for b in marked + marked:
        sums.append(sums[-1] + b)
    return [max(sums[t + n - 4 * d] - sums[t] for t in range(period)) for d in range(1, 46)]


def starts(L, u, n, m, e):
    # In order along the full chain, the subchain index stays fixed
    # for u starts. A period comprises (n-4)*u potential starts.
    available = L - u * (n - 1)
    if available <= 0:
        return 0
    blocks, tail = divmod(available, (n - 4) * u)
    groups, rest = divmod(tail, e * u)
    return blocks * m * u + min(groups, m) * u + (min(u, rest) if groups < m else 0)


def periodic(x, y, rows, resolution):
    # Stop at a finite length even in the final band.
    if y == 0:
        y = 4096 * x
    checks = defaultdict(int)
    sites = []
    cur = x
    while cur < y:
        nxt = min(y, cur + max(1, cur // resolution))
        sites.append((cur, mass(cur, nxt)))
        cur = nxt
    gain = 0
    for u, n, c, h, w, p in rows:
        m, e = p
        counts = ring(n, m, e)
        portion = (MULT // m) * w
        for j, cnt in enumerate(counts, 1):
            checks[j * u] += portion * cnt * (h if j == 44 else 2)
        gain += portion * c * sum(starts(L, u, n, m, e) * value for L, value in sites)
    ensure(all(t <= 2 * UNITS * MULT for t in checks.values()), "periodic load")
    return gain


def check(stream, resolution=256):
    last = 186
    rewards = 0
    for tag, x, y, rows in lines(stream):
        ensure(x == last and x >= 186 and (y > x or y == 0 and tag == "R") and rows, "chain range")
        last = y
        if tag == "R":
            rewards += periodic(x, y, rows, resolution)
        else:
            rewards += batches(x, y, rows)
    ensure(last == 0, "no tail")
    result = density * rewards / (SCALE * MULT * UNITS)
    print("Finite lower sum in units of 10^-15", int(result * 10**15))
    ensure(10**15 * result >= 101031571653 and 9900 * result > 1, "target")
    return result


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("plan.txt")
    with path.open(encoding="ascii") as f:
        check(f)
