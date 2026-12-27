"""Third implementation on small samples only.
Compare 96-site searches and completions word for word. Build direct.c
separately. Run with Python 3.10+ without -O.
"""

from pathlib import Path
from itertools import product
from collections import Counter
import ctypes as C
import sys

HERE = Path(__file__).resolve().parent
import replay as p
import weighted as w
import witness
from controls_weighted import POSITIVES

U = p.U
I = p.I
P = p.P
BASE = witness.BASE.encode()
SHORT = witness.SHORT_STEPS.encode()
TRUE = bytes.maketrans(b"01", b"10")


def norm(s, index=0):
    return s if s[index] == 48 else s.translate(TRUE)


def aps(s, step):
    """Five equal consecutive letters along residue classes."""
    for h in range(1, step + 1):
        for i in range(h):
            last = None
            length = 0
            for j in range(i, len(s), h):
                length = length + 1 if last == s[j] else 1
                last = s[j]
                if length >= 5:
                    yield (j - 4 * h, h)


def count(s, step):
    return sum(1 for _ in aps(s, step))


def direct(n, f, g, qmax, seed, strict=0):
    cap = 65536 if g > 14 else 24000
    data = C.create_string_buffer(n * cap)
    stats = (U * 2)()
    k = ref.direct_words(n, f, g, qmax, strict, seed, data, cap, stats)
    assert k <= cap, ("too many", n, f, g, k, stats[:])
    assert stats[0] == count(seed, 22)
    out = [data[j : j + n] for j in range(0, n * k, n)]
    assert len(set(out)) == k
    return out, stats[:]


def tilt_checks():
    cases = []
    # Production prefix lengths for a few deliberately narrow branches.
    # The 31-bit branches also exercise full size, clipping and step 22.
    for goal in (6, 7):
        for t in (
            b"0101010111101010110011110101101",
            b"0011010111001010111000000101111",
            b"0010100001001110101110000101110",
            norm((b"1" + BASE)[1::2][::-1])[:31],
        ):
            cases.append((goal, t))
        for t in (b"00000001010101010101", b"00000010000011101101", b"01111110001010101110"):
            cases.append((goal, t[: w.MODES[goal][3]]))
    runs = Counter()
    pos = {}
    for goal, t in cases:
        _, d, e, *_ = w.MODES[goal]
        cap = 65536
        data = C.create_string_buffer(96 * cap)
        stat = (U * (8 * 97))()
        k = ref.direct_tilt(96, goal, d, e, len(t), t, data, cap, stat)
        assert k <= cap, ("excess", goal, t, k, sum(stat))
        expected = [data[j : j + 96] for j in range(0, 96 * k, 96)]
        assert len(set(expected)) == k
        for lib in libs:
            s = (U * (8 * 97))()
            raw, n = w.generate(w.function(lib), 96, goal, d, e, len(t), int(t, 2), (U * 2)(), s)
            assert s[:] == stat[:], (goal, t, sum(s), sum(stat))
            seen = [f"{raw[j] + (raw[j + 1] << 64):096b}".encode() for j in range(0, n * 2, 2)]
            assert seen == expected, (goal, t, len(seen), k)
        for word in expected:
            pos.setdefault(goal, word)
            hh = sorted(aps(word, 22), key=lambda x: x[0] + 4 * x[1])
            assert len(hh) == goal and (goal == 6 or all(h != 22 for a, h in hh))
            assert w.orientation(word, goal, d, e)
            z = 0
            for a, h in hh:
                v = 95 - 2 * a - 4 * h
                charge = d + e + (1 if v > 0 else -1) * (min(abs(v), d) + e)
                if z == goal * (d + e):
                    assert not charge
                    runs[goal, "zeroAfterExhaustion"] += 1
                z += charge
                runs[goal, "hits22"] += h == 22
            if z == goal * (d + e):
                runs[goal, "ties"] += 1
                assert w.orientation(word[::-1], goal, d, e)
        print("tilt", goal, t.decode(), k, sum(stat), flush=True)
        runs[goal, "leaves"] += k
        runs[goal, "visits"] += sum(stat)
    print("tilt totals", sorted(runs.items()), flush=True)
    assert len(pos) == 2
    assert (runs[6, "leaves"], runs[7, "leaves"]) == (21141, 16349)
    for goal in (6, 7):
        assert runs[goal, "ties"] and runs[goal, "zeroAfterExhaustion"]
    assert runs[6, "hits22"] and not runs[7, "hits22"]
    return pos


def special_checks():
    # The reference code keeps a signed sum for all non-22 hits. It subtracts
    # one remaining slot until the first distinguished hit, at any position.
    example = b"001000011101101111000100100001110110111000010010000111011011100001001000111101101110000100100001"
    cap = 65536
    total = Counter()
    for t in (
        b"00000001010101010101",
        b"00000010000011101101",
        b"01111110001010101110",
        example[:31],
        norm(example[::-1])[:31],
        b"0011010111001010111000000101111",
        b"0010100001001110101110000101110",
    ):
        data = C.create_string_buffer(96 * cap)
        stat = (U * (8 * 97))()
        k = ref.direct_tilt(96, 8, 24, 0, len(t), t, data, cap, stat)
        assert k <= cap, ("special excess", t, k, sum(stat))
        expected = [data[j : j + 96] for j in range(0, 96 * k, 96)]
        assert len(set(expected)) == k
        for lib in libs:
            s = (U * (8 * 97))()
            raw, n = w.generate(w.function(lib, 8), 96, 22, 24, 0, len(t), int(t, 2), (U * 2)(), s)
            assert s[:] == stat[:], (t, sum(s), sum(stat))
            seen = [f"{raw[j] + (raw[j + 1] << 64):096b}".encode() for j in range(0, n * 2, 2)]
            assert seen == expected, (t, len(seen), k)
        if t == example[:31]:
            assert example in expected
        for word in expected:
            steps = list(aps(word, 22))
            assert len(steps) == 7 and any(h == 22 for j, h in steps)
            assert sum(max(-24, min(24, 95 - 2 * i - 4 * h)) for i, h in steps if h != 22) <= 0
            total[sum(h == 22 for j, h in steps)] += 1
        print("special", t.decode(), k, sum(stat), flush=True)
    assert total[7] > 0
    print("Special-step counts by multiplicity", sorted(total.items()), flush=True)


def record(seed, central=False):
    x = int(seed[::-1], 2)
    q = count(seed, 22)
    return (U * 2)(
        x % (1 << 64), (x >> 64) + (int(central and seed != seed[::-1]) << 48) + (q << 56)
    )


def centers():
    totals = Counter()
    for n, source, f in (
        (188, BASE[:188], 0),
        (188, BASE[:188], 1),
        (192, b"1" + BASE, 1),
        (192, SHORT[:192], 0),
    ):
        middle = source[f::2][:93] if n == 188 else source[f::2][-93:]
        center = norm(middle, 46)
        if center[:46][::-1] > center[47:]:
            center = center[::-1]
        q = count(center, 22)
        if q > 5:
            continue
        orientations = {norm(center, -1), norm(center[::-1], -1)}
        seeds = set()
        for s in orientations:
            for end in product(b"01", repeat=n // 2 - 93):
                full = norm(s + bytes(end) if n == 188 else bytes(end) + s, -1)
                if count(full, 22) <= 5:
                    seeds.add(full)
        g = 11 if n == 188 else 14
        expected = []
        for pat in seeds:
            words, stats = direct(n, f, g, 5, pat)
            expected.extend(words)
            totals[n, "visits"] += stats[1]
        for lib in libs:
            raw = record(center, True)
            expanded, _, cnt = p.oriented_chunk(lib, True, raw, 1)
            observed = []
            for j in range(0, cnt * 2, 2):
                assert expanded[j + 1] >> 56 == q
                v = expanded[j] + ((expanded[j + 1] % (1 << 56)) << 64)
                observed.append(f"{v:093b}".encode()[::-1])
            assert sorted(observed) == sorted(orientations)
            if n == 188:
                table, out = p.complete(lib, True, raw, 1, (n, f, g, 5, 0))
            else:
                table, out = p.complete(lib, False, expanded, cnt, (n, f, g, 5, 0))
            assert table[0] == [sum(count(s, 22) == i for s in seeds) for i in range(8)]
            assert sorted(expected) == sorted(out)
        totals[n, "seeds"] += len(seeds)
        totals[n, "outputs"] += len(expected)
        print("center", n, f, q, len(seeds), len(expected), flush=True)
    print("centers", sorted(totals.items()), flush=True)


def completions(pos):
    # Compare exact free words, using the rank chosen by the third search.
    runs = Counter()
    weighted_groups = []
    fixed = []
    for n, ss in (
        (188, [BASE[:188], BASE[1:189], BASE[2:190], BASE[3:191]]),
        (192, [b"1" + BASE, SHORT[:192], *(v.encode() for v in POSITIVES.values())]),
    ):
        for source in ss:
            for f in (0, 1):
                pat = norm(source[f::2], -1)
                q = count(pat, 22)
                if q > 7 or (n == 188 and q > 5):
                    continue
                fixed.append((n, f, 11 if n == 188 else 14, pat))
                fixed.append((n, 1 - f, 11 if n == 188 else 14, norm(pat[::-1], -1)))
    for q, head in pos.items():
        for f in (0, 1):
            fixed.append((192, f, 14, head[::-1]))
    fixed.extend(
        [
            (192, 1, 18, norm(POSITIVES[7].encode()[1::2], -1)),
            (192, 0, 17, norm(POSITIVES[7].encode()[1::2][::-1], -1)),
        ]
    )
    for n, f, g, pat in dict.fromkeys(fixed):
        q = count(pat, 22)
        expected, stats = direct(n, f, g, q, pat)
        for lib in libs:
            table, rows = p.complete(lib, False, record(pat), 1, (n, f, g, q, 0), initial=n // 2)
            assert len(expected) == len(rows) and set(expected) == set(rows)
            assert table[0][q] == int(2 * q <= g)
            assert table[2][q] == len(expected)
        if n == 192 and g == 14:
            if q <= 5 or w.orientation(pat[::-1], *w.MODES[q][:3]):
                weighted_groups.append((max(q, 5), f, expected))
        runs[n, "fixed"] += 1
        runs[n, "directVisits"] += stats[1]
        runs[n, "words"] += len(expected)
        runs[n, f"q{q}"] += len(expected)
    print("completion totals", sorted(runs.items()), flush=True)
    w.analyze(weighted_groups)
    assert (runs[188, "words"], runs[192, "words"]) == (4580, 48063)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run the controls without -O")
    if len(sys.argv) > 3:
        raise SystemExit("usage: controls_direct.py [long-library [direct-library]]")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else p.DEFAULT
    other = HERE / ("direct.dll" if sys.platform == "win32" else "direct.so")
    if len(sys.argv) > 2:
        other = Path(sys.argv[2])
    ref = C.CDLL(str(other.resolve()))
    ref.direct_tilt.argtypes = ref.direct_words.argtypes = [I] * 5 + [C.c_char_p, P, U, P]
    ref.direct_tilt.restype = ref.direct_words.restype = U
    libs = [p.load(path)]
    special_checks()
    pos = tilt_checks()
    centers()
    completions(pos)
    print("Direct sample comparisons passed. These are controls only.")
