"""Verify the stored survivors and their short extensions, without a compiler.

This does not certify that the lists are exhaustive. See README.md for
fresh enumeration and independent comparisons. Python 3.10 or later.
"""
from hashlib import sha256
import lzma
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SIZES={188:2624604,192:946755}
DIGESTS={188:"9b2b00303969e19806b2e7be19265f3ef917eb0fdcad840e27a03660a8773d37",
         192:"e6e83fb32033135df1768cd5b7b2a4e980a712d95e662a50e7e6031803f31882"}


def need(test,*info):
    if not test:
        raise ArithmeticError(info)


def at_least(a,k,unit):
    # All byte lanes of a are below 128. No sum carries into the next lane.
    return ((a+(128-k)*unit) >> 7) & unit


def hit(a,b,c,d,e,unit):
    return unit ^ ((a^b)|(a^c)|(a^d)|(a^e))


def extra(cols,v,unit,first=1,last=45):
    # Up to 48 new hits. Each byte counts a different word.
    return sum(hit(v,cols[-j],cols[-2*j],cols[-3*j],cols[-4*j],unit)
               for j in range(first,last+1))


def check(cols,unit):
    """One word per byte. Every entry of each column is zero or one."""
    n=len(cols)
    need(n in SIZES and cols[-2]==0,"normalization",n)
    q=m=t=b=0
    for d in range(1,46):
        # Even the largest step group adds at most 188 to a previous
        # total at most 15, so ordinary integer addition works per byte.
        both=[0,0]
        for j in range(n-4*d):
            both[j%2]+=hit(cols[j],cols[j+d],cols[j+2*d],cols[j+3*d],cols[j+4*d],unit)
        t+=both[0]+both[1]
        need(not t&(240*unit),"large total",n,d)
        if d%2:
            m+=both[0]+both[1]
        else:
            q+=both[0]
        if d==44:
            b=both[0]+both[1]
            if n==192:
                need(not at_least(q,7,unit)&at_least(both[0],1,unit),"fixed step 44")
    limit=11 if n==188 else 14
    need(not at_least(t,limit+1,unit) and not at_least(2*q+m,limit+1,unit),
         "outside budget",n)
    if n==188:
        need(at_least(t,10,unit)==unit and at_least(t+b,12,unit)==unit,"188 bound")
    else:
        need(at_least(t,12,unit)==unit and at_least(2*t+b,30,unit)==unit,"192 bound")

    # A missing orientation is restored by reversal. Complementing the
    # whole word just interchanges the two values of the appended bits.
    # Full length 193 also includes old hits of steps 46 and 47 inside
    # the parent. There are only 8+4 possible old hits at these steps.
    longer=sum(hit(cols[j],cols[j+d],cols[j+2*d],cols[j+3*d],cols[j+4*d],unit)
               for d in (46,47) for j in range(n-4*d)) if n==192 else 0
    floor=11 if n==188 else 14
    for order in (cols,cols[::-1]):
        for v in (0,unit):
            t1=t+extra(order,v,unit)
            if n==192:
                need(at_least(t1,13,unit)==unit,"193 truncated")
                need(at_least(t1+longer+extra(order,v,unit,46,48),14,unit)==unit,"193 full")
            if at_least(t1,floor,unit)==unit:
                continue
            for w in (0,unit):
                t2=t1+extra(order+[v],w,unit)
                need(at_least(t2,floor,unit)==unit,"two extra sites",n)
    counts=[]
    for h in range(8):
        mask=at_least(q,h,unit) ^ at_least(q,h+1,unit)
        counts.append(mask.bit_count())
    return counts


def verify(path,n,batch=8192,expected=True):
    size=n+1
    count=0
    h=sha256()
    previous=b""
    hist=[0]*8
    with lzma.open(path,"rb") as f:
        while raw:=f.read(size*batch):
            length,tail=divmod(len(raw),size)
            need(not tail and raw[n::size]==b"\n"*length,"line ends")
            need(not raw.translate(None,b"01\n") and raw.count(b"\n")==length,
                 "alphabet")
            for s in raw.splitlines():
                need(previous<s,"order or duplicate")
                previous=s
            h.update(raw.replace(b"\n",b""))
            unit=int.from_bytes(b"\x01"*length,"little")
            cols=[int.from_bytes(raw[i::size],"little")&unit for i in range(n)]
            add=check(cols,unit)
            hist=[a+b for a,b in zip(hist,add)]
            count+=length
    need(count==sum(hist),"totals")
    if expected:
        need(count==SIZES[n] and h.hexdigest()==DIGESTS[n],"stored list",n,count,h.hexdigest())
    print(n,count,"words by even cost",hist,h.hexdigest(),flush=True)
    return count,h.hexdigest()


if __name__=="__main__":
    if len(sys.argv)>1:
        raise SystemExit("Run quick.py without arguments.")
    for width in SIZES:
        verify(HERE/f"{width}.txt.xz",width)
    print("All supplied words and short extensions pass.")
    print("Completeness requires the exhaustive searches.")
