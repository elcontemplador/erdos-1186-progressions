"""Verify the window weights and produce a lower bound for each chain.

The inequalities for individual windows are the hypotheses. See README.md.
No solutions of optimization problems are needed to check the weights.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import lzma
from math import lcm, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE / "windows.txt.xz"
STOP = 10**9
DIVISOR = 2048
W = 10**8
PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
DENSITY = Fraction(prod(p - 1 for p in PRIMES), prod(PRIMES))
# Width, guaranteed hits, and additional charges keyed by actual step.
# Step 46 has no basic charge, and all its prime factors are at most 43.
UNITS = 2*5*7*9*11
KINDS = {
    # Here only steps 1,...,44 are charged.
    **{str(w): (w, c, {45:-UNITS}) for w, c in
       [(178,1),(179,2),(180,3),(181,4),(183,5),(185,6)]},
    "186": (186, 8, {}), "187": (187, 9, {}), "188": (188, 10, {}),
    "190": (190, 11, {}), "192": (192, 12, {}), "194": (194, 14, {}),
    "188B": (188, 12, {44:UNITS}), "192B": (192, 15, {44:UNITS//2}),
    "193": (193, 13, {}), "195": (195, 15, {}), "195B": (195, 16, {44:UNITS//9}),
    "195S": (195, 16, {46:UNITS//2}), "196": (196, 16, {}),
    "196Q": (196, 17, {46:UNITS//2}), "196B": (196, 18, {44:UNITS//5}),
    "196C": (196, 18, {44:UNITS//7,27:UNITS*2//7}),
    "196S": (196, 18, {44:UNITS//7,46:UNITS*2//7}),
    "196V": (196, 18, {35:UNITS,46:UNITS}),
    "196N": (196, 18, {17:UNITS,46:UNITS}),
    "196M": (196, 18, {4:UNITS,46:UNITS}),
    "196D": (196, 18, {35:UNITS,27:UNITS}),
    "196E": (196, 18, {17:UNITS,27:UNITS}),
    "197": (197, 17, {}), "197B": (197, 18, {44:UNITS//11}),
    "197D": (197, 18, {27:UNITS//2}), "197S": (197, 18, {46:UNITS//2}),
    "198": (198, 18, {}), "236": (236, 19, {}), "312": (312, 20, {}),
}


def price(extra, j):
    return UNITS * (j <= 45) + extra.get(j, 0)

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



def inputs(level, gains=True):
    """Shorter versions ignore some of the information on long windows."""
    require(level in (15, 16, 17), "level")
    table = KINDS.copy()
    for k, (width, c, extra) in table.items():
        if width in (236,312):
            value = level + (2 + int(width==312) if gains else 1)
            table[k] = (width, value, extra)
        elif width >= 196 and level < 17:
            if level == 15:
                c = 16
            elif width >= 197 or extra:
                c = 17
            else:
                c = 16
            table[k] = (width, c, extra)
        target = table[k][1]
        require((178 <= width <= 198 or width in (236,312)) and 1 <= target <= 20, ("input", k))
        for j in range(1,47):
            p = price(extra, j)
            require(p >= 0 and (not p or (smooth(j) and 4*j < width)), ("step", k, j))
    return table


def position(x, rows, kinds):
    """Use all u starts from z to z+u-1. Intervals are half open."""
    events = defaultdict(Counter)
    reward = 0
    for u, k, z, a in rows:
        L, b, extra = kinds[k]
        require(0 <= z <= x - u * L, ("batch does not fit", x, u, k, z))
        reward += a * u * b
        for j in range(1, 47):
            v = u * j
            cost = a * price(extra, j)
            if cost:
                events[v][z] += cost
                events[v][z + u * (L - 4 * j)] -= cost
    for v, row in events.items():
        total = 0
        for t, delta in sorted(row.items()):
            total += delta
            require(0 <= total <= UNITS * W, ("position load", x, v, t, total))
        require(total == 0, "unbalanced endpoints")
    return (reward + W - 1) // W


def repeat(L, u, width, m, e):
    """Number of starts, including partial last blocks."""
    room = L - u * (width - 1)
    if room <= 0:
        return 0
    q, rem = divmod(room, u * (width - 4))
    t, f = divmod(rem, u * e)
    return u * (q * m + min(t, m)) + (min(f, u) if t < m else 0)


def periodic(rows, kinds):
    """Precompute the piecewise-linear part for rows using every start."""
    for u, k, m, e, a in rows:
        require(m >= 1 and e >= 1 and m * e <= kinds[k][0] - 4, ("spacing", k, m, e))
    den = lcm(*(m for u, k, m, e, a in rows))
    loads = Counter()
    ramps, terms = [], []
    for u, k, m, e, a in rows:
        width, c, extra = kinds[k]
        scale = a * (den // m)
        for j in range(1, 47):
            cost = price(extra, j)
            if cost:
                count = min(m, (width - 4*j + e - 1) // e)
                loads[u * j] += count * scale * cost
        if m == width - 4:
            require(e == 1, "full period")
            ramps.append((u * (width - 1), scale * c))
        else:
            terms.append((u, width, m, e, scale * c))
    require(max(loads.values()) <= UNITS * W * den, "periodic load")
    breaks, slopes, costs = [], [0], [0]
    for b, w in sorted(ramps):
        breaks.append(b)
        slopes.append(slopes[-1] + w)
        costs.append(costs[-1] + w * b)

    def gain(L):
        j = bisect_left(breaks, L)
        y = slopes[j] * L - costs[j]
        y += sum(repeat(L, u, width, m, e) * w for u, width, m, e, w in terms)
        return (y + W*den - 1) // (W*den)

    return gain


def levels(path=PLAN, level=17, divisor=DIVISOR, gains=True):
    """All positive jumps of the best integer bound obtained on any prefix."""
    kinds = inputs(level,gains)
    points, groups = {}, []
    used = Counter()
    expected = 178
    with lzma.open(path, "rt", encoding="ascii") as f:
        for typ, x, y, rows in bands(f):
            require(rows and x >= 178, "empty or short group")
            used.update(k for u, k, *other in rows)
            if typ == "P":
                require(x + 1 == y and x not in points, "position header")
                points[x] = position(x, rows, kinds)
            else:
                require(x == expected and (x < y or y == 0), "periodic header")
                groups.append((x, y, periodic(rows, kinds)))
                expected = y
    require(expected == 0 and divisor > 0, "end of schedule")
    print("Periodic and position choices", len(groups), len(points), "rows", sum(used.values()), flush=True)
    for i, (x, y, g) in enumerate(groups):
        options = [fn for _, _, fn in groups[max(0, i-1):i+2]]
        L = x
        while L < min(STOP, y or STOP):
            points[L] = max(points.get(L, 0), *(fn(L) for fn in options))
            L += max(1, L // divisor)
    jumps = []
    best = 0
    for L, value in sorted(points.items()):
        if value > best:
            jumps.append((L, value - best))
            best = value
    require(jumps and jumps[0] == (178, 1), "first jump")
    print("Positive jumps", len(jumps), "last", jumps[-1], "SHA-256", label(jumps), flush=True)
    return jumps


def label(jumps):
    return sha256("".join(f"{n} {h}\n" for n,h in jumps).encode("ascii")).hexdigest()


if __name__ == "__main__":
    levels()
