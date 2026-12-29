"""Literal and per-class controls for the additional search."""
from itertools import product
from pathlib import Path
import random
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"verify"))
import blocks
import check_cover as a
import check_merge as b
from check_cover import I,P,U,need
import readback


def methods(file):
    lib=b.library(file)
    lib.special.argtypes=[I]*4+[U,P,U,P]
    lib.special.restype=U
    lib.fifteen.argtypes=[P,U,P,U,P,I,I]
    lib.fifteen.restype=U
    return lib


def selected(s,cut,radius):
    q=special=bias=0
    n=len(s)
    for h in range(1,cut+1):
        for i in range(0,n-4*h):
            if len(set(s[i:i+4*h+1:h]))==1:
                q+=1
                if h==cut:
                    special+=1
                else:
                    centre=i+2*h
                    bias+=min(radius,max(-radius,n-1-2*centre))
    return q==7 and special>0 and (bias<0 or (bias==0 and s<=a.first(s[::-1])))


def fixed_controls(lib):
    seen=examined=0
    for n,h,r,k in [(9,2,5,2),(10,2,6,2),(13,3,7,3),(15,3,23,1),(17,4,11,4),
                    (19,4,6,4),(20,4,23,3),(23,5,5,5),(27,6,18,6)]:
        rng=random.Random(n)
        heads=list(range(1<<(k-1)))
        if n>17:
            heads=rng.sample(heads,2 if n<=20 else 1)
        for head in heads:
            got=set()
            t=(U*129)()
            limit=1<<18
            buf=(U*(2*limit))()
            size=lib.special(n,h,r,k,head,buf,limit,t)
            need(size<=limit and t[7]==size and sum(t[:32])==size,"output")
            for j in range(size):
                low,high=buf[2*j:2*j+2]
                need(high==n<<32|7<<40,"header")
                got.add(format(low,f"0{n}b"))
            need(size==len(got),"duplicate")
            prefix=format(head,f"0{k}b")
            want=set()
            for word in product("01",repeat=n-k):
                s=prefix+"".join(word)
                examined+=1
                if selected(s,h,r):
                    want.add(s)
            need(got==want,"wrong set",n,head,len(got),len(want))
            seen+=len(got)
            if got:
                t=(U*129)()
                need(lib.special(n,h,r,k,head,buf,size-1,t)==blocks.LIMIT,"overflow")
        print(n,"complete",len(heads),"prefixes,",examined,"literal words,",seen,"selected",
              flush=True)
    need(seen>0,"empty control")


def class_tests(lib,more=()):
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"long"))
    import witness
    rows=list(witness.FACE.values())+[witness.SHORT_STEPS[:192],witness.UPPER[:192]]
    rows.extend(more)
    fixed=set()
    for s in rows:
        for f in (0,1):
            t=a.first(s[f::2])
            q,h,_=a.direct(t,22,23)
            if q<=7:
                fixed.add((t,q,int(q==7 and h>0)))
    total=0
    for t,q,z in sorted(fixed):
        low,high=b.limbs(int(t,2))
        data=(U*2)(low,high+(96<<32)+(q<<40))
        capacity=1<<18
        out=(U*(5*capacity))()
        ref=(U*(5*capacity))()
        stats=(U*48)()
        size=lib.fifteen(data,1,out,capacity,stats,4,z)
        need(size<=capacity and sum(stats[::3])==2 and sum(stats[2::3])==size,
             "combined",t,size)
        got=set()
        for i in range(size):
            w,x,idx,n,f,c,m,cost=b.decode(out[5*i:5*i+5])
            s=b.join(n,f,w,x)
            need(idx==0 and w==int(t,2) and n==192 and q==c,"row")
            q0,r0,m0,b0=readback.recount(s)
            if f:
                q0,r0=r0,q0
            need(q0==q and m==m0 and cost==q+r0+m0 and cost<=15 and 2*q+m<=15,
                 "cost",s)
            got.add((x,f))
        want=set()
        for f in (0,1):
            sc=(U*3)()
            k=lib.one(192,f,15,0,1,low,high,ref,capacity,sc)
            need(k<=capacity and sc[1]==q,"single")
            for j in range(k):
                w,x,idx,n,flag,*costs=b.decode(ref[5*j:5*j+5])
                need(flag==f and w==int(t,2),"placement")
                want.add((x,f))
        need(got==want and len(got)==size,"mismatch")
        need(lib.fifteen(data,1,out,capacity,stats,4,1-z)==blocks.LIMIT-1,"wrong layer")
        if size:
            need(lib.fifteen(data,1,out,size-1,stats,4,z)==blocks.LIMIT,"short buffer")
        total+=size
    print(len(fixed),"individual inputs with",total,"outputs across both placements",
          "covered layers",sorted({z for s,q,z in fixed}))
    need(total>0 and {z for s,q,z in fixed}=={0,1},"incomplete control")


if __name__=="__main__":
    start=time.perf_counter()
    lib=methods(sys.argv[1])
    class_tests(lib)
    fixed_controls(lib)
    print("Elapsed seconds",round(time.perf_counter()-start,1))
