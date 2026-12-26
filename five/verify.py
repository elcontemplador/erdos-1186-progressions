"""Replay the two finite searches. Python 3.11+ and a compiled library.c.
Both generators start from scratch. No seed files or checkpoints are read.
"""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from time import perf_counter
import argparse
import ctypes as C
import sys
import threading
import random

HERE = Path(__file__).resolve().parent
U = C.c_uint64
I = C.c_int
P = C.c_void_p
BASE = [43046, 371604, 2262558, 11802898]
POS = [9, 33, 198, 0]
SIZE = sum(BASE)
FULL_HASH = "59d268d74b5c41773a27ddbd44ec3de7694b54cc5a462b1b94e446721f512e2f"
POS_HASH = "fa924764b92ac12605959afffbc898efc586e3d1c4b6f35588fee137635685f5"
EXAMPLE = (
    "01001000011101000111101111011010001011101001000010010111010001"
    "11101111011010001011101001000010010111010001011011110110100010"
    "11100001000010000111010001111011110110100010111000010011000100"
)
EXPECTED = {(0, 44), (0, 45), (1, 9), (5, 44), (6, 44), (8, 44), (71, 27), (142, 9)}


def require(ok, where):
    if not ok:
        raise ArithmeticError(where)


def load(path):
    lib = C.CDLL(str(path.resolve()))
    specs = {
        "middle": [I, I, I, I, U, P, U, P],
        "charges": [I, I, U, U],
        "straight": [I, I, I, U, P, P, U, P],
        "seeds5": [I, I, I, U, P, U, P],
        "inspect5": [I, U, U],
        "other5": [I, I, I, I, I, I, I, U, P, U, P, P],
        "extend93": [U, P, P, U, P],
        "normalize": [P, U, P, U],
        "up_to_two": [P, U],
        "arrange": [P, U],
        "equal_records": [P, P, U],
    }
    for name, args in specs.items():
        fn = getattr(lib, name)
        fn.argtypes = args
        fn.restype = I if name in ("arrange", "equal_records") else U
    return lib


def hits(w, cut):
    return {
        (i, h)
        for h in range(1, min(cut, (len(w) - 1) // 4) + 1)
        for i in range(len(w) - 4 * h)
        if len(set(w[i : i + 4 * h + 1 : h])) == 1
    }


def witness():
    require(len(EXAMPLE) == 186 and set(EXAMPLE) == {"0", "1"}, "length or alphabet")
    require(hits(EXAMPLE, 46) == EXPECTED, "witness")


def decode(a, n, method):
    v = format(a[0] + (a[1] << 64), f"0{n}b")[::-1]
    w = format(a[2] + (a[3] << 64), f"0{n}b")
    if method == "prefix":
        w = w[::-1]
    return "".join(b + c for b, c in zip(v, w))


def canonical(core):
    s = f"{core:013b}"[::-1]
    return s[6] == "0" and s[:6][::-1] <= s[7:]


def roots(method):
    if method == "prefix":
        return list(range(8192))
    return [core for core in range(8192) if canonical(core)]


def report(lib, method, raw, n, step):
    stats = (U * 32)()
    # We expect no solution at 45, and only 240 solutions altogether at 44.
    # Abort on excess. No extra solutions can be hidden by this limit.
    buffer = (U * (4 * 240))()
    if method == "middle":
        if step == 44:
            n = lib.up_to_two(raw, n)
        count = lib.straight(93, step, 7, n, raw, buffer, 240, stats)
        width = 3
    else:
        count = lib.other5(186, 0, 7, step, step - 42, 0, 89, n, raw, 240, buffer, stats)
        width = 4
    require(count <= 240, "too many completions")
    counts = [stats[width * i] for i in range(4)]
    nodes = [stats[width * i + 1] for i in range(4)]
    freq = [0, 0, 0, 0]
    words = []
    for j in range(count):
        s = decode(buffer[4 * j : 4 * j + 4], 93, method)
        require(len(s) == 186 and s[92 if method == "middle" else 184] == "0", "orientation")
        q = len(hits(s[::2], 22))
        require(q <= step - 42, "first parity")
        a = hits(s, step)
        require(len(a) <= 7 and 2 * q + sum(h % 2 for _, h in a) <= 7, "false solution")
        require(step == 44 and len(a) == 7 and len(hits(s, 45)) >= 8, "counterexample " + s)
        freq[q] += 1
        if s[184] == "1":
            s = s.translate(str.maketrans("01", "10"))
        words.append(s)
    require(freq == [stats[width * i + 2] for i in range(4)], "completion totals")
    return counts, nodes, freq, words


def search(lib, method, workers, compare):
    start = perf_counter()
    local = threading.local()

    def task(core):
        if not hasattr(local, "raw"):
            local.capacity = 950000 if method == "middle" else 100000
            local.raw = (U * (2 * local.capacity))()
        while True:
            raw = local.raw
            nodes = (U * (97 * 8))()
            if method == "middle":
                count = lib.middle(93, 13, 22, 3, core, raw, local.capacity, nodes)
                size = 93
            else:
                count = lib.seeds5(89, 3, 14, core, raw, local.capacity, nodes)
                size = 89
            require(count == sum(nodes[8 * size : 8 * size + 4]), "leaf count")
            if count <= local.capacity:
                break
            require(count <= 30000000, "generator capacity")
            local.capacity = count
            local.raw = (U * (2 * count))()
        main = report(lib, method, raw, count, 45)
        length = sum(main[0])
        extra = None
        if compare and length:
            extra = (U * (2 * length))()
            if method == "middle":
                stored = lib.normalize(raw, count, extra, length)
            else:
                grown = (U * (97 * 8))()
                stored = lib.extend93(count, raw, extra, length, grown)
                require(grown[8 * 93 : 8 * 93 + 4] == main[0], "prefix extension")
            require(stored == length, "compare length")
        control = report(lib, method, raw, count, 44)
        return core, sum(nodes), count, main, control, extra

    expected = roots(method)
    schedule = expected.copy()
    random.Random(614).shuffle(schedule)
    seen = set()
    table = {h: [[0] * 4 for _ in range(3)] for h in (44, 45)}
    words = []
    offset = visited = generated = 0
    census = (U * (2 * SIZE))() if compare else None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(task, core) for core in schedule}
        for f in as_completed(tuple(futures)):
            core, visits, count, main, control, extra = f.result()
            futures.remove(f)
            require(core not in seen, "duplicate input")
            seen.add(core)
            visited += visits
            generated += count
            for h, data in ((45, main), (44, control)):
                words.extend(data[3])
                for i in range(3):
                    for j in range(4):
                        table[h][i][j] += data[i][j]
            if extra is not None:
                size = len(extra) // 2
                require(offset + size <= SIZE, "array capacity")
                C.memmove(C.addressof(census) + 16 * offset, extra, 16 * size)
                offset += size
            if len(seen) % 256 == 0 or len(seen) == len(expected):
                print(
                    method,
                    len(seen),
                    "of",
                    len(expected),
                    "elapsed",
                    round(perf_counter() - start, 1),
                    "s",
                    flush=True,
                )
    require(seen == set(expected), "missing input")
    print(method, "generator nodes", visited, "leaves", generated)
    print("classes, free search nodes, completions", table)
    require(table[45][0] == BASE and table[45][2] == [0] * 4, "main result")
    require(table[44][0] == BASE[:3] + [0] and table[44][2] == POS, "step 44 control")
    require(len(words) == len(set(words)) == 240, "positive controls")
    digest = sha256("".join(sorted(words)).encode("ascii")).hexdigest()
    require(digest == POS_HASH, "positive control digest")
    print("240 normalized positives", digest)
    if compare:
        require(offset == SIZE and lib.arrange(census, SIZE) == 1, "class array")
        if sys.byteorder == "little":
            digest = sha256(census).hexdigest()
            require(digest == FULL_HASH, "class digest")
            print("fixed classes", digest)
    return census, set(words)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=["middle", "prefix", "both"])
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument(
        "--library",
        type=Path,
        default=HERE / ("search.dll" if sys.platform == "win32" else "search.so"),
    )
    opts = parser.parse_args()
    require(1 <= opts.jobs <= 128, "jobs outside supported range")
    witness()
    lib = load(opts.library)
    if opts.method == "both":
        a, aw = search(lib, "middle", opts.jobs, True)
        b, bw = search(lib, "prefix", opts.jobs, True)
        require(aw == bw and lib.equal_records(a, b, SIZE) == 1, "methods disagree")
        print("All", SIZE, "fixed classes and 240 controls match exactly.")
    else:
        search(lib, opts.method, opts.jobs, False)
    print("A(186,5) = 8, including with step cutoff 45.")


if __name__ == "__main__":
    main()
