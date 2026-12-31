"""Independent readback of the width-196 terminal words and the boundary test.

Count runs of five by comparing the two endpoints, centre, and inner pair.
This file does not call either of the native searches or their readers.
"""
from collections import Counter
from hashlib import sha256
import json
import lzma
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "extra"
LABEL = "7b896bde235cea3db4203450b6ecfac2746770e085dc7477b4b1976761a9473e"


def need(ok,*info):
    if not ok:
        raise ArithmeticError(info)


def normal(s):
    return s if s.startswith("0") else s.translate(str.maketrans("01","10"))


def read(name, expected):
    total = 0
    with lzma.open(BASE / name,"rb") as f:
        for i in range(8192):
            row = json.loads(f.readline())
            raw = bytes.fromhex(row[-1])
            need(row[0] == i and row[-3]*25 == len(raw) and
                 sha256(raw).hexdigest() == row[-2], "record",name,i)
            total += row[-3]
            for p in range(0,len(raw),25):
                value = int.from_bytes(raw[p:p+25], "big")
                need(value < 2**196, "value",i)
                yield f"{value:0196b}"
        need(not f.read(1) and total == expected, "size",name,total)


def hits(s):
    n = len(s)
    x = int(s,2)
    num = 0
    for d in range(1,(n-1)//4+1):
        centre = x >> (2*d)
        unequal = ((x ^ centre) | ((x >> (4*d)) ^ centre) |
                   ((x >> d) ^ centre) | ((x >> (3*d)) ^ centre))
        num += ((~unequal) & ((1 << (n-4*d))-1)).bit_count()
    return num


def literal(s):
    # Step loop is replaced by a loop over pairs of endpoints.
    return sum(s[i:j+1:(j-i)//4] == 5*s[i]
               for i in range(len(s)) for j in range(i+4,len(s),4))


def run():
    words = set()
    for name,n in (("end17.jsonl.xz",105996), ("rim17.jsonl.xz",0)):
        for s in read(name,n):
            words.update((normal(s),normal(s[::-1])))
    key = sha256("".join(sorted(words)).encode("ascii")).hexdigest()
    need(key == LABEL and len(words) == 42290, "readings", key)
    best = []
    for s in sorted(words):
        t = hits(s)
        need(t >= 17,"low cost",s)
        if t == 17:
            best.append(s)
    need(len(best) == 282, "minimizers")
    tested = Counter()
    upper = set()
    for s in best:
        for a,b in (("0","0"),("0","1"),("1","0"),("1","1")):
            for t in (a+b+s,a+s+b,s+a+b):
                score = hits(t)
                tested[score] += 1
                if score == 19:
                    upper.add(normal(t))
    need(sum(tested.values()) == 3384 and min(tested) == 19 and
         tested[19] == 716, "two-site extension",tested)
    orbits = {min(s,normal(s[::-1])) for s in upper}
    need(len(upper) == 632 and len(orbits) == 316, "normalization")
    need(all(literal(s) == 19 for s in orbits), "literal upper bound")
    print("196 readings",len(words),"at 17",len(best))
    print("Extension scores",sorted(tested.items()))
    print("Cost-19 children up to colour",len(upper),"also up to reversal",len(orbits))
    print("Example",min(orbits))
    print("The prior lists need their own completeness proof.")


if __name__ == "__main__":
    run()
