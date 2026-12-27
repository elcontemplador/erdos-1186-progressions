"""Follow the optional full cost-14 census of weighted.py through width 195."""

from collections import Counter
from extend import first, profile
from witness import hits


def append(s, cost, cap=14, cut=45):
    # Every newly created progression has its last site at the new bit.
    extra = [0, 0]
    for h in range(1, cut + 1):
        col = s[-h]
        if col == s[-2 * h] == s[-3 * h] == s[-4 * h]:
            extra[col - 48] += 1
            if min(extra) + cost > cap:
                return
    for bit, x in enumerate(extra):
        if cost + x <= cap:
            yield s + bytes([48 + bit]), cost + x


def follow(roots):
    totals = Counter()
    full = Counter()

    def descend(s, t):
        totals[len(s), t] += 1
        for w, c in append(s, t):
            n = len(w)
            if c != len(profile(w)):
                raise ArithmeticError(("new hit count", w))
            if n == 194:
                value = len(hits(w))
                full[value] += 1
                if value < 15:
                    raise ArithmeticError(("full 194", w, value))
            if n == 195:
                raise ArithmeticError(("truncated 195", w, c))
            descend(w, c)

    for s, cost in roots.items():
        if not isinstance(s, bytes) or len(s) != 192 or set(s) != {48, 49}:
            raise ArithmeticError("invalid root word")
        other = first(s[::-1])
        if first(s) != s or s > other or not 12 <= cost <= 14 or len(profile(s)) != cost:
            raise ArithmeticError("invalid root")
        descend(s, cost)
        if s != other:
            descend(other, cost)
    print("Root classes up to reflection and colour", len(roots))
    print("Oriented, up to colour, through 14 hits", sorted(totals.items()))
    print("Full counts at 194 among them", sorted(full.items()))
    return dict(totals), dict(full)


def long_steps(s):
    if len(s) != 192:
        raise ArithmeticError("expected length 192")
    return sum(
        s[i] == s[i + h] == s[i + 2 * h] == s[i + 3 * h] == s[i + 4 * h]
        for h in (46, 47)
        for i in range(192 - 4 * h)
    )


def ends(s, t, limit, table):
    # A cheap subword starts at offset 0, 1, 2, or 3. By reflection it
    # suffices to cover offsets 0 and 1. Both need two right extensions.
    if t > limit:
        return
    table[192, t] += 1
    for a, x in append(s, t, limit, 48):
        table[193, x] += 1
        for b, y in append(a, x, limit, 48):
            table[194, y] += 1
            yield from append(b, y, limit, 48)
            for c, z in append(b[::-1], y, limit, 48):
                yield c[::-1], z


def both_sides(roots):
    counts = Counter()
    for word, cost in roots.items():
        if not isinstance(word, bytes) or len(word) != 192 or set(word) != {48, 49}:
            raise ArithmeticError("invalid root word")
        other = first(word[::-1])
        if (
            first(word) != word
            or word > other
            or not 12 <= cost <= 14
            or len(profile(word)) != cost
        ):
            raise ArithmeticError("invalid root cost or orientation")
        total = cost + long_steps(word)
        for w in [word, other] if word != other else [word]:
            for answer, number in ends(w, total, 15, counts):
                raise ArithmeticError(("full 195", answer, number, len(hits(answer))))
    print("Both placements, visits through full cost 15", sorted(counts.items()))
    return dict(counts)
