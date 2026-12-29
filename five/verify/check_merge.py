"""Independent literal checks of mixed hits, pending constraints and final leaves."""
import ctypes
from functools import lru_cache
from pathlib import Path
import random
import sys

from check_cover import U, I, P, need

LIMIT = (1<<64)-1


def library(path):
    lib = ctypes.CDLL(str(Path(path).resolve()))
    lib.one.argtypes = [I]*5+[U,U,P,U,P]
    lib.one.restype = U
    lib.complete.argtypes = [P,U,P,U,P,I]
    lib.complete.restype = U
    lib.trace_line.argtypes = [I,I,I,U,U,U,U,P]
    lib.trace_line.restype = I
    return lib


def limbs(word):
    return word & LIMIT, word >> 64


def integer(s):
    return int(s[::-1],2)


def string(x,n):
    need(0 <= x < (1<<n), "width",x,n)
    return format(x,f"0{n}b")[::-1]


def join(n,f,w,x):
    seq = ["?"]*n
    seq[f::2] = string(w,(n+1-f)//2)
    seq[1-f::2] = string(x,(n+f)//2)
    return "".join(seq)


def decode(row):
    a,b,c,d,meta = row
    return (a+(b<<64),c+(d<<64),meta>>32,meta&255,(meta>>8)&1,(meta>>9)&127,
            (meta>>16)&255,(meta>>24)&255)


@lru_cache(maxsize=8)
def lines(n):
    return [(i,i+d,i+2*d,i+3*d,i+4*d)
            for d in range(1,46) for i in range(n-4*d)]


def count(s,f):
    q=r=m=b=0
    for i,j,k,l,t in lines(len(s)):
        if s[i]==s[j]==s[k]==s[l]==s[t]:
            if (j-i)%2:
                m+=1
            elif i%2==f:
                q+=1
            else:
                r+=1
            b+=int(j-i==44)
    return q,r,m,b


def direct_trace(lib,s,f,span):
    n=len(s)
    r=len(s[1-f::2])
    word=integer(s[f::2])
    other=integer(s[1-f::2])
    raw=(U*(r*7))()
    ok=lib.trace_line(n,f,span,*limbs(word),*limbs(other),raw)
    need(ok==r,"trace size",n,f,span)
    order=raw[::7]
    need(sorted(order)==list(range(r)), "order",order)
    rank={2*j+1-f:k for k,j in enumerate(order)}
    left,right=order[0],order[0]
    for k,j in enumerate(order):
        left,right=min(j,left),max(j,right)
        need(right-left==k,"not an interval",n,f,k,j)
    mix=[0]*r
    own=[0]*r
    pending=[[0,0] for _ in range(r)]
    for row in lines(n):
        sites=[i for i in row if i in rank]
        if not sites:
            continue
        last=max(sites,key=rank.get)
        step=rank[last]
        if len(set(s[i] for i in row))==1:
            if len(sites)==5:
                own[step]+=1
            else:
                mix[step]+=1
        if len(sites)==5:
            continue
        colours={s[i] for i in row if i!=last}
        if len(colours)==1:
            start=max(rank[i] for i in sites if i!=last)
            v=int(colours.pop())
            for k in range(start,step):
                pending[k][v] |= 1 << (last//2)
    for k in range(r):
        got=tuple(raw[7*k+1:7*k+7])
        want=(mix[k],own[k],*limbs(pending[k][0]),*limbs(pending[k][1]))
        need(got==want, "trace",n,f,span,k,got,want,s)
    return r


def solve(lib,n,f,goal,strict,span,word):
    cap=1024
    while True:
        stats=(U*3)()
        buf=(U*(cap*5))()
        size=lib.one(n,f,goal,strict,span,*limbs(word),buf,cap,stats)
        if size!=LIMIT:
            break
        cap*=2
        need(cap<=1<<21,"test output capacity",n,goal,span)
    out={}
    for i in range(size):
        w,x,idx,width,par,q,m,t=decode(buf[i*5:i*5+5])
        need((w,idx,width,par,q)==(word,0,n,f,stats[1]),"metadata",i)
        need(x not in out,"duplicate",n,x)
        out[x]=(q,m,t)
    return out,stats[:]


def short(lib,rng):
    trials=scanned=kept=0
    for n in range(2,34):
        for f in (0,1):
            nr=(n+f)//2
            nf=n-nr
            for strict in (0,1):
                word=rng.getrandbits(nf)
                goal=rng.randrange(2,10)
                span=rng.choice([1,2,3,7,9,16,24,96])
                got,stats=solve(lib,n,f,goal,strict,span,word)
                want={}
                for x in range(1<<nr):
                    q,r,m,b=count(join(n,f,word,x),f)
                    if q+r+m<=goal and 2*q+strict+m<=goal:
                        want[x]=(q,m,q+r+m)
                need(got==want and stats[1]==q,"small",n,f,span,goal,strict,
                     len(got),len(want))
                trials+=1
                scanned+=1<<nr
                kept+=len(want)
    print("literal free-class comparisons",trials,"scanned",scanned,"kept",kept)


def examples(lib):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"long"))
    from witness import BASE, FACE, SHORT_STEPS
    examples=[BASE[:n] for n in range(186,192)]+list(FACE.values())+[SHORT_STEPS[:192]]
    checked=0
    for s in examples:
        n=len(s)
        f=min((0,1),key=lambda j:count(s,j)[0])
        goal=sum(count(s,f)[:3])
        word=integer(s[f::2])
        x=integer(s[1-f::2])
        other=None
        for span in (2,11,24):
            got,stats=solve(lib,n,f,goal,0,span,word)
            need(x in got,"lost example",n,span,s)
            if other is not None:
                need(other==got,"two orders",n,span)
            other=got
            checked+=len(got)
        for y,meta in other.items():
            q,r,m,b=count(join(n,f,word,y),f)
            need(meta==(q,m,q+r+m) and q+r+m<=goal and 2*q+m<=goal,"bad output",n,y)
    print("known targets",len(examples),"records over three orders",checked)


def controls(lib):
    stats=(U*24)()
    buf=(U*10)()
    bad=(U*2)(0,96<<32)
    need(lib.complete(bad,1,buf,2,stats,7)==LIMIT-1,"reject count")
    bad[1]=95<<32
    need(lib.complete(bad,1,buf,2,stats,7)==LIMIT-1,"reject width")
    need(lib.one(6,0,1,0,3,0,0,buf,1,stats)==LIMIT,"reject overflow")
    need(lib.one(6,0,1,0,3,8,0,buf,1,stats)==LIMIT,"reject high bit")
    need(lib.one(6,0,1,0,0,0,0,buf,1,stats)==LIMIT,"reject order")
    print("negative controls passed")


def main():
    lib=library(sys.argv[1])
    rng=random.Random(118629)
    controls(lib)
    stages=trials=0
    for n in [*range(2,193),186,187,188,192]:
        for f in (0,1):
            for s in ("0"*n,"1"*n,string(rng.getrandbits(n),n),("001"*((n+2)//3))[:n]):
                span=rng.choice([1,2,3,6,9,11,12,16,20,24,35,48,96])
                stages+=direct_trace(lib,s,f,span)
                trials+=1
    print("direct traces",trials,"stages",stages)
    short(lib,rng)
    examples(lib)


if __name__=="__main__":
    main()
