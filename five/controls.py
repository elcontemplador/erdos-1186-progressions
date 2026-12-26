"""Small independent brute force, positive and negative controls."""

from pathlib import Path
import runpy
import sys
import random
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent


def read(file):
    return SimpleNamespace(**runpy.run_path(str(HERE / file)))


v = read("verify.py")
a = read("audit.py")
p = read("packing.py")
require = v.require
U = v.U


def masks(lib):
    rng = random.Random(93811)
    count = 0
    for n in range(94):
        for x in (
            [0, (1 << n) - 1]
            + [1 << i for i in range(n)]
            + [rng.randrange(1 << n) for _ in range(27)]
        ):
            want = 0
            for k in range(1, n // 4 + 1):
                bits = {(x >> (j * k - 1)) & 1 for j in (1, 2, 3, 4)}
                if len(bits) == 1:
                    want |= 1 << (k - 1 + 32 * bits.pop())
            raw = (x % (1 << 64), x >> 64)
            require(lib.inspect5(n, *raw) == want, "prefix mask")
            cut = min(22, max(1, n // 4))
            active = (1 << cut) - 1
            require(lib.charges(n, cut, *raw) == want & (active | (active << 32)), "middle mask")
            count += 1
    print(count, "masks for each method")


def first(lib):
    total = 0
    for n in (7, 9, 11, 13, 15, 17):
        limit = 3
        all_words = [format(k, f"0{n}b") for k in range(1 << n)]
        valid = {s: len(t) for s in all_words if len(t := v.hits(s, 22)) <= limit}
        half = n // 2
        for method in ("prefix", "middle"):
            collected = {}
            data = (U * (2 * (1 << n)))()
            for root in range(32):
                visits = (U * (8 * 97))()
                if method == "prefix":
                    if root >= 16:
                        continue
                    k = lib.seeds5(n, limit, 5, root, data, 1 << n, visits)
                    want_last = 0
                else:
                    k = lib.middle(n, 5, 22, limit, root, data, 1 << n, visits)
                    want_last = 1
                require(k <= 1 << n and sum(visits[8 * n : 8 * n + 4]) == k, "generation rows")
                for i in range(k):
                    x = f"{data[2 * i]:0{n}b}"[::-1]
                    high = data[2 * i + 1]
                    require(x not in collected, "duplicate leaf")
                    require((high % (1 << 56)) == ((want_last * (x != x[::-1])) << 48), "leaf flag")
                    collected[x] = high >> 56
            if method == "prefix":
                target = {x: t for x, t in valid.items() if x[-1] == "0"}
            else:
                target = {
                    x: t
                    for x, t in valid.items()
                    if x[half] == "0" and x[:half][::-1] <= x[half + 1 :]
                }
            require(collected == target, "first class")
            total += len(target)
    print(total, "fixed class representatives checked")


def fixed_word(s, cut, method):
    x = int(s[::-1], 2)
    q = len(v.hits(s, cut // 2))
    r = int(method == "middle" and s != s[::-1])
    return x % (1 << 64), (x >> 64) + (r << 48) + (q << 56)


def solve(lib, method, n, h, goal, inputs, capacity):
    raw = (U * (2 * len(inputs)))(*(a for r in inputs for a in r))
    output = (U * (4 * capacity))()
    stats = (U * 32)()
    if method == "middle":
        count = lib.straight(n, h, goal, len(inputs), raw, output, capacity, stats)
    else:
        count = lib.other5(
            2 * n, 0, goal, h, goal // 2, 0, n, len(inputs), raw, capacity, output, stats
        )
    require(count <= capacity, "test capacity")
    data = {v.decode(output[4 * i : 4 * i + 4], n, method) for i in range(count)}
    require(len(data) == count, "completion uniqueness")
    return data


def completions(lib):
    total = 0
    for n in (5, 7, 9):
        fixed = [format(k, f"0{n}b") for k in range(1 << n)]
        choices = {
            "middle": [
                s for s in fixed if s[n // 2] == "0" and s[: n // 2][::-1] <= s[n // 2 + 1 :]
            ],
            "prefix": [s for s in fixed if s[-1] == "0"],
        }
        for h, b in [(1, 0), ((2 * n - 1) // 4, 3)]:
            found = {
                method: solve(
                    lib, method, n, h, b, [fixed_word(s, h, method) for s in values], 1 << (2 * n)
                )
                for method, values in choices.items()
            }
            for i in range(1 << (2 * n)):
                s = f"{i:0{2 * n}b}"
                t = v.hits(s, h)
                q = sum(d % 2 == 0 and j % 2 == 0 for j, d in t)
                mixed = sum(d % 2 for j, d in t)
                if len(t) > b or 2 * q + mixed > b:
                    continue
                for m, pos in (("middle", n - 1), ("prefix", 2 * n - 2)):
                    if s[pos] == "0":
                        require(s in found[m], "missing word")
                        found[m].remove(s)
                        total += 1
            require(not any(found.values()), "extra completion")
    print(total, "free class completions checked")


def positive(lib):
    v.witness()
    for m, pos in (("middle", 92), ("prefix", 184)):
        s = v.EXAMPLE[::-1]
        if s[pos] == "1":
            s = s.translate(str.maketrans("01", "10"))
        for h in (44, 45):
            t = fixed_word(s[::2], h, m)
            out = solve(lib, m, 93, h, len(v.hits(s, h)), [t], 10000)
            require(s in out, "known solution missing")
    print("Both searches recover the exhibited word at both step cutoffs")


def packing():
    rows = (HERE / "plan.txt").read_text(encoding="ascii").splitlines()
    band, n, q = p.check(rows)
    value, h = a.audit(rows)
    require(value >= q and h < a.WEIGHT, "independent weight sum")
    x = rows[0].split()
    tail = rows[-1].split()
    broken = [
        rows[:-1],
        rows[1:],
        rows[:1] + rows,
        rows[:-1] + [" ".join(tail[:3] + ["2"] + tail[4:])],
    ]
    for i, wrong in (
        (2, "47"),
        (2, "0"),
        (3, "0"),
        (3, "183"),
        (4, "1000"),
        (5, "-1"),
        (5, "100000001"),
    ):
        bad = x.copy()
        bad[i] = wrong
        broken.append([" ".join(bad)] + rows[1:])
    broken.extend([[rows[0] + " " + " ".join(x[2:])] + rows[1:], [rows[0] + " 1"] + rows[1:]])
    for method in (p.check, a.audit):
        for altered in broken:
            try:
                method(altered)
            except ValueError:
                continue
            raise ArithmeticError("accepted altered plan")
    print(2 * len(broken), "rejections of altered packing certificates")


if __name__ == "__main__":
    path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else HERE / ("search.dll" if sys.platform == "win32" else "search.so")
    )
    dll = v.load(path)
    masks(dll)
    first(dll)
    completions(dll)
    positive(dll)
    packing()
