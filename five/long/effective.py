"""Finite version of the step/position packing. See EFFECTIVE.md.

Requires the same finite colour inequalities as packing.py. It checks the
loads there first, then bounds the error for every n >= 10**13.
"""

from fractions import Fraction
from math import gcd

from audit_pack import starts
import packing as p

END = 10**9
SCALE = 10**30
BASE = 10**13
MAIN = Fraction(101137092683, 10**15)


def discrepancy():
    # The discrepancy is linear between jumps. Check both one-sided
    # values at each jump over a period, including the two endpoints.
    seen = 0
    worst = 0
    for j in range(1, 211):
        worst = max(worst, abs(210 * seen - 48 * j))
        seen += int(gcd(j, 210) == 1)
        worst = max(worst, abs(210 * seen - 48 * j))
    p.require((seen, worst) == (48, 318), "discrepancy on one period")
    p.require(p.PRIMES[:4] == (2, 3, 5, 7) and len(p.PRIMES) == 14, "primes")
    p.require(2 * 2**10 * worst < 3102 * 210, "discrepancy bound")
    return worst


def steps(lines):
    last = 186
    for tag, x, y, rows in p.bands(lines):
        p.require(x == last and x < END, "intervals")
        limit = min(y or END, END)
        if tag == "P":
            total = sum(u * a * p.KINDS[key][1] for u, key, z, a in rows)
            yield x, limit, total
        else:
            terms = [(u, *p.KINDS[key][:2], m, e, a) for u, key, m, e, a in rows]
            left = x
            while left < limit:
                right = min(limit, left + max(1, left // 1024))
                # Round down for each row in units of 1/W per chain.
                total = sum(
                    starts(left, u, width, m, e) * c * a // m
                    for u, width, c, m, e, a in terms
                )
                yield left, right, total
                left = right
        last = limit
        if limit == END:
            break
    p.require(last == END, "cutoff")


def check():
    disc = discrepancy()
    lines = p.PLAN.read_text(encoding="ascii").splitlines()
    p.verify(lines, verbose=False)
    previous = value = variation = count = 0
    edge = 186
    for left, right, credit in steps(lines):
        p.require(left == edge < right and credit >= 0, "chain lengths")
        lo = left * (left - 1)
        hi = right * (right - 1)
        value += SCALE * credit * (hi - lo) // (2 * lo * hi)
        variation += (abs(credit - previous) + left - 1) // left
        previous = credit
        edge = right
        count += 1
    p.require(edge == END, "last jump")
    variation += (previous + END - 1) // END
    lower = p.DENSITY * value / (p.W * SCALE)
    p.require(lower >= MAIN and variation < 407 * p.W, "finite inputs")
    p.require(MAIN - Fraction(3102 * 407, BASE) > Fraction(1, 9900), "finite bound")
    print("Maximum discrepancy at 210 scale", disc, "intervals", count)
    print("Lower main term at scale 10^15", int(lower * 10**15))
    print("Upper variation at scale 10^8", variation)
    print("Lower bound n^2/9900 for n >=", BASE, "assuming the local inequalities")


if __name__ == "__main__":
    check()
