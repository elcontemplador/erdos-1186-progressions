"""Independent recount of the length-188 list and all its cheap extensions."""

from collections import Counter
import witness

FLIP = bytes.maketrans(b"01", b"10")
EXPECTED = {
    (188, 10): 354237,
    (188, 11): 3694664,
    (189, 10): 128,
    (189, 11): 771676,
    (190, 11): 9106,
    (191, 11): 20,
}


def profile(s):
    # Bits run in reverse order here. Common starts are unchanged in number.
    w = int(s, 2)
    n = len(s)
    result = []
    for h in range(1, 46):
        x = w ^ (w >> h)
        x |= x >> h
        x |= x >> (2 * h)
        hits = (~x & ((1 << (n - 4 * h)) - 1)).bit_count()
        if hits:
            result.extend([h] * hits)
    return tuple(result)


def inside(s):
    v = int(s, 2)
    q = 0
    for h in range(1, 23):
        a = v ^ (v >> h)
        a |= a >> h
        q += (~(a | (a >> (2 * h))) & ((1 << (len(s) - 4 * h)) - 1)).bit_count()
    return q


def extend(s, steps, hist, profiles):
    n = len(s)
    c = len(steps)
    if c < witness.TARGET[n]:
        raise ArithmeticError(("smaller colouring", s, steps))
    if n == 188 and c + steps.count(44) < 12:
        raise ArithmeticError(("step 44", s, steps))
    hist[n, c] += 1
    if profiles is not None:
        profiles[n, tuple(sorted(steps))] += 1
    if n == 192:
        return
    charges = [[], []]
    for h in range(1, 46):
        if s[-h] == s[-2 * h] == s[-3 * h] == s[-4 * h]:
            charges[s[-h] - 48].append(h)
            if c + min(len(charges[0]), len(charges[1])) > 11:
                return
    for b in (0, 1):
        more = charges[b]
        if c + len(more) <= 11:
            extend(s + bytes([48 + b]), steps + tuple(more), hist, profiles)


def first(s):
    return s.translate(FLIP) if s[0] == 49 else s


def analyze(words, profiles=None, verbose=True):
    hist = Counter()
    for s in words:
        if len(s) != 188 or s[-2] != 48 or not set(s) <= set(b"01"):
            raise ArithmeticError("completion format")
        steps = profile(s)
        c = len(steps)
        q = inside(s[::2])
        r = sum(h % 2 == 0 for h in steps) - q
        if q > 5 or c > 11 or c + q - r > 11:
            raise ArithmeticError(("false completion", s))
        a, b = first(s), first(s[::-1])
        if q > r or (q == r and a > b):
            continue
        extend(a, steps, hist, profiles)
        if b != a:
            extend(b, steps, hist, profiles)
    if hist != EXPECTED:
        raise ArithmeticError(("extension totals", hist))
    if verbose:
        print("Oriented cheap colourings up to colour exchange", sorted(hist.items()))
    return hist


if __name__ == "__main__":
    witness.check(True)
