"""Recount leaves directly in the *whole* word and check the local inputs.

The completed search is compared word by word with the supplied lists.
Use --sample only for diagnostics, never for a bound.
"""
import argparse
from collections import Counter
from hashlib import sha256
import lzma
from pathlib import Path
import struct
from time import perf_counter
import blocks
import pair
from check_merge import decode, join, need

G={186:7,187:8,188:11,192:14}
RECORD=struct.Struct("<5Q")
FIXED=struct.Struct("<2Q")
FLIP=str.maketrans("01","10")
EXPECTED={188:{10:354237,11:3694664},189:{10:128,11:771676},190:{11:9106},
          191:{11:20},192:{12:134,13:33484},193:{13:228},194:{}}
EXPECTED_LISTS={188:(2624604,"9b2b00303969e19806b2e7be19265f3ef917eb0fdcad840e27a03660a8773d37"),
                192:(946755,"e6e83fb32033135df1768cd5b7b2a4e980a712d95e662a50e7e6031803f31882")}


def recount(s):
    """High bit is the left end. Each mask marks the right ends of hits."""
    n=len(s)
    word=int(s,2)
    other=word^((1<<n)-1)
    q=r=m=b=0
    even=int(("10"*((n+1)//2))[:n],2)
    for d in range(1,46):
        same=0
        for colour in (word,other):
            twice=colour & (colour>>d)
            same |= twice & (twice>>(2*d)) & (colour>>(4*d))
        if not same:
            continue
        hits=same.bit_count()
        if d&1:
            m+=hits
        else:
            a=(same & even).bit_count()
            q+=a
            r+=hits-a
            if d==44:
                b=hits
    return q,r,m,b


def first(x,n):
    return x^((1<<n)-1) if x>>(n-1) else x


def digits(x,n):
    return format(x,f"0{n}b")


def normalized(s,f):
    # Reflect an odd fixed class to even sites at even length.
    if f:
        s=s[::-1]
    if s[-2]=="1":
        s=s.translate(FLIP)
    return s


def candidates(folder,results,part):
    base=blocks.load(folder,part,verify=False)
    batch=pair.load(results,part,base,verify=False)
    name=f"{part:04}.bin"
    fixed=(folder/name).read_bytes()
    answers=(results/name).read_bytes()
    yield from inspect(part,base,batch,answers,fixed)


def inspect(part,base,batch,answers,fixed=None):
    if fixed is not None:
        need(len(fixed)==FIXED.size*sum(base["sizes"]) and
             sha256(fixed).hexdigest()==base["digest"],"input data",part)
    need(len(answers)==RECORD.size*sum(batch["stats"][2::3]) and
         sha256(answers).hexdigest()==batch["digest"],"leaf data",part)
    cases=[0]*8
    nfixed=sum(base["sizes"])
    for raw in RECORD.iter_unpack(answers):
        w,x,idx,n,f,q,m,t=decode(raw)
        need(n in G and idx<nfixed,"index",part,idx,n)
        length=(n+1-f)//2
        if fixed is not None:
            a,b=FIXED.unpack_from(fixed,idx*FIXED.size)
            need(a+(b%(1<<32)<<64)==w and b>>32==length+(q<<8),"association",part,idx)
        cases[2*list(G).index(n)+f]+=1
        s=join(n,f,w,x)
        q0,r0,m0,b0=recount(s)
        if f:
            q0,r0=r0,q0
        need((q0,m0,q0+r0+m0)==(q,m,t) and t<=G[n] and
             2*q+m+int(n==187 and f==0)<=G[n],"cost",n,f,s)
        need(n>=188,"short counterexample",n,s)
        if n==188:
            need(t>=10 and t+b0>=12,"width 188",s,t,b0)
        if n==192:
            need(t>=12 and 2*t+b0>=30,"width 192",s,t,b0)
        yield n,f,normalized(s,f),q,t,b0
    need(cases==batch["stats"][2::3],"per-case counts",part,cases)


def collect(folder,results,parts,reader=candidates):
    seen={188:{},192:{}}
    raw=Counter()
    hist=Counter()
    start=perf_counter()
    for pos,j in enumerate(parts,1):
        for n,f,s,q,t,b in reader(folder,results,j):
            x=int(s,2)
            raw[n,f]+=1
            prev=seen[n].get(x,0)
            if prev:
                fixed=s[::2]
                need(prev&3==1<<(1-f) and
                     fixed[::-1] in (fixed,fixed.translate(FLIP)),"duplicate",n,s)
            else:
                hist[n,q]+=1
            seen[n][x]=prev|(1<<f)|(t<<2)
        if pos%256==0 or pos==len(parts):
            print("recounted",pos,"elapsed",round(perf_counter()-start,1),
                  "raw",sorted(raw.items()),flush=True)
    for n in seen:
        single=sum(1 for value in seen[n].values() if value&3==3)
        print(n,"distinct",len(seen[n]),"repeated across placements",single,
              "per fixed cost",[hist[n,k] for k in range(8)])
    return seen


def compare(words,n):
    # Compare every output. The digest is only a convenient label.
    h=sha256()
    path=Path(__file__).with_name(f"{n}.txt.xz")
    with lzma.open(path,"rb") as source:
        for index,x in enumerate(sorted(words)):
            row=digits(x,n).encode("ascii")
            need(source.readline()==row+b"\n","different entry",n,index)
            h.update(row)
        need(not source.read(1),"longer stored list",n)
    return h.hexdigest()


def orientations(seen,n,cap):
    out={}
    for x,value in seen.items():
        t=value>>2
        if t<=cap:
            out[first(x,n)]=t
            out[first(int(digits(x,n)[::-1],2),n)]=t
    return out


def extend(table,n,cap):
    """Appending v adds exactly the hits whose other four sites have colour v."""
    out={}
    masks=[sum(1<<(i*d-1) for i in range(1,5)) for d in range(1,min(45,n//4)+1)]
    for x,t in table.items():
        zero=one=t
        for mask in masks:
            a=x & mask
            zero+=a==0
            one+=a==mask
            if zero>cap and one>cap:
                break
        if zero<=cap:
            out[2*x]=zero
        if one<=cap:
            out[2*x+1]=one
    return out


def full(s):
    return sum(s[i]==s[i+d]==s[i+2*d]==s[i+3*d]==s[i+4*d]
               for d in range(1,(len(s)-1)//4+1) for i in range(len(s)-4*d))


def conclusions(seen):
    for n in (188,192):
        expected_size,expected_digest=EXPECTED_LISTS[n]
        need(len(seen[n])==expected_size,"list size",n,len(seen[n]))
        value=compare(seen[n],n)
        print("fixed even, last fixed bit zero",n,value,flush=True)
        need(value==expected_digest,"list digest",n,value)
    for n,cap,stop in [(188,11,192),(192,13,194)]:
        table=orientations(seen.pop(n),n,cap)
        while True:
            observed=dict(sorted(Counter(table.values()).items()))
            print(n,"cap",cap,observed,flush=True)
            expected={} if n==192 and cap==11 else EXPECTED[n]
            need(observed==expected,"extension",n,cap,observed)
            if n==193:
                need(all(full(digits(x,n))==17 for x in table),"full at 193")
            if n==stop:
                break
            table=extend(table,n,cap)
            n+=1


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--sample",action="store_true",help="only the available pairs")
    opt=parser.parse_args()
    parts=list(range(blocks.PARTS))
    if opt.sample:
        parts=[j for j in parts if (opt.folder/f"{j:04}.json").exists()]
        need(parts,"empty sample")
    seen=collect(opt.source,opt.folder,parts)
    if opt.sample:
        print("Sample only. No completeness conclusion.")
        return
    conclusions(seen)
    print("All batches and all local inputs checked. The searches are computational.")


if __name__=="__main__":
    main()
