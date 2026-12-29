"""Read the whole 196-site computation, count hits and try both extensions.

Use the end and rim directories from width196.py. No reference result is
used for pruning. See SEVENTEEN.md for the two coverage arguments.
"""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import width196 as w
from width196 import rb, need, near, blocks

def distribution(x,n):
    """Count even the long steps. Bit i is the site n-1-i."""
    need(0 <= x < (1 << n), "word size", n)
    result = Counter()
    for d in range(1,(n-1)//4 + 1):
        diff = x ^ (x >> d)
        two = diff | (diff >> d)
        hits = ~(two | (two >> (2*d))) & ((1 << (n - 4*d)) - 1)
        if hits:
            result[d] = hits.bit_count()
    return result


def short(dist):
    return sum(k for d,k in dist.items() if d <= 45)


def controls():
    for s in (near.SAMPLE, near.EXAMPLE[:196], near.EXAMPLE, "0"*197,
              "01101"*40, "1"*206, "001001"*33):
        a = near.direct(s)
        n = len(s)
        need(distribution(int(s,2),n) == a, "direct", n)
        need(distribution(int(s[::-1],2),n) == a, "reverse", n)
        need(distribution(int(s.translate(rb.FLIP),2),n) == a, "invert", n)
        x = rb.first(int(s,2),n)
        c = short(a)
        for t in (c,c+1,c+2,c+3,c+5,c+21):
            kids = rb.extend({x:c},n,t)
            for bit in (0,1):
                y = 2*x+bit
                price = short(near.direct(rb.digits(y,n+1)))
                need(kids.get(y) == (price if price <= t else None), "append", n, t)
    print("Direct word and extension controls passed.")


def find(folder, mode, sample):
    if sample:
        return [i for i in range(w.COUNT) if (folder/f"{i:04}.json").exists()]
    return list(range(w.COUNT))


def rows(folder, mode, sample):
    parts = find(folder, mode, sample)
    if not parts:
        need(sample, "missing case")
        print(mode, "no batches in this sample")
        return
    first = blocks.get_json(folder/f"{parts[0]:04}.json")
    span, build = first["span"], first["build"]
    need(1 <= span <= 96 and len(build)>0, "metadata")
    counters = Counter()
    inner = Counter()
    digest = hashlib.sha256()
    for j in parts:
        doc, raw = w.read(folder, j, mode, span, build)
        stats = doc["stats"]
        counters.update({"batches":1, "placements":sum(stats[::3]),
                         "visits":sum(stats[1::3]), "interior":sum(stats[2::3]),
                         "raw":doc["raw"], "stored":doc["n"]})
        if mode == "end":
            inner.update({i:k for i,k in enumerate(doc["hist"]) if k})
        prev = -1
        for offset in range(0,len(raw),25):
            x = int.from_bytes(raw[offset:offset+25],"big")
            need(prev < x < 1<<196, "range or order", mode, j)
            prev = x
            yield x
        digest.update(j.to_bytes(2,"big"))
        digest.update(bytes.fromhex(doc["fixed"]))
        digest.update(bytes.fromhex(doc["answers"]))
        digest.update(bytes.fromhex(doc["words"]))
    print(mode, "span", span, dict(counters))
    if inner:
        print(mode, "interior by T", sorted(inner.items()))
    print(mode, "label", digest.hexdigest(), flush=True)


def combine(end, rim, sample):
    tab = {}
    for folder, mode in ((end,"end"),(rim,"rim")):
        before = len(tab)
        for x in rows(folder, mode, sample):
            k = rb.first(x,196)
            if k in tab:
                continue
            t = short(distribution(k,196))
            need(t<=17,"bad output",mode,k)
            tab[k] = t
            tab[rb.first(int(rb.digits(k,196)[::-1],2),196)] = t
        print("additional readings",mode,len(tab)-before,flush=True)
    return tab


def check_words(tab, n, save=None):
    counts = Counter()
    labels = hashlib.sha256()
    example = {}
    out = None
    if save:
        save.mkdir(parents=True,exist_ok=True)
        out = (save/f"{n}.txt").open("xb")
    try:
        for i,k in enumerate(sorted(tab)):
            s = rb.digits(k,n)
            c = distribution(k,n)
            t = short(c)
            a = sum(c.values())
            need(t==tab[k] and s[0]=="0" and t<=17,"wrong cost",n)
            if i<8 or i%257==0:
                need(c==near.direct(s),"scalar count",n,i)
            counts[t,a,c[44]] += 1
            if (t,a) not in example:
                example[t,a] = s
            data = s.encode("ascii")
            labels.update(data)
            if out:
                out.write(data+b"\n")
    finally:
        if out:
            out.close()
    print(n, "readings up to colour", len(tab), "SHA-256", labels.hexdigest())
    print(n, "by (T,A,B)", sorted(counts.items()))
    if example:
        print(n, "witness at lowest A on this list", min(example,key=lambda v:v[::-1]),
              example[min(example,key=lambda v:v[::-1])])
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end",type=Path)
    p.add_argument("rim",type=Path)
    p.add_argument("--sample",action="store_true")
    p.add_argument("--save",type=Path,help="new directory for the ordered lists")
    opt = p.parse_args()
    if opt.save:
        need(not opt.save.exists(),"choose a new list directory")
    controls()
    table = combine(opt.end,opt.rim,opt.sample)
    for n in range(196,207):
        check_words(table,n,opt.save)
        if not table:
            break
        table = rb.extend(table,n,17)
    if opt.sample:
        print("Partial run only. No completeness conclusion.")
    else:
        print("Both cases read in full.")


if __name__=="__main__":
    main()
