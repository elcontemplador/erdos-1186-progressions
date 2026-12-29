"""Width 195 by extending every through-15 root at all four offsets."""
from collections import Counter
import argparse
from hashlib import sha256
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import near
from near import PARTS, fifteen, rb, need

UPPER="010010101101111000101110100100001000011101000101101111011110001011100001000010010111010001011011110110100010111010010000100101110100011110111101111000101110000100001001011101000101101110011011001"
EXPECTED="2e5d44600b2fbec982e78ab8307a1fb5aa8cd44be574fa112c29f791ca23f7d7"


def check(words):
    need(len(UPPER)==195 and sum(near.direct(UPPER).values())==16, "upper example")
    values=Counter()
    for s in words:
        need(len(s)==195 and set(s)=={"0","1"} and s.startswith("0"), "format")
        h=near.direct(s)
        a=sum(h.values())
        t=sum(h[j] for j in range(1,46))
        need(t==15 and a==19 and h[44]>=9 and h[46]==h[47]==2 and h[27]==2, "steps",s,h)
        values[h[44]]+=1
    need(values=={9:16,10:64,11:128,12:160,13:88},"distribution",values)
    label=sha256("".join(sorted(words)).encode("ascii")).hexdigest()
    need(label==EXPECTED,"width 195 digest",label)
    print("Width 195",len(words),"words, full count 19 each.",label)
    print("Step 44", sorted(values.items()), "Upper example full count 16.")


def expanded(fn,folder):
    found=set()
    config=set()
    n=out=0
    start=time.perf_counter()
    for j in range(2*PARTS):
        doc,raw=fifteen.read(folder,j)
        config.add((tuple(doc["build"]),doc["joined"]["span"]))
        n+=len(raw)//40
        leaves=near.collect(fn,raw,195,15)
        out+=len(leaves)
        for word in leaves:
            for s in (word,word[::-1]):
                found.add(s if s[0]=="0" else s.translate(rb.FLIP))
    need(len(config)==1 and n==10_113_328,"source", n)
    print("Batches",2*PARTS,"roots",n,"raw leaves",out,"elapsed",round(time.perf_counter()-start,1))
    return found


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--library",type=Path)
    p.add_argument("--folder",type=Path)
    p.add_argument("--save",type=Path)
    opt=p.parse_args()
    base=Path(__file__).with_name("rows195.txt")
    if opt.library is None:
        need(opt.folder is None and opt.save is None,"both source arguments required")
        a=base.read_text(encoding="ascii").splitlines()
        need(a==sorted(set(a)), "order")
        check(a)
        print("List only. This check by itself does not establish completeness.")
    else:
        need(opt.folder is not None, "missing folder")
        fn=near.library(opt.library)
        near.controls(fn)
        words=expanded(fn,opt.folder)
        check(words)
        if opt.save:
            with opt.save.open("x", encoding="ascii",newline="\n") as f:
                for s in sorted(words):
                    print(s,file=f)
        else:
            need(base.read_text(encoding="ascii").splitlines()==sorted(words),"published list")
            print("The reconstructed list agrees word for word.")
