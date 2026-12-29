"""The length-198 branch with at least one 192-window of cost at most 15.

Default: replay from the compressed through-15 list using byte lanes.
Optionally check the output of the raw enumeration using the C extension.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import lzma
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import near
from quick16 import at_least, base, extra, hits, need, normal

LABEL = "1ab33f979ecb6ff693091bc9b1e37f4e3c4d831105694a416f1687cb203a4bb9"


def include(found, s):
    found.add(normal(s))
    found.add(normal(s[::-1]))


def grow(cols, t, unit, found, allow_left=True):
    # Left first, then right. Clip all exhausted lanes to 19.
    if len(cols)==198:
        mask = unit ^ at_least(t,19,unit)
        while mask:
            i = mask.bit_length()-1
            include(found, "".join(str((v>>i)&1) for v in cols))
            mask ^= 1<<i
        return
    for left in ((True,False) if allow_left else (False,)):
        toward = cols[::-1] if left else cols
        for v in (0,unit):
            score = t + extra(toward,v,unit,1,45)
            dead = at_least(score,19,unit)
            if dead==unit:
                continue
            cost = (score & (31*(unit^dead))) | (19*dead)
            grow(([v]+cols if left else cols+[v]),cost,unit,found,left)


def compressed():
    seen = 0
    digest = sha256()
    found = set()
    start = time.perf_counter()
    with lzma.open(base.FILE,"rb") as f:
        while data := f.read(24*base.BLOCK):
            count, r = divmod(len(data),24)
            need(not r,"partial input")
            digest.update(data)
            unit = int.from_bytes(b"\x01"*count,"little")
            cols = list(base.columns(data,unit))
            t,_ = base.root(cols,unit)
            grow(cols,t,unit,found)
            seen += count
            if seen % (base.BLOCK*256) == 0:
                print(seen, "input words",len(found),"readings",
                      round(time.perf_counter()-start,1),flush=True)
    need(seen==base.NUMBER and digest.hexdigest()==base.DIGEST,"roots")
    return found


def raw_extension(lib,folder):
    fn = near.library(lib)
    found = set()
    n = leaves = 0
    versions = set()
    for j in range(2*near.PARTS):
        d,raw = near.fifteen.read(folder,j)
        versions.add((tuple(d["build"]),d["joined"]["span"]))
        n += len(raw)//40
        result = near.collect(fn,raw,198,18)
        leaves += len(result)
        for word in result:
            include(found,word)
    need((n,leaves,len(versions))==(10113328,724,1),"raw data",n,leaves)
    print("Raw inputs and leaves",n,leaves)
    return found


def check(found):
    freq = Counter()
    extensions = [Counter(), Counter()]
    for s in found:
        need(len(s)==198 and set(s)=={"0","1"} and s[0]=="0","format")
        c = hits(s)
        need(sum(c.values())==22 and sum(c[d] for d in range(1,46))==18 and
             c[27]==c[46]==c[47]==2 and c[48]==c[49]==0,"counts")
        profile = tuple(sum(v for d,v in hits(s[i:i+192]).items() if d<=45)
                        for i in range(7))
        need(profile==(14,13,13,12,13,13,14),"windows",profile)
        freq[c[44]] += 1
        for bit in "01":
            for k,word in enumerate((bit+s,s+bit)):
                extensions[k][sum(t for d,t in hits(word).items() if d<=45)] += 1
    digest = sha256("".join(sorted(found)).encode("ascii")).hexdigest()
    need(len(found)==114 and digest==LABEL,"readings")
    need(freq=={12:4,13:16,14:32,15:40,16:22},"step 44")
    need(extensions==[{20:119,21:41,22:55,23:13}]*2, "extensions")
    print("Extensions on each end",sorted(extensions[0].items()))
    print("198 readings",len(found),"step 44",sorted(freq.items()),digest)
    print("Only the branch with a cheap 192-site window. Completeness uses the root search.")


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--library",type=Path)
    p.add_argument("--folder",type=Path)
    p.add_argument("--list", action="store_true",help="only check the terminal list")
    args = p.parse_args()
    need(bool(args.folder)==bool(args.library),"supply both arguments or neither")
    rows = (Path(__file__).with_name("rows198.txt")).read_text(encoding="ascii").splitlines()
    need(rows==sorted(set(rows)),"list order")
    if args.list:
        need(not args.library,"choose one check")
        check(set(rows))
    else:
        generated = raw_extension(args.library,args.folder) if args.library else compressed()
        need(sorted(generated)==rows,"terminal list mismatch")
        check(generated)
