"""Try all ways to extend a stored low-cost 192-site window to 196.

This checks the first branch of SIXTEEN.md from the compressed through-15 list.
It does not prove that the input list is exhaustive.
"""
from collections import Counter
from hashlib import sha256
import lzma
from pathlib import Path
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import quick15 as base
from quick15 import need, extra, at_least

DIGEST = "26445e25ce254bbe519034dfabdd03bbca08b33b8a5867325d73dc44ca176d61"
FLIP = str.maketrans("01","10")


def normal(s):
    return s if s[0]=="0" else s.translate(FLIP)


def additions(cols, t, unit, reverse=False):
    for v in (0,unit):
        a = t + extra(cols[::-1] if reverse else cols, v, unit)
        dead = at_least(a,17,unit)
        if dead == unit:
            continue
        # The previous clips at 17 guarantee a <= 17+45 = 62 per byte.
        live = unit ^ dead
        cost = (a & (31*live)) | (17*dead)
        yield ([v]+cols if reverse else cols+[v]), cost


def finish(cols, t, unit, found, allow_right=True):
    """The right-hand letters come first, with one switch to the left."""
    if len(cols)==196:
        mask = unit ^ at_least(t,17,unit)
        while mask:
            low = mask & -mask
            j = low.bit_length()-1
            s = "".join(str((v>>j)&1) for v in cols)
            found.add(normal(s))
            found.add(normal(s[::-1]))
            mask -= low
        return
    if allow_right:
        for cs, cost in additions(cols,t,unit):
            finish(cs,cost,unit,found)
    for cs,cost in additions(cols,t,unit,True):
        finish(cs,cost,unit,found,False)


def hits(s):
    return Counter(d for d in range(1,(len(s)-1)//4+1) for i in range(len(s)-4*d)
                   if s[i:i+4*d+1:d] in ("00000","11111"))


def check(data):
    h = sha256()
    for s in sorted(data):
        need(len(s)==196 and s[0]=="0" and set(s)=={"0","1"}, "word format")
        hist = hits(s)
        need(sum(hist.values())==20 and hist[44]>=10 and
             hist[46]==hist[47]==hist[27]==2 and hist[48]==0, "costs", s)
        for c in "01":
            ext = hits(s+c)
            need(sum(ext[i] for i in range(1,46))>16, "197 extension")
        h.update(s.encode("ascii"))
    print("At most 16",len(data),h.hexdigest(),flush=True)
    need(len(data)==342 and h.hexdigest()==DIGEST, "196 list")


def run():
    t0 = time.perf_counter()
    found = set()
    h = sha256()
    seen = 0
    with lzma.open(base.FILE,"rb") as stream:
        while raw := stream.read(24*base.BLOCK):
            count, rem = divmod(len(raw),24)
            need(not rem,"incomplete record")
            h.update(raw)
            unit = int.from_bytes(b"\x01"*count,"little")
            cols = list(base.columns(raw,unit))
            t,_ = base.root(cols,unit)
            finish(cols,t,unit,found)
            seen += count
            if seen % (base.BLOCK*256) == 0:
                print(seen, "input words",len(found),"readings",round(time.perf_counter()-t0,1),flush=True)
    need(seen==base.NUMBER and h.hexdigest()==base.DIGEST,"roots")
    check(found)
    print("Cheap-window branch only. Completeness requires the underlying search.")
    return found


if __name__=="__main__":
    run()
