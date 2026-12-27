"""Independent short tests for the tilted searches and the checkpoint reader."""

import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import checkpoint
import replay as p
from replay import require, U
from weighted import batch_name, function, generate, orientation
from extend import profile, inside
from witness import hits

ZERO_ONE = str.maketrans("01", "10")
POSITIVES = {
    6: (
        "0010011000100001110100010110111101111000101110000100001000011101"
        "0001011011110110100010111010010000100001110100011110111101111000"
        "1011100001000010000111010001011011110110100010111010010001100101"
    ),
    7: (
        "0000011000100011110100010110111101111000101110000100001000011101"
        "0001011011110110100010111010010000100001110100010110111101111000"
        "1011100001000010010111010001111011110110100010111000010010000101"
    ),
}


def tiny(lib):
    # Direct five-letter comparisons. Test odd and even widths, a step
    # without clipping, and both zero and nonzero sign bonuses.
    visit = function(lib)
    checked = 0
    for goal in (6, 7):
        for n, d, e in [(16, 20, 0), (17, 0, 1), (18, 26, 4), (20, 21, 3)]:
            stat = (U * (8 * 97))()
            raw = (U * 2)()
            got = []
            for j in range(128):
                raw, num = generate(visit, n, goal, d, e, 8, j, raw, stat)
                for k in range(num):
                    require(raw[2 * k + 1] == 0, "high bits")
                    got.append(raw[2 * k])
            want = []
            for v in range(1 << (n - 1)):
                # Pre-filter on count using intersections of five bit sets.
                if sum(short_count(v, n, h) for h in range(1, (n - 1) // 4 + 1)) != goal:
                    continue
                s = f"{v:0{n}b}"
                if orientation(s, goal, d, e):
                    want.append(v)
                else:
                    require(orientation(s[::-1], goal, d, e), "reflection")
            require(got == want and stat[8 * n + goal] == len(want), ("short", n, goal))
            checked += len(want)
    print("Tilted leaves at small sizes", checked)


def short_count(v, n, h):
    a = b = (1 << (n - 4 * h)) - 1
    for j in range(5):
        a &= v >> (j * h)
        b &= ~(v >> (j * h))
    return a.bit_count() + b.bit_count()


def full(lib):
    rng = random.Random(23672)
    for n in range(186, 195):
        for j in range(32):
            w = f"{rng.getrandbits(n):0{n}b}"
            h = hits(w, 45)
            require(tuple(a for _, a in h) == profile(w), "profile")
            require(inside(w[::2]) + inside(w[1::2]) == sum(a % 2 == 0 for _, a in h), "parities")
    for q, s in POSITIVES.items():
        require(len(s) == 192 and inside(s[1::2]) == q, "positive data")
        for f, t in ((0, s[::-1]), (1, s)):
            if t[f::2][-1] == "1":
                t = t.translate(ZERO_ONE)
            v = int(t[f::2][::-1], 2)
            record = (U * 2)(v % (1 << 64), (v >> 64) + (q << 56))
            # These controls need not have the cheaper class fixed.
            # Increase the budget just enough to satisfy both inequalities.
            budget = len(hits(t, 45)) + max(0, q - inside(t[1 - f :: 2]))
            for a in (budget, budget - 1):
                job = (192, f, a, q, 0)
                table, out = p.complete(lib, False, record, 1, job, initial=96)
                require((t.encode() in out) == (a == budget), "threshold")
                require(table[2][q] == len(set(out)) == len(out), "outputs")
                for w in out:
                    require(w[f::2] == t[f::2].encode(), "fixed class")
                    require(len(profile(w)) + max(0, q - inside(w[1 - f :: 2])) <= a, "budgets")
    print("Long profiles and both sides of four completion thresholds passed.")


def special(lib):
    # The singled-out step may already occur in the initial prefix.
    visit = function(lib, 8)
    checked = 0
    for n, h0, d, e, b in [
        (14, 1, 7, 3, 7),
        (15, 2, 9, 0, 9),
        (16, 2, 0, 5, 8),
        (17, 3, 4, 0, 8),
        (18, 4, 26, 4, 8),
        (19, 1, 5, 9, 7),
    ]:
        stat = (U * (8 * 97))()
        raw = (U * 2)()
        got = []
        for head in range(1 << (b - 1)):
            raw, num = generate(visit, n, h0, d, e, b, head, raw, stat)
            for k in range(num):
                require(raw[2 * k + 1] == 0, "special high bits")
                got.append(raw[2 * k])
        want = []
        for v in range(1 << (n - 1)):
            if not short_count(v, n, h0):
                continue
            if sum(short_count(v, n, h) for h in range(1, (n - 1) // 4 + 1)) != 7:
                continue
            a = f"{v:0{n}b}"
            if orientation(a, 8, d, e, h0):
                want.append(v)
            else:
                require(orientation(a[::-1], 8, d, e, h0), "special reflection")
        require(got == want and stat[8 * n + 7] == len(want), "special outputs")
        checked += len(want)
    require(checked == 3980, "special short test count")
    s = (
        "1000010000100001110100010110111101111000101110100100001000011101"
        "0001011011110111100010111000010000100001110100010110111101111000"
        "1011100001000010000111010001111011110110100010111000010000100101"
    )
    require(
        len(s) == 192 and len(hits(s, 45)) == 14 and len(hits(s[::2], 22)) == 7, "special example"
    )
    for f, t in ((0, s), (1, s[::-1])):
        if t[f::2][-1] == "1":
            t = t.translate(ZERO_ONE)
        x = t[f::2][::-1]
        require(orientation(x, 8, 24, 0), "special orientation")
        b = 30
        stat = (U * (8 * 97))()
        raw, num = generate(visit, 96, 22, 24, 0, b, int(x[:b], 2), raw, stat)
        v = int(x, 2)
        require(
            any(v == raw[2 * k] + (raw[2 * k + 1] << 64) for k in range(num)), "special lost prefix"
        )
        word = (U * 2)(v % (1 << 64), (v >> 64) + (7 << 56))
        for cost in (13, 14):
            _, rows = p.complete(lib, False, word, 1, (192, f, cost, 7, 0), initial=96)
            require((t.encode() in rows) == (cost == 14), "special completion")
    print("Special-step checks", checked, "short words and both parity placements.")


def extra_bits():
    from frontier import append
    from witness import BASE, SHORT_STEPS, UPPER, FACE

    for word in ("1" + BASE + "1", SHORT_STEPS, UPPER, *FACE.values()):
        for a in (word, word[::-1]):
            for n in range(192, len(a) + 1):
                s = a[:n].encode()
                cost = len(hits(s, 45))
                for cap in (cost - 1, 13, 14, 15, 20):
                    direct = []
                    for letter in (b"0", b"1"):
                        c = len(hits(s + letter, 45))
                        if c <= cap:
                            direct.append((s + letter, c))
                    require(direct == list(append(s, cost, cap)), "extra bits")
    print("Extension by either colour agrees with direct counting.")


def cache_test(path):
    require(batch_name(6, 0, [1, 5, 7]) != batch_name(6, 0, [1, 5, 8]), "changing prefix list")
    with TemporaryDirectory() as root:
        store = checkpoint.Store(Path(root), path)
        for n in (0, 1, 64):
            key = f"case-{n}"
            buf = (U * (2 * n))(*range(2 * n))
            checkpoint.rows(store, key, lambda: (buf, n, n + 7))
            data, count, visits = checkpoint.rows(store, key, None)
            require((list(buf), n, n + 7) == (list(data), count, visits), "fixed round trip")
        jobs = [(192, f, 14, 6, 0) for f in (0, 1)]
        stats = {job: [[0] * 8 for _ in range(3)] for job in jobs}
        stats[jobs[0]][2][6] = 1
        words = {jobs[0]: [POSITIVES[6].encode()], jobs[1]: []}
        checkpoint.save(store, "part", jobs, stats, words)
        require(checkpoint.fetch(store, "part", jobs) == (stats, words), "word round trip")
        path = store.base / "part"
        a = bytearray(path.read_bytes())
        a[-1] ^= 1
        for bad in (a, a[:3]):
            path.write_bytes(bad)
            try:
                checkpoint.fetch(store, "part", jobs)
            except ValueError:
                pass
            else:
                raise ArithmeticError("invalid checkpoint accepted")
    print("Empty and nonempty checkpoints passed. Two damaged files rejected.")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else p.DEFAULT
    lib = p.load(path)
    cache_test(path)
    full(lib)
    tiny(lib)
    special(lib)
    extra_bits()
