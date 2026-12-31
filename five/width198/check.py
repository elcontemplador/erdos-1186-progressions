from pathlib import Path
import ctypes as C
import sys, random
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial as a
from trial import b, U, P, I, need, LIMIT
import check_rim as c
import examples as ex
from itertools import product

@lru_cache(maxsize=32)
def lines(n):
    return [tuple(range(i,i+5*d,d)) for d in range(1,(n+3)//4) for i in range(n-4*d)]

def main():
    lib=a.library(sys.argv[1])
    ref=C.CDLL(str(Path(sys.argv[2]).resolve()))
    ref.slow_rim.argtypes=[I]*6+[C.c_char_p,C.c_void_p,U,P]
    ref.slow_rim.restype=U
    rng=random.Random(30131186)
    tasks=[]
    for args in [(10,2,8,10,0),(13,3,4,2,1),(15,3,0,9,2),(16,4,5,21,0),
                 (17,4,8,24,2),(18,3,6,6,2),(19,4,9,24,1)]:
        for i in range(16):
            tasks.append((args,format(i,"05b")))
    for q,r in [(8,24),(9,24),(9,28),(9,18)]:
        for h in rng.sample(range(1<<32),48):
            tasks.append(((99,24,q,r,1),format(h,"033b")))
    rows=ex.ROWS[-1]
    for f in [0,1]:
        v=rows[f::2]
        for s in [v,v[::-1]]:
            if s[0]=="1":s=''.join('1' if x=='0' else '0' for x in s)
            for margin in range(55,61,2):
                tasks.append(((99,24,9,24,1),s[:margin]))
    # Include known surviving prefixes. Each comparison tests the *set*
    # of leaves. The scalar and vector orders can differ.
    for h in [44593,148706,452934,80760,404933,500935,461045]:
        for m in range(10):
            tasks.append(((99,24,9,24,1),format(h,"020b")+format(rng.randrange(1<<16),'016b')))
    small=total=large=steps=tested=0
    nmax=1<<17
    raw=C.create_string_buffer(99*nmax)
    for args,h in tasks:
        n,cut,cap,r,e=args
        k,buf,hist=a.fixed(lib,int(h,2),args+(len(h),))
        right=(U*110)()
        y=ref.slow_rim(*args,len(h),h.encode(),raw,nmax,right)
        need(k==y<=nmax and hist==right[:],"reference",args,h,k,y)
        got=set()
        for i in range(k):
            w,q=c.unpack(buf[2*i],buf[2*i+1])
            s=format(w,f"0{n}b")
            if n<20 or i<4:
                need(s.startswith(h) and q==c.selected(s,cut,cap,r,e),"charge",s,q)
            got.add(s)
        want={raw[j*n:(j+1)*n].decode('ascii') for j in range(k)}
        need(got==want and len(got)==k,"leaves",args,h)
        if n<20:
            direct=set()
            for suffix in product("01",repeat=n-len(h)):
                s=h+"".join(suffix)
                q=c.selected(s,cut,cap,r,e)
                if q>=0:direct.add(s)
                small+=1
            need(got==direct,"short fixed",args,h)
        else:
            large+=k
        total+=k
        steps+=sum(hist[10:])
        tested+=1
    print("Fixed:",tested,steps,total,large,small)
    need(large>0,"empty long cases")
    b.lines=lines
    traces=stages=0
    for n in [19,28,47,63,94,153,181,185,188,192,193,194,195,196,197,198]:
        for f in (0,1):
            for s in ("0"*n,"1"*n,b.string(rng.getrandbits(n),n),("001"*((n+2)//3))[:n],rows[:n]):
                for span in (1,4,19,99):
                    stages+=b.direct_trace(lib,s,f,span)
                    traces+=1
    print("Trace:",traces,stages)
    for n in range(191,199):
        s=ex.example(n)
        f=min([0,1],key=lambda j:b.count(s,j)[0])
        x=b.integer(s[f::2])
        y=b.integer(s[1-f::2])
        v=sum(b.count(s,f)[:3])
        prev=None
        for span in (1,4,19):
            a0,z=b.solve(lib,n,f,v,0,span,x)
            need(y in a0 and (prev is None or prev==a0),"completion",n,f,v)
            for w,meta in a0.items():
                q,r,m,h=b.count(b.join(n,f,x,w),f)
                need(meta==(q,m,q+r+m) and q+r+m<=v and 2*q+m<=v,"output",n,w)
            prev=a0
    print("Full-step completion examples passed")
    if '--full' in sys.argv:b.short(lib,rng)

if __name__=="__main__":main()
