"""Cross-check both searches on small complete spaces and full-size controls."""

from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
import sys
import random

import replay as p
import extend
from witness import hits, BASE, check


def encode(s, central, cut=45):
    v = int(s[::-1], 2)
    q = len(hits(s, cut // 2))
    rev = central and (s != s[::-1])
    return v % (1 << 64), (v >> 64) + (rev << 48) + (q << 56)


def gen(lib):
    # Directly enumerate all possible canonical outputs.
    nchecked = 0
    for n in range(5, 18, 2):
        words = [format(v, f"0{n}b") for v in range(1 << n)]
        for central in (False, True):

            def valid(w):
                if not central:
                    return w[-1] == "0"
                return w[n // 2] == "0" and w[: n // 2][::-1] <= w[n // 2 + 1 :]

            allrows = [encode(w, central) for w in words if valid(w)]
            for q in (0, 1, 3, 4, 5):
                ref = sorted((a, b) for a, b in allrows if b >> 56 <= q)
                result = []
                raw = (p.U * (2 * (1 << n)))()
                stats = (p.U * (8 * 94))()
                for h in range(32 if central else 16):
                    if central:
                        total = lib.middle(n, 5, 22, q, h, raw, 1 << n, stats)
                    else:
                        total = lib.first93(n, q, 5, h, raw, 1 << n, stats)
                    p.require(total <= 1 << n, "generation buffer")
                    result.extend(zip(raw[: 2 * total : 2], raw[1 : 2 * total : 2]))
                p.require(
                    sorted(result) == ref and sum(stats[8 * n : 8 * n + 8]) == len(ref),
                    ("small generation", central, n, q, len(result), len(ref)),
                )
                nchecked += len(ref)
    print("Fixed words checked", nchecked)


def short(lib):
    nchecked = 0
    for n in (10, 11, 14, 15, 16):
        for f in (0, 1):
            nf = (n + 1 - f) // 2
            initial = nf if nf % 2 else nf - 1
            cases = [(1, 0, 0), ((n - 1) // 4, 2, 0), ((n - 1) // 4, 3, 1)]
            for cut, goal, strict in cases:
                ref = set()
                for v in range(1 << n):
                    w = format(v, f"0{n}b")
                    if w[f::2][-1] != "0":
                        continue
                    charge = len(hits(w, cut))
                    if charge > goal:
                        continue
                    q = len(hits(w[f::2], cut // 2))
                    r = len(hits(w[1 - f :: 2], cut // 2))
                    if charge + q - r + strict <= goal:
                        ref.add(w.encode())
                for central in (False, True):
                    seeds = []
                    for v in range(1 << initial):
                        if central and not p.canonical(v, initial):
                            continue
                        if not central and v >> (initial - 1):
                            continue
                        s = f"{v:0{initial}b}"[::-1]
                        seeds.extend(encode(s, central, cut))
                    raw = (p.U * len(seeds))(*seeds)
                    _, out = p.complete(
                        lib, central, raw, len(seeds) // 2, (n, f, goal, 4, strict), initial, cut
                    )
                    p.require(
                        len(out) == len(ref) and set(out) == ref,
                        ("completion", n, f, cut, goal, central),
                    )
                    nchecked += len(out)
    print("Completions checked", nchecked)


def long(lib):
    # The upper example is known to fit. Reconstruct it with either
    # free-class order. Choose the shorter class on ties at odd lengths.
    trials = 0
    for n in range(186, 193):
        word = BASE[:n] if n <= 191 else "1" + BASE
        for w in [word, word[::-1]]:
            charge = len(hits(w, 45))
            for f in (0, 1):
                q = len(hits(w[f::2], 22))
                r = len(hits(w[1 - f :: 2], 22))
                if q > r:
                    continue
                for central in (False, True):
                    fixed = w[f::2]
                    s = fixed[:93] if central else fixed[-93:]
                    if s[46 if central else -1] == "1":
                        s = s.translate(str.maketrans("01", "10"))
                    if central and s[:46][::-1] > s[47:]:
                        s = s[::-1]
                    entry = (p.U * 2)(*encode(s, central))
                    job = (n, f, charge, q, int(q < r))
                    _, out = p.complete(lib, central, entry, 1, job)
                    target = w.encode()
                    if fixed[-1] == "1":
                        target = target.translate(p.FLIP)
                    p.require(target in out, ("missing witness", n, f, central))
                    p.require(len(set(out)) == len(out), "duplicate on control")
                    for a in out:
                        z = len(hits(a, 45))
                        p.require(
                            z
                            + max(0, len(hits(a[f::2], 22)) - len(hits(a[1 - f :: 2], 22)) + job[4])
                            <= charge,
                            "false witness",
                        )
                        p.require(extend.profile(a) == tuple(h for _, h in hits(a, 45)), "steps")
                    trials += 1
    print("Full-size witness checks", trials)


def masks(lib):
    rng = random.Random(30127)
    nchecked = 0
    for n in range(94):
        for v in (
            [0, 2**n - 1] + [1 << i for i in range(n)] + [rng.getrandbits(n) for _ in range(50)]
        ):
            for central in (False, True):
                cut = rng.randrange(1, 23) if central else 23
                cost = 0
                for h in range(1, min(cut, n // 4) + 1):
                    bits = [(v >> (j * h - 1)) & 1 for j in (1, 2, 3, 4)]
                    if len(set(bits)) == 1:
                        cost |= 1 << (h - 1 + 32 * bits[0])
                x, y = v % (1 << 64), v >> 64
                observed = lib.charges(n, cut, x, y) if central else lib.inspect5(n, x, y)
                p.require(cost == observed, ("mask", n, v))
                nchecked += 1
    print("Mask checks", nchecked)


def grouping(lib):
    rng = random.Random(58494)
    central = set()
    for _ in range(1024):
        s = format(rng.getrandbits(93), "093b")
        s = s[:46] + "0" + s[47:]
        if s[:46][::-1] > s[47:]:
            s = s[::-1]
        central.add(s)
    for i in range(46):
        w = "0" * i + "1" + "0" * (45 - i)
        central.add(w + "0" + w[::-1])
    with TemporaryDirectory() as root:
        total = 0
        first = Path(root) / "a"
        first.mkdir()
        for center in (True, False):
            raw = []
            for w in sorted(central):
                if center:
                    words = [w]
                else:
                    words = sorted({w, w[::-1]})
                for s in words:
                    if not center and s[-1] == "1":
                        s = s.translate(str.maketrans("01", "10"))
                    a, b = encode(s, center)
                    # Synthetic charges exercise the grouping routine only.
                    raw.extend([a, (b % (1 << 56)) + (3 << 56)])
            path = first if center else Path(root)
            fp = [(path / f"{i:03}.dat").open("w+b") for i in range(256)]
            buf = (p.U * len(raw))(*raw)
            size = p.piece(lib, center, buf, len(raw) // 2, fp)
            d = p.flush_bins(lib, fp, None if center else first, size)
            if center:
                total = size
                digest = d
            else:
                p.require(total == size == 2 * 1024 + 46 and d == digest, "grouping")
        print("Comparison records", total)


def overflow():
    class Wrapped:
        # Simulate a count that wrapped to zero despite a filled buffer.
        def other5(self, *args):
            args[-2][-1] = 0
            return 0

        def straight_ext(self, *args):
            args[-3][-1] = 0
            return 0

    for via_center in (False, True):
        try:
            p.complete(Wrapped(), via_center, None, 0, (188, 0, 11, 5, 0))
        except ArithmeticError as exc:
            p.require("completion counter" in str(exc), "wrong negative control")
        else:
            raise ValueError("missed completion overrun")
    print("Counter controls", 2)


if __name__ == "__main__":
    check()
    overflow()
    lib = p.load(Path(sys.argv[1]) if len(sys.argv) > 1 else p.DEFAULT)
    masks(lib)
    grouping(lib)
    long(lib)
    gen(lib)
    short(lib)
