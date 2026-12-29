"""Reproduce arbitrarily chosen 20-bit roots and compare the actual words.

The default root was chosen because it gives nonempty output at *both* widths.
A sample never certifies global coverage.
"""
import argparse
from collections import Counter
import lzma
from pathlib import Path
import sys
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blocks
import check_cover
import check_merge
from check_cover import U, need
from readback import normalized, recount
from pair import placements
import quick

FLIP=bytes.maketrans(b"01",b"10")


def expected(heads,folder):
    """Recover the owner directly from each old word. No manifest lookup."""
    targets={format(h,"020b").encode("ascii") for h in heads}
    keep=set()
    for n in (188,192):
        with lzma.open(folder/f"{n}.txt.xz","rb") as f:
            count=0
            for line in f:
                count+=1
                s=line[:-1]
                need(len(s)==n and line[-1]==10 and s[-2]==48,"reference format")
                # Odd placement followed by reversal gives a fixed word
                # in the generated order. Even placement reverses that order.
                for flag,prefix in ((0,s[-2:-42:-2]),(1,s[:40:2])):
                    if prefix[0]==49:
                        prefix=prefix.translate(FLIP)
                    if prefix not in targets:
                        continue
                    w=(s[::2] if flag else s[-2::-2]).decode("ascii")
                    code=check_cover.first(w)
                    need(code.startswith(prefix.decode("ascii")),"prefix")
                    if check_cover.selected(code,*blocks.PARAMS[:3]) is not None:
                        keep.add((flag,s.decode("ascii")))
            need(count==quick.SIZES[n],"reference count")
    return keep


def fresh(lib,fn,head,span):
    cap=65536
    while True:
        stats=(U*129)()
        data=(U*(2*cap))()
        count=fn(*blocks.PARAMS,head,data,cap,stats)
        if count!=blocks.LIMIT:
            break
        cap*=2
        need(cap<=1<<25,"fixed capacity")
    need(count<=cap and count==sum(stats[:32]) and stats[108]<1<<43,"fixed")
    cap=65536
    while True:
        totals=(U*24)()
        output=(U*(5*cap))()
        found=lib.complete(data,count,output,cap,totals,span)
        if found!=blocks.LIMIT:
            break
        cap*=2
        need(cap<=1<<25,"join capacity")
    need(found<=cap and found==sum(totals[2::3]),"join")
    need(totals[::3]==placements(stats[:32]),"placements")
    result=set()
    for j in range(found):
        w,x,idx,n,f,q,m,t=check_merge.decode(output[5*j:5*j+5])
        need(n in (188,192) and idx<count,"unexpected leaf",j,n,f)
        s=normalized(check_merge.join(n,f,w,x),f)
        a,b,c,d=recount(s)
        need((a,c,a+b+c)==(q,m,t),"cost",s)
        result.add((f,s))
    need(len(result)==found,"duplicate")
    print("root",head,"fixed",count,"nodes",sum(stats[32:]),sum(totals[1::3]),
          "words",dict(Counter(len(s) for _,s in result)),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library",type=Path)
    parser.add_argument("heads",type=int,nargs="*",default=[85778])
    parser.add_argument("--span",type=int,default=3)
    args=parser.parse_args()
    need(1<=args.span<=96 and all(0<=h<1<<19 for h in args.heads),"arguments")
    lib=check_merge.library(args.library)
    fn=check_cover.cover_fn(args.library)
    heads=sorted(set(args.heads))
    start=perf_counter()
    got=set()
    for head in heads:
        rows=fresh(lib,fn,head,args.span)
        need(got.isdisjoint(rows),"multiple roots")
        got.update(rows)
    print("search seconds",round(perf_counter()-start,2),flush=True)
    want=expected(heads,quick.HERE)
    need(got==want,"comparison",len(got-want),len(want-got))
    print("Exact match on these roots only.",len(got),"rows including placement.",
          "Seconds",round(perf_counter()-start,2))


if __name__=="__main__":
    main()
