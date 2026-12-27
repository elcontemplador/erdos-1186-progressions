"""Longer, weighted local check. See WEIGHTED.md and FINITE.md.
Run with no cache for a fresh computation. Optional checkpoints must
be private to this experiment. Each fixed word is used in both parities
in the tilted searches.
"""

from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from time import perf_counter
from hashlib import sha256
import argparse
import ctypes as C
import random

import checkpoint
import replay as p
from replay import U, I, P, require
from extend import inside, profile, first
from witness import hits

# (internal cost, clipping parameter, extra sign term, prefix length,
# randomization seed, number of batches). Order affects load balance only.
MODES = {
    6: (6, 24, 0, 19, 1129011, 2048),
    7: (7, 26, 4, 20, 2741641, 4096),
    8: (7, 24, 0, 20, 2741641, 4096),
}  # row 8 is the complementary seven-hit search


def function(dll, mode=6):
    visit = dll.special7 if mode == 8 else dll.tilt
    visit.argtypes = [I, I, I, I, I, U, P, U, P]
    visit.restype = U
    return visit


def orientation(s, mode, d, e, special=22):
    goal = MODES[mode][0]
    hh = hits(s, 22)
    if mode == 8:
        if len(hh) != goal or not any(h == special for j, h in hh):
            return False
        hh = [(j, h) for j, h in hh if h != special]
    elif len(hh) != goal or goal == 7 and any(h == 22 for j, h in hh):
        return False
    return (
        sum(
            max(-d, min(d, k)) + e * ((k > 0) - (k < 0))
            for j, h in hh
            for k in (len(s) - 1 - 2 * (j + 2 * h),)
        )
        <= 0
    )


def generate(visit, n, goal, d, e, b, h, raw, stat):
    cap = len(raw) // 2
    count = visit(n, goal, d, e, b, h, raw, cap, stat)
    if count > cap:
        require(count <= 50000000, "tilt buffer")
        raw = (U * (2 * count))()
        scratch = (U * (8 * 97))()
        require(visit(n, goal, d, e, b, h, raw, count, scratch) == count, "tilt replay")
    return raw, count


def batch_name(mode, index, heads):
    # A resumed search need not have the same version of random.shuffle.
    tag = sha256(b"".join(h.to_bytes(4, "little") for h in heads)).hexdigest()
    return f"tilt-{mode}-{index}-{tag}"


def batch(dll, visit, mode, index, heads, cache):
    goal, d, e, b, _, _ = MODES[mode]
    heads = tuple(heads)
    key = batch_name(mode, index, heads)
    jobs = [(192, f, 14, goal, 0) for f in (0, 1)]
    label = jobs[0]
    saved = checkpoint.fetch(cache, key, jobs)
    if saved is not None:
        return saved
    # In the per-parity table the three rows contain fixed classes,
    # completion visits, and outputs at the chosen cost. Store the total
    # number of fixed generator visits in the unused column zero of the
    # visit row for the first parity only.
    counts = {job: [[0] * 8 for _ in range(3)] for job in jobs}
    answers = {job: [] for job in jobs}
    raw = (U * (2 * 250000))()
    stat = (U * (8 * 97))()
    for head in heads:
        raw, num = generate(visit, 96, 22 if mode == 8 else goal, d, e, b, head, raw, stat)
        if not num:
            continue
        for j in {0, num // 2, num - 1}:
            t = raw[2 * j] + (raw[2 * j + 1] << 64)
            require(t >> (96 - b) == head and orientation(f"{t:096b}", mode, d, e), "tilt sample")
        # No hit count is stored by tilt.c. All of these entries have
        # exactly the requested count. Put it in the completion header.
        for j in range(1, 2 * num, 2):
            raw[j] |= goal << 56
        for job in jobs:
            table, rows = p.complete(dll, False, raw, num, job, initial=96)
            require(table[0][goal] == num, "tilt fixed words")
            for dest, part in zip(counts[job], table):
                dest[goal] += part[goal]
            answers[job].extend(rows)
    # At most 128 * 2**(75-19) nodes reach depth 75. Each has at
    # most 2**21 descendants at any one later depth.
    require(
        len(heads) <= 128 and b >= 19 and sum(stat[75 * 8 : 76 * 8]) < 1 << 43, "tilt visit limit"
    )
    require(counts[label][0][goal] == stat[8 * 96 + goal], "tilt leaves")
    counts[label][1][0] = sum(stat)
    if cache is not None:
        checkpoint.save(cache, key, jobs, counts, answers)
    return counts, answers


def tilted(dll, mode, jobs, cache):
    goal, _, _, b, seed, batches = MODES[mode]
    heads = list(range(1 << (b - 1)))
    random.Random(seed).shuffle(heads)
    visit = function(dll, mode)
    totals = [0] * 4
    found = [[], []]
    begin = perf_counter()
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        futures = [
            ex.submit(batch, dll, visit, mode, j, heads[j::batches], cache) for j in range(batches)
        ]
        for k, fut in enumerate(as_completed(futures), 1):
            counts, words = fut.result()
            for f in (0, 1):
                job = (192, f, 14, goal, 0)
                c = counts[job]
                require(len(words[job]) == c[2][goal], "output size")
                totals[0] += c[1][0]
                totals[1] += c[0][goal]
                totals[2] += c[1][goal]
                totals[3] += c[2][goal]
                found[f].extend(words[job])
            if k % 64 == 0:
                print("tilt", mode, k, "/", batches, round(perf_counter() - begin, 1), flush=True)
    require(totals[1] % 2 == 0, "parities")
    print(
        "tilt",
        mode,
        "fixed visits, both parity placements, completion visits, outputs",
        totals,
        flush=True,
    )
    for f, words in enumerate(found):
        words.sort()
        digest = sha256()
        for i, w in enumerate(words):
            require(not i or w != words[i - 1], "duplicate in tilt")
            digest.update(w)
        print("tilt", mode, "parity", f, "words", len(words), digest.hexdigest(), flush=True)
    return found


def extensions(words):
    reached = set()
    for s in words:
        for i in (0, 1):
            w = s + bytes([48 + i])
            if len(profile(w)) > 13:
                continue
            require(len(profile(w)) == 13, ("truncated 193", w))
            require(len(hits(w)) >= 14, ("193", w))
            reached.add(w)
    for w in reached:
        for i in (0, 1):
            u = w + bytes([48 + i])
            require(len(profile(u)) >= 14, ("194", u))
    print("orientations up to colour, through 13 hits", len(words), len(reached), 0)
    print(
        "Full counts at 193 for those extensions",
        sorted(Counter(len(hits(s)) for s in reached).items()),
    )


def analyze(groups, extended=False, full=False):
    require(not full or extended, "use all four rows for the width-195 extension")
    cheap = set()
    all_roots = {}
    for mode, f, words in groups:
        goal = 5 if mode == 5 else MODES[mode][0]
        hist = Counter()
        for s in words:
            require(len(s) == 192 and s[f::2][-1] == 48 and set(s) <= set(b"01"), "word")
            q = inside(s[f::2])
            steps = profile(s)
            T = len(steps)
            r = sum(h % 2 == 0 for h in steps) - q
            B = steps.count(44)
            require(T <= 14 and T + q - r <= 14 and (q <= 5 if goal == 5 else q == goal), "budgets")
            if goal in (6, 7):
                # The generator puts the first chosen bit at the high end.
                _, d, e, *_ = MODES[mode]
                require(orientation(s[f::2][::-1], mode, d, e), "orientation")
            if q > r:
                continue
            require(T >= 12 and 2 * T + B >= 30, ("price", s, T, B))
            hist[T, B] += 1
            if T <= 13:
                cheap.add(first(s))
                cheap.add(first(s[::-1]))
            if extended:
                root = min(first(s), first(s[::-1]))
                require(all_roots.setdefault(root, T) == T, "orientation changed count")
        print("checked", mode, f, sorted(hist.items()), flush=True)
    extensions(cheap)
    if extended:
        from frontier import follow

        follow(all_roots)
        if full:
            from frontier import both_sides

            both_sides(all_roots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--library", type=Path, default=p.DEFAULT)
    parser.add_argument("--part", choices=[5, 6, 7, 8, 9], type=int, help="one partial search only")
    parser.add_argument(
        "--extended",
        action="store_true",
        help="also run row 8 and follow all words through cost 14",
    )
    parser.add_argument(
        "--full195",
        action="store_true",
        help="also check full width 195, including the shielded search",
    )
    opt = parser.parse_args()
    require(not opt.full195 or opt.part is None, "--full195 requires every search")
    if opt.full195:
        opt.extended = True
    require(1 <= opt.jobs <= 64, "jobs")
    from witness import check

    check()
    cache = checkpoint.Store(opt.cache, opt.library) if opt.cache else None
    dll = p.load(opt.library)
    if opt.part == 9:
        from shield import run

        run(dll, opt.jobs, cache)
        print("Shielded branch only.")
        return
    todo = [opt.part] if opt.part else [5, 6, 7] + ([8] if opt.extended else [])
    groups = []
    for goal in todo:
        if goal == 5:
            rows = p.search(dll, True, opt.jobs, 5, True, cache=cache)
            groups.append((5, 0, rows[192, 0, 14, 5, 0]))
        else:
            for f, v in enumerate(tilted(dll, goal, opt.jobs, cache)):
                groups.append((goal, f, v))
    analyze(groups, opt.extended or opt.part == 8, opt.full195)
    if opt.full195:
        from shield import run

        run(dll, opt.jobs, cache)
        print("All five searches and extensions through width 195 passed.")
        return
    print(
        "Partial run only."
        if opt.part
        else (
            "All four searches and extensions passed." if opt.extended else "Three searches passed."
        )
    )


if __name__ == "__main__":
    main()
