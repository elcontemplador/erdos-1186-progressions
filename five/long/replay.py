"""Reproduce the two searches starting with no external data.

Build long.c first. See README.md for time and storage. The optional
comparison splits a complete list into 256 temporary bins, then checks
both normalized lists entry by entry, including the internal charges.
"""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from time import perf_counter
from tempfile import TemporaryDirectory
import argparse
import ctypes as C
import sys
import random
import threading
import itertools
import checkpoint

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / ("long.dll" if sys.platform == "win32" else "long.so")
U, I, P = C.c_uint64, C.c_int, C.c_void_p
FLIP = bytes.maketrans(b"01", b"10")
SIZE93 = [43046, 371604, 2262558, 11802898, 57748059, 278569900]
SIZE94 = [40022, 332866, 1999280, 10253160, 48579233, 223679870]
FIXED_HASH = {
    5: "359249939c33a622e3d3db92ced84b671c2fac4f30f7fbb8cfb5bc066c0e01e2",
    4: "dc8363cd8759c09758a66a1c0cc602f6a6b9d52f80edad307ff009cae177fb67",
}
WORD_HASH = {188: "9b2b00303969e19806b2e7be19265f3ef917eb0fdcad840e27a03660a8773d37"}


# (length, parity of the fixed class, budget, internal cap, strict comparison)
def tasks(k, wide=False):
    if wide:
        # The low internal-cost part in weighted.py.
        require(k == 5, "internal bound")
        return [(192, 0, 14, 5, 0)]
    return [(187, 1, 8, 4, 0), (187, 0, 8, 3, 1), (188, 0, 2 * k + 1, k, 0)]


def require(ok, what):
    if not ok:
        raise ArithmeticError(what)


def load(path):
    dll = C.CDLL(str(path.resolve()))
    cfg = {
        "middle": [I, I, I, I, U, P, U, P],
        "charges": [I, I, U, U],
        "first93": [I, I, I, U, P, U, P],
        "inspect5": [I, U, U],
        "straight_ext": [I] * 7 + [U, P, P, U, P],
        "other5": [I] * 7 + [U, P, U, P, P],
        "group93": [I, U, P, P, P],
        "sort93": [P, U, I],
    }
    for key, args in cfg.items():
        f = getattr(dll, key)
        f.argtypes = args
        f.restype = I if key == "sort93" else U
    return dll


def canonical(x, n=13):
    s = f"{x:0{n}b}"[::-1]
    return s[n // 2] == "0" and s[: n // 2][::-1] <= s[n // 2 + 1 :]


def roots(central):
    return [i for i in range(8192) if not central or canonical(i)]


def generate(dll, local, central, head, k):
    cap = getattr(local, "cap", 3000000 if central else 320000)
    if not hasattr(local, "raw"):
        local.raw = (U * (2 * cap))()
    while True:
        stat = (U * (94 * 8))()
        if central:
            count = dll.middle(93, 13, 22, k, head, local.raw, cap, stat)
        else:
            count = dll.first93(93, k, 14, head, local.raw, cap, stat)
        # From a single core of length 13 or 14, depth 73 has at
        # most 2**60 nodes. Beyond it at most 20 bits remain to assign.
        require(sum(stat[8 * 73 : 8 * 74]) < 1 << 44, "fixed visit limit")
        require(count == sum(stat[8 * 93 :]) and count <= 50000000, "fixed leaves")
        if count <= cap:
            return local.raw, count, sum(stat)
        local.cap = cap = count
        local.raw = (U * (2 * cap))()


def unpack(row, n, f, central):
    # Both functions store the first fixed site in the low bit.
    # The free class from straight_ext is written in the opposite direction.
    a, b, c, d = row
    nf = (n + 1 - f) // 2
    nr = n - nf
    even = a + (b << 64)
    odd = c + (d << 64)
    require(even < 1 << nf and odd < 1 << nr, "record length")
    w = bytearray(n)
    w[f::2] = format(even, f"0{nf}b")[::-1].encode("ascii")
    s = format(odd, f"0{nr}b")
    w[1 - f :: 2] = (s if central else s[::-1]).encode("ascii")
    return bytes(w)


def complete(dll, central, raw, num, job, initial=93, cut=45):
    n, f, goal, k, strict = job
    size = 512
    h = 3 if central else 4
    while True:
        stats = (U * (h * 8))()
        out = (U * (4 * size))()
        # Every record overwrites all four limbs. The high limb of a
        # parity class cannot be all ones, as each has at most 98 bits.
        guard = (1 << 64) - 1
        out[-1] = guard
        if central:
            cnt = dll.straight_ext(n, f, initial, cut, goal, strict, k, num, raw, out, size, stats)
        else:
            cnt = dll.other5(n, f, goal, cut, k, strict, initial, num, raw, size, out, stats)
        require(cnt == sum(stats[2::h]) and cnt <= 10000000, "completion count")
        if cnt < size:
            require(out[-1] == guard, "completion counter or buffer overrun")
            break
        size = cnt + 1
    words = []
    for i in range(cnt):
        w = unpack(out[i * 4 : i * 4 + 4], n, f, central)
        # Normalize the *last fixed* position. This works also
        # when the two generations freeze different bits.
        if w[f::2][-1] == 49:
            w = w.translate(FLIP)
        words.append(w)
    return [stats[j::h] for j in range(3)], words


def oriented_chunk(dll, central, raw, num):
    group = (U * (num * (4 if central else 2)))()
    freq = (U * 256)()
    total = dll.group93(int(central), num, raw, group, freq)
    require(total == sum(freq) and num <= total <= 2 * num, "census size")
    return group, freq, total


def piece(dll, central, raw, num, fp):
    group, freq, total = oriented_chunk(dll, central, raw, num)
    view = memoryview(group).cast("B")
    start = 0
    for i, nb in enumerate(freq):
        if nb:
            fp[i].write(view[start : start + 16 * nb])
            start += 16 * nb
    return total


def flush_bins(dll, files, compare, all_size):
    digest = sha256()
    cnt = 0
    for i, stream in enumerate(files):
        pos = stream.tell()
        require(pos % 16 == 0, "bin size")
        stream.seek(0)
        data = bytearray(pos)
        require(stream.readinto(data) == pos, "short read")
        stream.close()
        buf = (U * (2 * (pos // 16))).from_buffer(data)
        require(dll.sort93(buf, pos // 16, i) == 1, "sorting or duplicate")
        digest.update(data)
        if compare:
            require(data == Path(compare, f"{i:03}.dat").read_bytes(), "different fixed classes")
        else:
            with open(stream.name, "wb") as s:
                s.write(data)
        cnt += pos // 16
    require(all_size == cnt, "census total")
    return digest.hexdigest()


def search(dll, central, workers, k, wide=False, store=None, compare=None, cache=None):
    begin = perf_counter()
    local = threading.local()
    jobs = tasks(k, wide)
    seen = set()
    counts = {job: [[0] * 8 for _ in range(3)] for job in jobs}
    answers = {job: [] for job in jobs}
    lock = threading.Lock()
    files = None
    if store:
        store.mkdir()
        files = [(store / f"{i:03}.dat").open("w+b") for i in range(256)]

    def task(head):
        key = f"{int(central)}-{k}-{head}"
        raw, num, visits = checkpoint.rows(
            cache, "fixed-" + key, lambda: generate(dll, local, central, head, k)
        )
        label = ("wide-" if wide else "regular-") + key
        prior = checkpoint.fetch(cache, label, jobs)
        rec = {job: [[0] * 8 for _ in range(3)] for job in jobs}
        w = {job: [] for job in jobs}
        oriented = 0
        for offset in range(0, num, 60000):
            size = min(num - offset, 60000)
            v = C.byref(raw, 16 * offset)
            if files:
                with lock:
                    oriented += piece(dll, central, v, size, files)
            if prior is not None:
                continue
            if wide and central:
                # Restore both orientations and use the alternating-ends
                # completion. Check the same 93-site counts as in the paired run.
                v, _, size = oriented_chunk(dll, True, v, size)
            for job in jobs:
                table, outputs = complete(dll, central and not wide, v, size, job)
                require(not outputs or (job[0] >= 188 and k == 5), "new smaller example")
                w[job].extend(outputs)
                for a, b in zip(rec[job], table):
                    for j, t in enumerate(b):
                        a[j] += t
        if prior is not None:
            rec, w = prior
        elif cache is not None:
            checkpoint.save(cache, label, jobs, rec, w)
        return head, num, visits, oriented, rec, w

    rawcount = nodes = oriented = 0
    schedule = roots(central)
    random.Random(5380912 if not central else 6249).shuffle(schedule)
    method = "middle" if central else "prefix"
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(task, t) for t in schedule]
        for f in as_completed(futures):
            head, r, g, amount, v, w = f.result()
            require(head not in seen, "duplicate head")
            seen.add(head)
            rawcount += r
            nodes += g
            oriented += amount
            for job in jobs:
                for a, b in zip(counts[job], v[job]):
                    for j, t in enumerate(b):
                        a[j] += t
                answers[job].extend(w[job])
            if len(seen) % 64 == 0 or len(seen) == len(schedule):
                print(
                    method,
                    len(seen),
                    "/",
                    len(schedule),
                    "seconds",
                    round(perf_counter() - begin, 1),
                    flush=True,
                )
    require(seen == set(roots(central)), "missing head")
    print(method, "visits", nodes, "leaves", rawcount, flush=True)
    if files:
        h = flush_bins(dll, files, compare, oriented)
        print("normalized classes", oriented, h)
        require(oriented == sum(SIZE93[: k + 1]), "oriented classes")
        if sys.byteorder == "little" and k in FIXED_HASH:
            require(h == FIXED_HASH[k], "class digest")
    for job in jobs:
        n, f, _, cap, _ = job
        tab = counts[job]
        print(job, tab)
        ref = (SIZE93 if f else SIZE94) if n <= 188 else []
        if ref:
            require(
                tab[0][: cap + 1] == ref[: cap + 1] and not any(tab[0][cap + 1 :]), "class counts"
            )
        words = answers[job]
        require(len(words) == sum(tab[2]), "completion records")
        words.sort()
        require(all(a != b for a, b in itertools.pairwise(words)), "duplicate output")
        if k == 5 and n >= 188:
            digest = sha256()
            for word in words:
                digest.update(word)
            print(n, len(words), "completions", digest.hexdigest())
            if n in WORD_HASH:
                require(digest.hexdigest() == WORD_HASH[n], "word digest")
    return answers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=["prefix", "middle", "both"])
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--cap", type=int, choices=[4, 5], default=5)
    parser.add_argument(
        "--cache", type=Path, help="optional directory for your own local checkpoints"
    )
    parser.add_argument("--library", type=Path, default=DEFAULT)
    parser.add_argument("--temp", type=Path, default=None)
    a = parser.parse_args()
    require(1 <= a.jobs <= 64, "configuration")
    cache = checkpoint.Store(a.cache, a.library) if a.cache else None
    from witness import check

    check()
    dll = load(a.library)
    if a.method == "both":
        with TemporaryDirectory(dir=a.temp) as base:
            one = Path(base) / "central"
            two = Path(base) / "prefix"
            x = search(dll, True, a.jobs, a.cap, store=one, cache=cache)
            y = search(dll, False, a.jobs, a.cap, store=two, compare=one, cache=cache)
            require(x == y, "different completions")
        print("The two full censuses agree, including all completion records.")
    else:
        x = search(dll, a.method == "middle", a.jobs, a.cap, cache=cache)
    if a.cap == 5:
        from extend import analyze

        analyze(x[(188, 0, 11, 5, 0)])
    else:
        print("A(187;5) = 9 and A(188;5) = 10. Upper witnesses passed.")


if __name__ == "__main__":
    main()
