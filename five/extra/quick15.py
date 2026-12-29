"""Verify the stored 192-site inputs and all extensions through width 195.

No compiler is needed. The expensive proof of completeness is separate.
"""
from hashlib import sha256
import lzma
from pathlib import Path
import sys
import time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cross195
sys.path.insert(0,str(HERE.parent/'verify'))
from quick import at_least, hit, extra, need

FILE=HERE/"roots15.xz"
NUMBER=10_113_129
DIGEST="539eb3d716f2614a1922d7b49b90d36ec069640c9f2441edf405936e81ccdece"
BLOCK=8192


def columns(data,unit):
    for j in range(24):
        lane=int.from_bytes(data[j::24],"little")
        for bit in range(7,-1,-1):
            yield (lane>>bit)&unit


def root(cols,unit):
    need(len(cols)==192 and cols[190]==0,"orientation")
    q=m=t=b=0
    for d in range(1,46):
        both=[0,0]
        for j in range(192-4*d):
            both[j%2]+=hit(cols[j],cols[j+d],cols[j+2*d],cols[j+3*d],cols[j+4*d],unit)
        t+=both[0]+both[1]
        # Prior count <=15, at most 188 more. Additions cannot cross bytes.
        need(not t&(240*unit),"invalid hit total",d)
        if d%2:
            m+=both[0]+both[1]
        else:
            q+=both[0]
        if d==44:
            b=both[0]+both[1]
    need(not at_least(2*q+m,16,unit),"mixed budget")
    need(at_least(t,12,unit)==unit,"minimum at 192")
    need(at_least(2*t+b,30,unit)==unit,"weight at 192")
    need(at_least(t+b,16,unit)==unit,"second weight at 192")
    return t,b


def descend(cols,t,b,unit,found):
    n=len(cols)
    if n==195:
        mask=unit^at_least(t,16,unit)
        while mask:
            low=mask&-mask
            j=low.bit_length()-1
            s="".join(str((v>>j)&1)for v in cols)
            found.add(s if s[0]=="0" else s.translate(str.maketrans("01","10")))
            mask-=low
        return
    for v in (0,unit):
        a=t+extra(cols,v,unit)
        dead=at_least(a,16,unit)
        if dead==unit:
            continue
        # Clip exhausted lanes at 16 so the next addition cannot exceed 61.
        live=unit^dead
        a=(a&(15*live)) | (16*dead)
        c=b+hit(v,cols[-44],cols[-88],cols[-132],cols[-176],unit)
        if n==192:
            need(at_least(a,13,unit)==unit,"minimum at 193")
        if n==193:
            need(at_least(a,14,unit)==unit,"minimum at 194")
            # c <= 17, so 4a+c <= 81. A clipped lane passes automatically.
            need(at_least(4*a+c,64,unit)==unit,"weight at 194")
        descend(cols+[v],a,c,unit,found)


def check(path,batch=BLOCK):
    need(batch>0,"block length")
    start=time.perf_counter()
    prev=-1
    n=0
    h=sha256()
    found=set()
    with lzma.open(path,"rb")as f:
        while raw:=f.read(24*batch):
            L,r=divmod(len(raw),24)
            need(not r,"partial word")
            for j in range(0,len(raw),24):
                x=int.from_bytes(raw[j:j+24],"big")
                need(x>prev,"unsorted or duplicate")
                prev=x
            h.update(raw)
            unit=int.from_bytes(b"\x01"*L,"little")
            cols=list(columns(raw,unit))
            t,b=root(cols,unit)
            for arr in (cols,cols[::-1]):
                descend(arr,t,b,unit,found)
            n+=L
            if n%(batch*256)==0:
                print("Rows",n,"terminal words",len(found),"seconds",round(time.perf_counter()-start,1),flush=True)
    label=h.hexdigest()
    print("All 192-site rows",n,label)
    need(n==NUMBER and label==DIGEST,"stored list")
    cross195.check(found)
    need((HERE/"rows195.txt").read_text(encoding="ascii").splitlines()==sorted(found),"published list")
    print("Terminal words agree. Total seconds",round(time.perf_counter()-start,1))
    print("Checking stored inputs does not establish their completeness.")


if __name__=="__main__":
    check(FILE)
