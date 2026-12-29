"""Recheck the prefix partition, counts and integer safety of the rim search.

Each input manifest is the final successful attempt at each head. Previous
short buffers are discarded. See SIXTEEN.md for the level-76 bound.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import width196 as wider
from width196 import outer as o, need, blocks


def level(hist):
    need(len(hist)==108, "histogram length")
    need(all(type(v) is int and v>=0 for v in hist), "bad count")
    visits = hist[9:]
    need(not any(visits[:20]) and visits[20]<=64, "initial level")
    need(visits[76] < 1<<42, "unsafe level 76",visits[76])
    need(all(b<=2*a for a,b in zip(visits[20:],visits[21:])), "growth")
    need(sum(hist[:9])<=visits[98], "final level")
    return visits[76]


def admissible(n,x):
    # At lengths 20 to 22 all hits cost 48, and only the left edge matters.
    count = 0
    for d in range(1,(n-1)//4+1):
        m = n-4*d
        mask = (1<<m)-1
        for k in (1,2,3,4):
            mask &= ~(x ^ (x >> (k*d)))
        if mask >> max(0,m-2):
            return False
        count += mask.bit_count()
    return count <= 4


def prefixes(d):
    # Test all possible extensions of the head, independently of the tree.
    totals = [0,0,0]
    for h,size in zip(d["heads"],d["sizes"],strict=True):
        if not admissible(20,h):
            need(size==0,"outputs from a forbidden prefix",h)
            continue
        totals[0] += 1
        for i in (0,1):
            t = h*2+i
            if admissible(21,t):
                totals[1] += 1
                totals[2] += admissible(22,t*2)+admissible(22,t*2+1)
    need(totals==d["hist"][29:32],"head counts",d["j"],totals,d["hist"][29:32])
    return totals


def controls():
    demo = [0]*108
    for i in range(20,99):
        demo[9+i] = 1 << min(41,i-20)
    need(level(demo)==1<<41, "level control")
    for pos,value in ((9+76,1<<42),(9+47,1<<28),(9+19,1),(3,1<<43)):
        bad = demo.copy()
        bad[pos] = value
        try:
            level(bad)
        except ArithmeticError:
            continue
        raise ArithmeticError(("accepted changed input",pos))


def run(opt):
    controls()
    hashes = sha256()
    versions=set()
    files=set()
    sources=set()
    count=n=largest=0
    kept=[0]*9
    early=[0]*3
    for j in range(o.PARTS):
        path = opt.folder/f"{j:04}.json"
        if opt.sample and (not path.exists() or
                           (opt.rim and not (opt.rim/path.name).exists())):
            continue
        d = blocks.get_json(path)
        versions.add((tuple(d["build"]),d["span"]))
        o.validate(d,j,d["span"],d["build"])
        need(len(d["heads"])==64 and d["base"]==[98,22,8,24,2], "parameters")
        largest=max(largest,level(d["hist"]))
        early = [a+b for a,b in zip(early,prefixes(d))]
        for h in d["heads"]:
            need(h not in sources and 0<=h<1<<19,"prefix",h)
            sources.add(h)
        fixed=d["digests"][0]
        if opt.rim:
            e=blocks.get_json(opt.rim/path.name)
            e,_=wider.read(opt.rim,j,"rim",e["span"],e["build"])
            files.add((tuple(e["build"]),e["span"]))
            need(d["sizes"]==e["sizes"] and fixed==e["fixed"],"different inputs",j)
        if opt.seeds:
            p=opt.seeds/f"{j:04}.bin"
            need(p.stat().st_size==16*sum(d["sizes"]) and
                 blocks.binary_digest(p)==fixed, "fixed cache",j)
        hashes.update(bytes.fromhex(fixed))
        kept=[a+b for a,b in zip(kept,d["hist"])]
        count+=1
        n+=sum(d["sizes"])
    need(count and len(versions)==1 and len(files)<=1, "build or inputs")
    print("Batches",count,"heads",len(sources),"largest level 76 per batch",largest)
    print("Recomputed visits at depths 20 to 22",early)
    print("Fixed records",n,kept,"label",hashes.hexdigest())
    if opt.sample:
        print("Sample only.")
    else:
        need(count==8192 and len(sources)==1<<19,"partition")
        print("All batches checked.", "Both budgets." if opt.rim else "Budget 16.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--rim",type=Path,help="optionally compare the cost-17 search")
    p.add_argument("--seeds",type=Path,help="optionally check a local cache too")
    p.add_argument("--sample",action="store_true")
    run(p.parse_args())
