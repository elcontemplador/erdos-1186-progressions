"""Check whole words and continue both readings under the same cap."""
import argparse
from collections import Counter
import ctypes
from hashlib import sha256
from pathlib import Path
import re
import sys
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fifteen
from fifteen import blocks,need,U,PARTS
import readback as rb
from check_cover import P,I


def scanner(path):
    dll=ctypes.CDLL(str(path.resolve()))
    dll.plain.argtypes=[P,U,U,I,P,P,P]
    dll.plain.restype=U
    return dll.plain


def full_count(x,n):
    s=rb.digits(x,n)
    return rb.full(s)


def histogram(tab,n,verbose=False):
    by=Counter(tab.values())
    print(n,"distinct up to colour",sorted(by.items()),flush=True)
    if verbose:
        tally=Counter()
        for x,t in tab.items():
            s=rb.digits(x,n)
            q,r,m,b=rb.recount(s)
            need(q+r+m==t,"total",s)
            tally[t,b]+=1
        print(n,"by (T,B)",sorted(tally.items()),flush=True)
    return by


def digest(tab,n):
    h=sha256()
    for x in sorted(tab):
        h.update(rb.digits(x,n).encode())
    return h.hexdigest()


def batch(fn,doc,raw):
    fixed=doc["fixed"]
    b=doc["joined"]
    j=b["j"]
    n=len(raw)//40
    flags=bytearray(n)
    out=(ctypes.c_ubyte*n).from_buffer(flags)
    hist=(U*256)()
    counts=(U*16)()
    index=fn(raw,n,sum(fixed["sizes"]),int(j>=PARTS),out,hist,counts)
    need(index==0,"word check",j,index)
    need(counts[:]==b["stats"][2::3] and sum(hist)==n,"class counts",j)
    return flags,hist[:]


def insert(tab,x,t):
    need(tab.setdefault(x,t)==t,"inconsistent repeats")


def recover(raw,flags,cheap,children):
    # A nonzero byte means cost <=14 or at least one usable extension.
    for match in re.finditer(rb"[^\x00]",flags):
        i=match.start()
        bits=flags[i]
        w,x,idx,n,f,q,m,t=rb.decode(rb.RECORD.unpack_from(raw,40*i))
        word=rb.join(n,f,w,x)
        need((t<=14)==bool(bits&16),"flag")
        for rev,s in enumerate((word,word[::-1])):
            hand=(bits>>(2*rev))&3
            if (bits&16) or hand:
                y=rb.first(int(s,2),192)
                if bits&16:
                    insert(cheap,y,t)
                for v in range(2):
                    if (hand>>v)&1:
                        # Complementing the parent also complements the new bit.
                        val=2*y+(v^int(s[0]))
                        cost=t+sum(s[-d]==s[-2*d]==s[-3*d]==s[-4*d]==str(v)
                                   for d in range(1,46))
                        need(cost<=15,"extension")
                        insert(children,val,cost)


def read_all(fn,folder,parts):
    hist=[0]*256
    cheap={}
    children={}
    configs=set()
    total=[0]*48
    for i,j in enumerate(parts,1):
        doc,raw=fifteen.read(folder,j)
        a,b=doc["fixed"],doc["joined"]
        configs.add((tuple(doc["build"]),b["span"]))
        flags,h=batch(fn,doc,raw)
        total=[x+y for x,y in zip(total,b["stats"])]
        hist=[x+y for x,y in zip(hist,h)]
        recover(raw,flags,cheap,children)
        if i%256==0 or i==len(parts):
            print("recounted",i,"outputs",sum(hist),"cheap",len(cheap),"children",len(children),
                  "elapsed",round(perf_counter()-START,1),flush=True)
    need(len(configs)==1,"different library builds or span")
    print("placements",total[::3],"visits",total[1::3],"outputs",total[2::3],flush=True)
    print("raw (T,B)",[(divmod(i,16),k) for i,k in enumerate(hist) if k],flush=True)
    need(all(not k or 2*(i//16)+i%16>=30 for i,k in enumerate(hist)),"weighted 192")
    return cheap,children


def analyze(cheap,tab,sample):
    h=histogram(cheap,192)
    label=digest(cheap,192)
    print("192 through 14",label,flush=True)
    if not sample:
        need(h=={12:134,13:33484,14:2429492} and
             label=="90a82b69e2b6627ae3bca7e8b948987cade5f92462aab3b3144c79cebaf2e7ab",
             "earlier list at 192")
    cheap.clear()
    n=193
    while n<=205:
        h=histogram(tab,n,n>=194)
        if n>=195 and tab:
            print("Full totals",n,sorted(Counter(full_count(x,n) for x in tab).items()),
                  "list",digest(tab,n),flush=True)
            print("example",rb.digits(min(tab),n))
        if not tab:
            break
        tab=rb.extend(tab,n,15)
        n+=1
    print("Stopped at",n,"Sample only." if sample else "All batches.")


if __name__=="__main__":
    START=perf_counter()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plain",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--sample",action="store_true")
    args=p.parse_args()
    need(sys.byteorder=="little","target byte order")
    parts=list(range(2*PARTS))
    if args.sample:
        parts=[j for j in parts if (args.folder/f"{j:04}.json").exists()]
        need(parts,"empty sample")
    cheap,next_words=read_all(scanner(args.plain),args.folder,parts)
    analyze(cheap,next_words,args.sample)
    print("Elapsed seconds",round(perf_counter()-START,1))
