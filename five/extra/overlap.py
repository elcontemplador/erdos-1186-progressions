"""Literal comparison against the main 192-site completions before deduplication.

The two settings can use different placement orders for the free bits.
Record tags including the fixed-list index and placement must agree.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fifteen
from fifteen import need,pair,PARTS


def rows(raw,low):
    need(len(raw)%40==0,"record width")
    for a in range(0,len(raw),40):
        if raw[a+32]!=192:
            need(not low and raw[a+32]==188,"unexpected width")
            continue
        if low:
            twice = raw[a+33] & 254
            if raw[a+35]>14 or twice + raw[a+34]>14:
                continue
        yield raw[a:a+40]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path,help="results of fifteen.py")
    p.add_argument("joined",type=Path,help="results of pair.py")
    p.add_argument("--sample",action="store_true")
    opt=p.parse_args()
    count=n=0
    digest=sha256()
    for j in range(PARTS):
        path=opt.joined/f"{j:04}.bin"
        if opt.sample and not all((d/f"{j:04}.json").exists() for d in (opt.folder,opt.joined)):
            continue
        doc,big=fifteen.read(opt.folder,j)
        a=doc["fixed"]
        desc=pair.load(opt.joined,j,a)
        actual=sorted(rows(big,True))
        want=sorted(rows(path.read_bytes(),False))
        need(actual==want and len(actual)==sum(desc["stats"][20::3]),"difference",j)
        for word in actual:
            digest.update(word)
        n+=len(actual)
        count+=1
    need(count,"empty comparison")
    print("Batches",count,"matching 192-site outputs",n,"label",digest.hexdigest())
    print("Sample only." if opt.sample else "All main batches.")


if __name__=="__main__":
    main()
