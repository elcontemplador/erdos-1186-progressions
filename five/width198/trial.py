from pathlib import Path
import ctypes as C, time, sys
from concurrent.futures import ThreadPoolExecutor
PULL=Path(__file__).resolve().parent
sys.path.insert(0,str(PULL.parent/"extra"))
import outer
from check_rim import U,I,P,need,LIMIT,b,blocks,rb
def library(path):
    lib=C.CDLL(str(Path(path).resolve()))
    lib.parity.argtypes=[I]*6+[U,P,U,P]
    lib.parity.restype=U
    lib.correct.argtypes=[P,U,P,U,P,I,I]
    lib.correct.restype=U
    lib.one.argtypes = [I]*5+[U,U,P,U,P]
    lib.one.restype = U
    lib.trace_line.argtypes = [I,I,I,U,U,U,U,P]
    lib.trace_line.restype = I
    return lib
def fixed(lib,h,params=(99,24,9,24,1,20)):
    cap=262144
    while True:
        hist=(U*110)()
        buf=(U*(cap*2))()
        k=lib.parity(*params,h,buf,cap,hist)
        need(k!=LIMIT and k<=(1<<24),"fixed size",h,k)
        if k<=cap: break
        cap=k
    need(sum(hist[:10])==k and hist[10+params[5]]<=1 and hist[10+params[0]]>=k,"count")
    return k,buf,hist[:]
def finish(lib,buf,k,span,goal=18):
    cap=128
    while True:
        out=(U*(5*cap))()
        stats=(U*60)()
        n=lib.correct(buf,k,out,cap,stats,span,goal)
        if n!=LIMIT: break
        cap*=2
        need(cap<=1<<22,"capacity")
    need(n<=cap and sum(stats[::3])==2*k and sum(stats[2::3])==n,"counts",k,n)
    return n,out,stats[:]
def pilot(lib,h,r,q=9,run=True):
    start=time.perf_counter()
    k,buf,hist=fixed(lib,h,(99,24,q,r,1,20))
    mid=time.perf_counter()
    n,out,st=finish(lib,buf,k,4) if (run and k) else (0,[],[])
    end=time.perf_counter()
    print(h,r,q,k,hist[:10],round(sum(hist[10:])/1e6,1),round(mid-start,4),n,round(sum(st[1::3])/1e6,2),round(end-mid,4),flush=True)
    return (h,k,sum(hist[10:]),mid-start,sum(st[1::3]),end-mid)
if __name__=="__main__":
    l=library(sys.argv[1])
    with ThreadPoolExecutor(int(sys.argv[2])) as pool:
        tests=[(h,int(r)) for r in sys.argv[3].split(',') for h in [int(a) for a in sys.argv[4:]]]
        x=list(pool.map(lambda p: pilot(l,*p),tests))
        print([sum(c) for c in zip(*x)])
