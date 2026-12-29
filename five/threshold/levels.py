"""Build a nondecreasing lower bound on credit per chain. See README.md."""
from bisect import bisect_left
from math import lcm
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "long"))
import packing
from packing import W, require

STOP = 10**9
DIVISOR = 1024


def extra(path=HERE / "long.txt"):
    """Three additional choices. Each puts weight at every start that fits."""
    data = iter(path.read_text(encoding="ascii").splitlines())
    groups = []
    for expected in [4182, 6798, 9788]:
        require(int(next(data)) == expected, "group size")
        rows = []
        prev = 0
        for _ in range(expected):
            u, a = map(int, next(data).split())
            require(prev < u and packing.smooth(u) and 0 < a <= W, "extra row")
            prev = u
            rows.append((u, "192B", 188, 1, a))
        # A full period of starts has length 188 for the 192B test.
        packing.periodic(192, 0, rows)
        groups.append(rows)
    require(next(data, None) is None, "trailing data")
    return groups


def positions(rows, kinds):
    credit = sum(u * kinds[key][1] * a for u, key, z, a in rows)
    return lambda L: credit


def repeat(L, u, width, m, e):
    """Number of starts, including partial last blocks."""
    room = L - u * (width - 1)
    if room <= 0:
        return 0
    q, rem = divmod(room, u * (width - 4))
    t, f = divmod(rem, u * e)
    return u * (q * m + min(t, m)) + (min(f, u) if t < m else 0)


def periodic(rows, kinds):
    """Precompute the piecewise-linear part from full periods of starts."""
    denominator = lcm(*(m for u, key, m, e, a in rows))
    ramps = []
    terms = []
    for u, key, m, e, a in rows:
        width, c, _ = kinds[key]
        if m == width - 4:
            require(e == 1, "full period")
            ramps.append((u * (width - 1), a * c * (denominator // m)))
        else:
            terms.append((u, width, m, e, a * c))
    breaks, slopes, costs = [], [0], [0]
    for b, w in sorted(ramps):
        breaks.append(b)
        slopes.append(slopes[-1] + w)
        costs.append(costs[-1] + w * b)

    def gain(L):
        j = bisect_left(breaks, L)
        y = (slopes[j] * L - costs[j]) // denominator
        return y + sum(repeat(L, u, width, m, e) * w // m for u, width, m, e, w in terms)

    return gain


def staircase(bands, groups, kinds, stop=STOP, divisor=DIVISOR):
    """All loads and fits must be checked before passing the bands here."""
    plans = [(positions if t == "P" else periodic)(r, kinds) for t, x, y, r in bands]
    more = [periodic(r, kinds) for r in groups]
    credit = 0
    jumps = []
    for i, (tag, x, y, rows) in enumerate(bands):
        if x >= stop:
            break
        options = [plans[i], *more]
        for j in (i - 1, i + 1):
            if 0 <= j < len(bands) and bands[j][0] == "R":
                options.append(plans[j])
        L = x
        while L < min(stop, y or stop):
            v = max(f(L) for f in options)
            if v > credit:
                jumps.append((L, v - credit))
                credit = v
            L += max(1, L // divisor)
    require(jumps and jumps[0][0] == 186, "first length")
    require(all(b > a and v > 0 for (a, u), (b, v) in zip(jumps, jumps[1:])), "steps")
    return jumps


def levels():
    lines = packing.PLAN.read_text(encoding="ascii").splitlines()
    packing.verify(lines, verbose=False)
    return staircase(list(packing.bands(lines)), extra(), packing.KINDS)


if __name__ == "__main__":
    t = perf_counter()
    a = levels()
    print("Positive jumps", len(a), "last", a[-1], "seconds", round(perf_counter()-t, 1))
