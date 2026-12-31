"""Small independent reader for the width-198 run. No native libraries needed.

The transcript checks bookkeeping, NOT the absence of omitted search nodes.
Use --from-run to verify the JSON files of a fresh search against the archive.
Use --write PATH with --from-run to create a new archive instead.
"""
from argparse import ArgumentParser
from contextlib import ExitStack
from hashlib import sha256
import json
import lzma
from pathlib import Path
import math
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import heads

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "records.jsonl.xz"
BATCHES, PER = 16384, 32
PARAMS = [99, 24, 9, 24, 1, 20]
EMPTY = sha256(b"").hexdigest()
HEX = re.compile("[0-9a-f]{64}")
FIELDS = ("j", "sizes", "hist", "stats", "digests")
EXTRA = ("build","seconds","heads","params","span","solutions")
MOD = 1 << 19


def require(ok, *info):
    if not ok:
        raise ValueError(info)


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",",":"),
                      allow_nan=False).encode("ascii")


def ints(x, n):
    return isinstance(x, list) and len(x) == n and all(
        type(t) is int and 0 <= t < 2**64 for t in x)


def full(folder, j, versions):
    doc = json.loads((folder / f"{j:05d}.json").read_bytes())
    require(set(doc) == {"summary", "check"}, j, "wrapper")
    r = doc["summary"]
    require(doc["check"] == sha256(canon(r)).hexdigest(), j, "checksum")
    require(set(r) == set(FIELDS+EXTRA), j, "fields")
    require(ints(r["heads"], PER) and all(t < MOD for t in r["heads"]),
            j, "heads")
    # Invert the permutation rather than generate the heads in search order.
    inv = pow(324173, -1, MOD)
    require(all((h-82357)*inv % MOD == j*PER+i for i,h in enumerate(r["heads"])),
            j, "head order")
    require(ints(r["params"],6) and r["params"] == PARAMS and
            type(r["span"]) is int and r["span"] == 4, j, "parameters")
    require(r["solutions"] == [], j, "nonempty output", r["solutions"][:1])
    require(type(r["seconds"]) in (int,float) and math.isfinite(r["seconds"])
            and r["seconds"] >= 0, j, "time")
    require(len(r["build"]) == 8 and all(HEX.fullmatch(t) for t in r["build"]),
            j, "build")
    versions.add(tuple(r["build"]))
    require(len(versions) == 1, j, "mixed build")
    return [r[k] for k in FIELDS]


def validate(row, j):
    i, sizes, hist, z, digests = row
    require(type(i) is int and j == i and 0 <= i < BATCHES, j, "order")
    require(ints(sizes, PER) and max(sizes) <= 2**24, j, "sizes")
    require(ints(hist,110) and ints(z,60), j, "counters")
    by_q, levels = hist[:10], hist[10:]
    require(sum(sizes) == sum(by_q) <= levels[99], j, "output counts")
    require(not any(levels[:20]) and levels[20] <= PER, j, "root counts")
    require(all(levels[k+1] <= 2*levels[k] for k in range(20,99)), j, "growth")
    require(levels[76] < 2**41, j, "overflow guard")
    for p in range(20):
        roots, nodes, answers = z[3*p:3*p+3]
        require(roots == by_q[p//2] and nodes >= roots and answers == 0,
                j, "completion", p)
        require(roots or not nodes, j, "visits without an input")
    heads.test_batch(j, sizes, hist)
    first, last = digests
    require(HEX.fullmatch(first) and (first == EMPTY) == (sum(sizes) == 0),
            j, "fixed digest")
    require(last == EMPTY, j, "output digest")


def process(folder=None, target=None, archive=ARCHIVE):
    require(target is None or folder is not None, "writing needs a run")
    versions = set()
    label = sha256()
    gen = [0]*110
    comp = [0]*60
    peak = peak76 = 0
    with ExitStack() as stack:
        if target is None:
            inp = stack.enter_context(lzma.open(archive, "rb"))
        else:
            out = stack.enter_context(lzma.open(target, "xb", preset=2))
        for j in range(BATCHES):
            if target is None:
                line = inp.readline()
                require(line, j, "early EOF")
                row = json.loads(line)
                require(canon(row)+b"\n" == line, j, "encoding")
                if folder is not None:
                    require(row == full(folder,j,versions), j, "rerun mismatch")
            else:
                row = full(folder,j,versions)
                line = canon(row)+b"\n"
                out.write(line)
            validate(row, j)
            label.update(line)
            peak = max(peak, max(row[1]))
            peak76 = max(peak76, row[2][86])
            gen = [a+b for a,b in zip(gen, row[2], strict=True)]
            comp = [a+b for a,b in zip(comp, row[3], strict=True)]
        if target is None:
            require(not inp.read(1), "trailing data")
    require(BATCHES*PER == MOD, "coverage")
    print("Batches / heads", BATCHES, MOD)
    print("Peak per head / peak per batch at depth 76", peak, peak76)
    print("Totals at depths 20 through 25", *gen[30:36])
    print("Fixed candidates by cost", *gen[:10])
    print("Generated / fixed nodes", sum(gen[:10]), sum(gen[10:]))
    print("Placements / free visits / outputs",
          sum(comp[::3]), sum(comp[1::3]), sum(comp[2::3]))
    print("Canonical transcript SHA-256", label.hexdigest())
    print("Bookkeeping passed. Exhaustiveness requires the searches.")
    require(label.hexdigest() ==
            "0e3b0b536160585251faaf2b46996f7cdd8d20335834b83eac86c6037bb9cc26",
            "different canonical transcript")
    return label.hexdigest()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--from-run", type=Path)
    p.add_argument("--write", type=Path)
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    args = p.parse_args()
    process(args.from_run, args.write, args.archive)
