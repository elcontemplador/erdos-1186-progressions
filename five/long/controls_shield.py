"""Sample comparison for the width-195 branch. Only uses the standard library."""

from collections import Counter
import ctypes as C
from pathlib import Path
import sys
import replay as p
from replay import U, I, P, require
from controls_direct import aps, norm
from witness import UPPER, SHORT_STEPS, FACE, hits, BASE
import shield


def fixed(dll, ref):
    visit = shield.function(dll)
    tasks = []
    for n, goal, d, e in [
        (14, 0, 24, 0),
        (15, 2, 24, 0),
        (16, 7, 5, 12),
        (17, 7, 24, 0),
        (18, 4, 14, 2),
    ]:
        for i in range(128):
            tasks.append((n, goal, d, e, f"{i:08b}".encode()))
    # Prefixes of length 20 and 31. Long runs near the left end are
    # impossible due to the unhit endpoint condition.
    for prefix in (
        b"0101010111101010110011110101101",
        b"0011010111001010111000000101111",
        b"0010100001001110101110000101110",
        b"01000000100000111101",
        b"00111111001111101001",
        b"01111110001010101110",
        b"00101011000001000111",
        *[norm(s.encode()[j::2][::-1])[:31] for s in (UPPER, SHORT_STEPS, BASE) for j in (0, 1)],
    ):
        tasks.append((97, 7, 24, 0, prefix))
    cnt = Counter()
    examples = {}
    long_visits = 0
    production_leaves = 0
    capacity = 80000
    raw = (U * (2 * capacity))()
    space = C.create_string_buffer(97 * capacity)
    for n, b, d, e, h in tasks:
        st = (U * (8 * (n + 1)))()
        rt = (U * len(st))()
        k = visit(n, b, d, e, len(h), int(h, 2), raw, capacity, st)
        m = ref.direct_shield(n, b, d, e, len(h), h, space, capacity, rt)
        require(
            k == m <= capacity and list(st) == list(rt),
            ("fixed", n, b, d, e, h, k, m, sum(st), sum(rt)),
        )
        if n == 97:
            long_visits += sum(st)
            if len(h) == 20:
                production_leaves += m
        for t in range(m):
            word, q = shield.leaf(raw[2 * t], raw[2 * t + 1], n)
            require(
                word == space[t * n : t * n + n] and q == shield.cost(word, b, d, e) >= 0,
                ("charge", word, q),
            )
            cnt[n] += 1
            if n == 97:
                examples.setdefault(q, word)
    print("Fixed comparison", sorted(cnt.items()), long_visits, sorted(examples), flush=True)
    require(production_leaves >= 75, "positive 20-bit head")
    require(cnt[97] > 0 and sum(cnt.values()) - cnt[97] == 159033, "positive fixture")
    return tuple(examples.values())


def record(s):
    v = int(s[::-1], 2)
    q = len(hits(s))
    return (U * 2)(v % (1 << 64), (v >> 64) + (q << 56))


def reference(ref, seed, f, g, strict):
    limit = 20000
    dst = C.create_string_buffer(limit * 195)
    stats = (U * 2)()
    m = ref.direct_words(195, f, g, 7, strict, seed, dst, limit, stats)
    require(stats[0] == len(hits(seed)) and m <= limit, ("budget", f, g, strict, m, stats[:], seed))
    words = [dst[i * 195 : i * 195 + 195] for i in range(m)]
    require(len(set(words)) == m, "duplicate direct words")
    return words, stats[1]


def completions(dll, ref, ex):
    tests = {}
    for s in (UPPER, SHORT_STEPS + "0", *(a + f"{t:03b}" for a in FACE.values() for t in range(8))):
        for word in (s.encode(), s.encode()[::-1]):
            u = list(aps(word, 48))
            for f in (0, 1):
                q = len(hits(word[f::2]))
                if q > 7:
                    continue
                h = max(len(u), 2 * q + sum(t % 2 for i, t in u))
                if h <= 21:
                    normalized = norm(word, -1 if f == 0 else -2)
                    tests[normalized[f::2][-97:], f, h, 0] = normalized
    for s in ex:
        for f in (0, 1):
            tests[s[::-1], f, 15, 1 - f] = None
    totals = Counter()
    for (pat, f, g, strict), source in tests.items():
        expected = []
        if f == 1:
            seeds = [pat]
        else:
            seeds = [b"0" + pat, b"1" + pat]
        for w in seeds:
            words, k = reference(ref, w, f, g, strict)
            expected.extend(words)
            totals[f, "direct visits"] += k
        tab, out = p.complete(dll, False, record(pat), 1, (195, f, g, 7, strict), 97, 48)
        require(
            sorted(out) == sorted(expected),
            ("195 mismatch", f, g, strict, pat, len(out), len(expected)),
        )
        if source is not None:
            require(source in out, ("missing", source))
            totals[f, "positive"] += 1
        totals[f, "tests"] += 1
        totals[f, "words"] += len(out)
        totals[f, "visits"] += sum(tab[1])
    print("Free parity comparison", sorted(totals.items()), flush=True)
    require(min(totals[f, "positive"] for f in (0, 1)) > 0, "positive controls")


def placements():
    from frontier import ends, long_steps, both_sides
    from extend import first
    from itertools import product

    count = 0
    roots = {}
    for word in (UPPER, SHORT_STEPS + "0", *(s + "001" for s in FACE.values())):
        for i in range(4):
            seed = word.encode()[i : i + 192]
            cut = len(hits(seed, 45))
            root = min(first(seed), first(seed[::-1]))
            if cut <= 14:
                roots[root] = cut
            for s in (seed, seed[::-1]):
                full = len(hits(s))
                require(full == cut + long_steps(s), "recount long steps")
                expected = Counter()
                for bits in product(b"01", repeat=3):
                    a = bytes(bits)
                    for x in (s + a, a[:1] + s + a[1:]):
                        price = sum(1 for _ in aps(x, 48))
                        expected[x, price] += 1
                        count += 1
                for threshold in (15, 16, 19, 24):
                    want = Counter({k: v for k, v in expected.items() if k[1] <= threshold})
                    got = Counter(ends(s, full, threshold, Counter()))
                    require(want == got, ("both sides", i, threshold))
                    if word == UPPER and i < 2 and s == seed and threshold == 16:
                        require(got[UPPER.encode(), 16] > 0, "missing length-195 witness")
    print("Explicit placements", count, flush=True)
    both_sides(roots)
    for broken in ({k: v + 1 for k, v in roots.items()}, {b"0" * 192: 12}):
        try:
            both_sides(broken)
        except ArithmeticError:
            pass
        else:
            raise ArithmeticError("bad root accepted")


def run(prod, reference):
    placements()
    lib = p.load(prod)
    ref = C.CDLL(str(reference.resolve()))
    ref.direct_shield.argtypes = ref.direct_words.argtypes = [I] * 5 + [C.c_char_p, P, U, P]
    ref.direct_shield.restype = ref.direct_words.restype = U
    ex = fixed(lib, ref)
    completions(lib, ref, ex)


if __name__ == "__main__":
    if len(sys.argv) > 3:
        raise SystemExit("usage: controls_shield.py [long-library [direct-library]]")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else p.DEFAULT
    other = p.HERE / ("direct.dll" if sys.platform == "win32" else "direct.so")
    if len(sys.argv) > 2:
        other = Path(sys.argv[2])
    run(path, other)
