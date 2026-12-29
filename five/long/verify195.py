"""Audit the 8192 shield batches. See SHIELD.md for the two branches.

By default read the transcript. Only --library with --batch/--all
recomputes any part of the underlying search. Run in five/long.
"""

from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from struct import Struct
from time import perf_counter
import lzma

import shield
from replay import load, require

HERE = Path(__file__).resolve().parent
FILE = HERE / "shield.xz"
# header = magic, SHA-256 of (index,heads) in the schedule
HEADER = Struct("<8s32s")
# number of visits through the generator, counts by cost and parity
# as in shield.one, then level 77 and SHA-256 of the fixed inputs
ROW = Struct("<42Q32s")
MAGIC = b"SHLD195A"
U32 = Struct("<I")


def schedule():
    order = shield.prefixes()
    require(len(order) == 1 << 19 and sorted(order) == list(range(1 << 19)), "prefixes")
    digest = sha256()
    for i in range(shield.BATCHES):
        heads = order[i::shield.BATCHES]
        require(len(heads) == 64, "batch size")
        digest.update(U32.pack(i))
        for h in heads:
            digest.update(U32.pack(h))
    return order, digest.digest()


def audit(path, key):
    body = lzma.decompress(path.read_bytes())
    require(len(body) == HEADER.size + shield.BATCHES * ROW.size, "transcript length")
    require(HEADER.unpack_from(body) == (MAGIC, key), "transcript schedule")
    rows = []
    total = [0] * 41
    top = 0
    digest = sha256()
    for i in range(shield.BATCHES):
        row = ROW.unpack_from(body, HEADER.size + i * ROW.size)
        v, level, fp = row[:41], row[41], row[42]
        require(level < 2**44 and sum(v[1:9]) <= level * 2**20, (i, "level 77"))
        require(sum(v[1:9]) + level <= v[0], (i, "visits"))
        require(v[1:9] == v[25:33], (i, "odd parity"))
        require(sum(v[9:17]) <= 2 * sum(v[1:9]), (i, "even parity"))
        require(all(a <= b for j in (9,25) for a,b in zip(v[j:j+8], v[j+8:j+16])),
                (i, "visits per seed"))
        if sum(v[1:9]) == 0:
            require(fp == sha256().digest() and not any(v[9:]), (i, "empty"))
        digest.update(U32.pack(i))
        digest.update(fp)
        top = max(level, top)
        total = [a + b for a,b in zip(total, v)]
        rows.append((v, fp))
    print("Transcript SHA-256 (uncompressed)", sha256(body).hexdigest())
    print("Indexed digest of fixed batches", digest.hexdigest())
    print("Batches, maximum level 77, fixed visits", len(rows), top, total[0])
    print("Fixed words by hits", total[1:9])
    for f in (0, 1):
        j = 9 + 16 * f
        print("Parity, seeds, visits", f, total[j:j+8], total[j+8:j+16])
    return rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=FILE)
    parser.add_argument("--library", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--batch", type=int, nargs="+")
    group.add_argument("--all", action="store_true")
    args = parser.parse_args()
    require(args.jobs > 0, "job count")
    ids = list(range(shield.BATCHES)) if args.all else (args.batch or [])
    require((args.library is not None) == bool(ids), "use --library with --batch or --all")
    require(len(set(ids)) == len(ids) and all(0 <= j < shield.BATCHES for j in ids), "batch ids")
    order, key = schedule()
    rows = audit(args.file, key)
    if not ids:
        print("Transcript only. No search rerun.")
        return
    dll = load(args.library.resolve())
    visit = shield.function(dll)
    start = perf_counter()

    def compare(i):
        result = shield.one(dll, visit, i, order[i::shield.BATCHES])
        require(result == rows[i], (i, "rerun"))
        return i

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for j, i in enumerate(pool.map(compare, ids), 1):
            if j <= 10 or j % 128 == 0 or j == len(ids):
                print("Checked", j, "of", len(ids), "batch", i, "seconds",
                      round(perf_counter() - start, 1), flush=True)
    print("All requested shield batches agree. Check the other branch separately.")


if __name__ == "__main__":
    main()
