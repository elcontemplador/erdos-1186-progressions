"""Small and production-width checks on the second case at width 196."""
import ctypes as C
from itertools import product
from pathlib import Path
import random
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_plus
from check_plus import I,P,U,need,blocks
import check_merge as b
import readback as rb

BASE=(98,22,8,24,2)
LIMIT=(1<<64)-1


def library(path):
    lib=b.library(path)
    lib.rim.argtypes=[I]*6+[U,P,U,P]
    lib.rim.restype=U
    lib.inward.argtypes=[P,U,P,U,P,I,I]
    lib.inward.restype=U
    return lib


def selected(s,cut,budget,radius,border):
    hits=bias=0
    n=len(s)
    for h in range(1,cut+1):
        for i in range(n-4*h):
            if len(set(s[i:i+4*h+1:h]))==1:
                if i<border or i+4*h>=n-border:
                    return -1
                hits+=1
                bias+=min(radius,max(-radius,n-1-2*(i+2*h)))
    return hits if bias<=0 and hits<=budget else -1


def unpack(low,hi):
    return low+((hi&((1<<56)-1))<<64),hi>>56


def compare(lib,ref):
    cases=visits=found=small=0
    tasks=[]
    for args in [(10,2,8,10,0),(13,3,4,2,1),(15,3,0,9,2),
                 (16,4,5,21,0),(17,4,8,24,2),(18,3,6,6,2)]:
        for i in range(32):
            tasks.append((args,format(i,"06b")))
    for head in [130318,55436,248533,394562,234490,282117]:
        tasks.append((BASE,format(head,"020b")))
    rng=random.Random(243)
    for h in rng.sample(range(1<<29),25):
        tasks.append((BASE,format(h,"030b")))
    nmax=1<<18
    buf=(U*(2*nmax))()
    raw=C.create_string_buffer(98*nmax)
    long_set=0
    for args,h in tasks:
        n,cut,cap,r,e=args
        left=(U*108)()
        right=(U*108)()
        x=lib.rim(*args,len(h),int(h,2),buf,nmax,left)
        y=ref.slow_rim(*args,len(h),h.encode(),raw,nmax,right)
        need(x==y<=nmax and left[:]==right[:],"reference",args,h,x,y)
        got={}
        for i in range(x):
            k,q=unpack(buf[2*i],buf[2*i+1])
            s=format(k,f"0{n}b")
            need(s.encode()==raw[n*i:n*(i+1)] and s.startswith(h),"sequence",h,i)
            need(q==selected(s,cut,cap,r,e),"charge",s,q)
            got[s]=q
        need(len(got)==x,"duplicate")
        if n<20:
            want={}
            for suffix in product("01",repeat=n-len(h)):
                s=h+"".join(suffix)
                q=selected(s,cut,cap,r,e)
                if q>=0:
                    want[s]=q
                small+=1
            need(got==want,"literal",h)
        else:
            long_set+=x
        if x and n<20:
            v=(U*108)()
            need(lib.rim(*args,len(h),int(h,2),buf,x-1,v)==x,"overflow")
        cases+=1
        found+=x
        visits+=sum(left[9:])
        if n==98 and len(h)==20:
            print("head",h,"visits",sum(left[9:]),"outputs",x,flush=True)
    need(long_set>0,"production width")
    print("Fixed checks",cases,visits,"visits",found,"outputs including",long_set,
          "at width 98, plus",small,"literal words.",flush=True)


def lift(s,f,x):
    """Fixed bit j of x has site 2*j+f. Restore one pair at each end."""
    a=str(x&1)
    z=str(x>>97)
    for u,v in product("01",repeat=2):
        yield (u+a if f else a+u)+s+(v+z if f else z+v)


def inward(lib):
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"long"))
    import witness
    samples=[witness.UPPER[:192],witness.SHORT_STEPS[:192],*witness.FACE.values()]
    rows=set()
    for s in samples:
        for f in (0,1):
            q=b.count(s,f)[0]
            if q<=8:
                x=b.integer(s[f::2])
                rows.add((2*x+1,q))
                rows.add((2*x,q))
    cap=1<<19
    raw=(U*(cap*5))()
    total=0
    for x,q in sorted(rows):
        fixed=x>>1
        data=(U*2)(int(x)&LIMIT,(x>>64)+(q<<56))
        stats=(U*54)()
        k=lib.inward(data,1,raw,cap,stats,4,16)
        need(k<=cap and sum(stats[::3])==2 and k==sum(stats[2::3]),"entry",x,k)
        got=set()
        for i in range(k):
            w,y,idx,n,f,a,m,t=b.decode(raw[5*i:5*i+5])
            need((w,idx,n,a)==(fixed,0,192,q),"inner record")
            s=b.join(192,f,w,y)
            q0,r0,m0,b0=rb.recount(s)
            if f:
                q0,r0=r0,q0
            need((a,m,t)==(q0,m0,q0+r0+m0) and t<=16 and 2*q+m<=16,"inner cost")
            got.add((f,y))
            if i<4:
                for s2 in lift(s,f,x):
                    need(len(s2)==196 and s2[2:-2]==s and b.integer(s2[f::2])==x,"ends")
        want=set()
        for f in (0,1):
            ref,sc=b.solve(lib,192,f,16,0,1,fixed)
            want.update((f,y)for y in ref)
        need(len(got)==k and got==want,"inner order")
        if k:
            need(lib.inward(data,1,raw,k-1,stats,4,16)==LIMIT,"buffer")
        data[1]^=1<<56
        need(lib.inward(data,1,raw,cap,stats,4,16)==LIMIT-1,"changed q")
        total+=k
    print(len(rows),"fixed samples, inner outputs",total,flush=True)
    need(total>0,"positive controls")


if __name__=="__main__":
    start=time.perf_counter()
    lib=library(sys.argv[1])
    ref=C.CDLL(str(Path(sys.argv[2]).resolve()))
    ref.slow_rim.argtypes=[I]*6+[P,P,U,P]
    ref.slow_rim.restype=U
    compare(lib,ref)
    inward(lib)
    print("Elapsed seconds",round(time.perf_counter()-start,1))
