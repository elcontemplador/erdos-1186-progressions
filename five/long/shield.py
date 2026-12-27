"""Length 195, branch where every 192-site window costs at least fifteen.
Use with the other branch, frontier.both_sides. See SHIELD.md.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from random import Random
from struct import pack, unpack
from time import perf_counter
from replay import U, I, P, require, complete
from witness import hits

BATCHES = 8192
BITS = 20


def function(dll):
    visit = dll.shield
    visit.argtypes = [I, I, I, I, I, U, P, U, P]
    visit.restype = U
    return visit


def prefixes():
    order = list(range(1 << (BITS - 1)))
    Random(7762267).shuffle(order)
    return order


def cost(s, cap=7, ramp=24, stride=0):
    hh = hits(s)
    if len(hh) > cap or any(i == 0 or i + 4 * h == len(s) - 1 or h > 22 for i, h in hh):
        return -1
    price = 0
    for i, h in hh:
        a = len(s) - 1 - 2 * (i + 2 * h)
        price += max(-ramp, min(ramp, a)) + stride * ((a > 0) - (a < 0))
    return len(hh) if price <= (cap - len(hh)) * (ramp + stride) else -1


def leaf(lo, hi, n):
    x = lo + ((hi % (1 << 56)) << 64)
    require(x < 1 << n, "shield length")
    return format(x, f"0{n}b").encode(), hi >> 56


def one(dll, visit, index, heads, cache=None):
    heads = tuple(heads)
    tail = sha256(b"".join(h.to_bytes(4, "little") for h in heads)).hexdigest()
    name = f"shield-{index}-{tail}"
    cached = None if cache is None else cache.get(name)
    if cached is not None:
        row = unpack("<41Q32s", cached)
        return row[:41], row[41]
    visits = (U * (8 * 98))()
    raw = (U * (2 * 100000))()
    digest = sha256()
    values = [0] * 41
    for head in heads:
        k = visit(97, 7, 24, 0, BITS, head, raw, len(raw) // 2, visits)
        if k > len(raw) // 2:
            require(k <= 50000000, "shield buffer")
            raw = (U * (2 * k))()
            scratch = (U * len(visits))()
            require(visit(97, 7, 24, 0, BITS, head, raw, k, scratch) == k, "shield resize")
        if not k:
            continue
        digest.update(memoryview(raw).cast("B")[: 16 * k])
        for j in {0, k // 2, k - 1}:
            t, q = leaf(raw[2 * j], raw[2 * j + 1], 97)
            require(int(t[:BITS], 2) == head and cost(t) == q >= 0, "shield sample")
        for f in (1, 0):
            stats, words = complete(dll, False, raw, k, (195, f, 15, 7, 1 - f), 97, 48)
            require(not words and not sum(stats[2]), ("survivor", f, words[:1]))
            offset = 9 + 16 * f
            for j in range(8):
                values[offset + j] += stats[0][j]
                values[offset + 8 + j] += stats[1][j]
    # At height 77 there are at most 64 * 2**57 nodes in this batch.
    # Its exact count bounds all the following levels without wraparound.
    require(len(heads) <= 64 and sum(visits[77 * 8 : 78 * 8]) < 1 << 44, "shield visit limit")
    values[0] = sum(visits)
    values[1:9] = visits[8 * 97 :]
    require(values[1:9] == values[25:33], "odd fixed classes")
    ds = digest.digest()
    if cache is not None:
        cache.put(name, pack("<41Q32s", *values, ds))
    return tuple(values), ds


def run(dll, jobs, cache=None):
    order = prefixes()
    visit = function(dll)
    totals = [0] * 41
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        tasks = [pool.submit(one, dll, visit, j, order[j::BATCHES], cache) for j in range(BATCHES)]
        for count, job in enumerate(as_completed(tasks), 1):
            values, _ = job.result()
            totals = [a + b for a, b in zip(values, totals)]
            if count % 128 == 0:
                print(
                    "shield",
                    count,
                    BATCHES,
                    round(perf_counter() - start, 1),
                    totals[0],
                    flush=True,
                )
    require(totals[1:9] == totals[25:33], "total odd fixed classes")
    print("Fixed visits and completions by charge", totals[0], totals[1:9])
    for f in (0, 1):
        offset = 9 + 16 * f
        print(
            "Fixed parity, seeds and visits",
            f,
            totals[offset : offset + 8],
            totals[offset + 8 : offset + 16],
        )
    return totals
