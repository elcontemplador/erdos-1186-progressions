"""Check both sides of cheap windows in wider words. Combine with outer.py for 196."""
import argparse
from collections import Counter
import ctypes as C
from itertools import product
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import descend as dc
from descend import fifteen,need,rb,PARTS

EXAMPLE="00110011100101110100011110111101101000101110000100001001011101000111101111011010001011100001000010000111010001011011110111100010111000010000100001110100010110111101111000101110100001001101110011100"
SAMPLE="00100100011101101000101110100100001001011101000111101111011110001011100001000010010111010001011011110110100010111010010000100001110100011110111101111000101110100100001001011101000101101110001001"

def library(path):
    fn=C.CDLL(str(path.resolve())).extend192
    fn.argtypes=[C.c_void_p,C.c_uint64,C.c_int,C.c_int,C.c_void_p,C.c_uint64]
    fn.restype=C.c_uint64
    return fn


def collect(fn,raw,n,cap,budget=128):
    need(len(raw)%40==0,"odd records")
    while True:
        buf=C.create_string_buffer(n*budget)
        k=fn(raw,len(raw)//40,n,cap,buf,budget)
        need(k<=2**22,"bad size",k)
        if k<=budget:
            break
        budget=k
    return [buf[i*n:(i+1)*n].decode()for i in range(k)]


def join(s,f,index):
    w=int(s[f::2][::-1],2)
    x=int(s[1-f::2][::-1],2)
    q,r,m,b=rb.recount(s)
    tag=(index<<32)+(192+(f<<8)+((q if not f else r)<<9)+(m<<16)+((q+r+m)<<24))
    pair=lambda y:(y%(1<<64),y>>64)
    return rb.RECORD.pack(*pair(w),*pair(x),tag)


def direct(s,full=True):
    return Counter(d for d in range(1,(len(s)-1)//4+1 if full else 46)
                   for i in range(len(s)-4*d)
                   if len(set(s[i:i+4*d+1:d]))==1)


def controls(fn):
    roots=[]
    for src in (EXAMPLE,SAMPLE):
        for i in range(len(src)-191):
            s=src[i:i+192]
            roots.extend((s,s.translate(rb.FLIP)[::-1]))
    for f in (0,1):
        raw=b"".join(join(s,f,i)for i,s in enumerate(roots))
        need(collect(fn,raw,192,63)==roots,"parity",f)
        for n in (193,196):
            want=Counter()
            for s in roots:
                for left in range(n-191):
                    for z in product("01",repeat=n-192):
                        w="".join(z[:left])+s+"".join(z[left:])
                        if sum(rb.recount(w)[:3])<=20:
                            want[w]+=1
            got=Counter(collect(fn,raw,n,20,1))
            need(want==got and sum(want.values())>1,"extension",f,n)
            print("extension check",f,n,len(want),sum(want.values()))
        buf=C.create_string_buffer(256)
        need(fn(raw,1,199,16,buf,1)==2**64-1,"reject invalid dimension")
    for n,t in ((196,17),(197,18)):
        h=direct(EXAMPLE[:n])
        need(sum(h.values())==t,"upper bound",n)
        print("upper example",n,sorted(h.items()))
    need(len(SAMPLE)==194 and sum(direct(SAMPLE,False).values())==14,"194 input")


def examine(tab,n):
    hist=Counter()
    for x,t in tab.items():
        s=rb.digits(x,n)
        h=direct(s)
        a=sum(h.values())
        need(t==sum(h[j] for j in range(1,46)),"hit total",n)
        hist[t,a,h[44],h[46],h[47],h[48]]+=1
    print("counts",n,"(T,A,B,d46,d47,d48)",sorted(hist.items()))
    print("total",len(tab),dc.digest(tab,n))
    if tab:
        print("example",rb.digits(min(tab),n))
    return hist


def run(fn,reader,folder,sample):
    parts=range(2*PARTS)
    if sample:
        parts=[i for i in parts if (folder/f"{i:04}.json").exists()]
        need(parts,"empty sample")
    t0=time.perf_counter()
    found={}
    seen=count=0
    versions=set()
    for ix,j in enumerate(parts):
        doc,raw=fifteen.read(folder,j)
        if reader is not None:
            dc.batch(reader,doc,raw)
        versions.add((tuple(doc["build"]),doc["joined"]["span"]))
        seen+=len(raw)//40
        result=collect(fn,raw,196,16)
        count+=len(result)
        for s in result:
            for w in (s,s[::-1]):
                t=sum(rb.recount(w)[:3])
                need(t<=16,"output")
                dc.insert(found,rb.first(int(w,2),196),t)
        if (ix+1)%256==0 or ix+1==len(parts):
            print("batches",ix+1,"inputs",seen,"raw leaves",count,"unique",len(found),
                  "elapsed",round(time.perf_counter()-t0,1),flush=True)
    need(len(versions)==1,"changing build")
    hist=examine(found,196)
    children=rb.extend(found,196,16)
    examine(children,197)
    print("Sample only." if sample else "Cheap-window case only. Check outer.py separately.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("library",type=Path)
    p.add_argument("folder",nargs="?",type=Path)
    p.add_argument("--plain",type=Path,help="also repeat the full scalar readback")
    p.add_argument("--sample",action="store_true")
    args=p.parse_args()
    need(sys.byteorder=="little","target byte order")
    fn=library(args.library)
    controls(fn)
    if args.folder:
        run(fn,dc.scanner(args.plain) if args.plain else None,args.folder,args.sample)
