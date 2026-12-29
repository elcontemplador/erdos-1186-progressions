"""Controls for the one-pass parity cover. Enumeration at small lengths is literal."""
import ctypes
from itertools import product
from pathlib import Path
import random
import sys

U = ctypes.c_uint64
I = ctypes.c_int
P = ctypes.c_void_p

def need(ok,*why):
    if not ok:
        raise ArithmeticError(why)

def cover_fn(path):
    dll = ctypes.CDLL(str(Path(path).resolve()))
    fn = dll.cover
    fn.argtypes = [I]*4+[U,P,U,P]
    fn.restype = U
    return fn

def first(s):
    if s[0] == "0":
        return s
    return s.translate(str.maketrans("01","10"))

def direct(s,cut,radius):
    n = len(s)
    full = 0
    special = 0
    delta = 0
    for h in range(1,cut+1):
        for i in range(n-4*h):
            if s[i]==s[i+h]==s[i+2*h]==s[i+3*h]==s[i+4*h]:
                full += 1
                special += int(h==cut)
                pos=n-1-2*(i+2*h)
                delta += min(abs(pos),radius) * ((pos>0)-(pos<0))
    return full,special,delta

def selected(s,width,cut,radius):
    cost,flag,bias = direct(s,cut,radius)
    if cost > {0:7,2:5,3:4}[width-len(s)]:
        return None
    if cost==7 and flag:
        return None
    if bias>0 or (bias==0 and s>first(s[::-1])):
        return None
    return cost

def literal(width,cut,radius,prefix,head):
    p = format(head, f"0{prefix}b")
    for n in (width-3,width-2,width):
        for last in product("01",repeat=n-prefix):
            s = p+"".join(last)
            q = selected(s,width,cut,radius)
            if q is not None:
                yield (s,q)

def get(fn,params,head,capacity):
    stats = (U*129)()
    data = (U*(capacity*2))()
    k = fn(*params,head,data,capacity,stats)
    need(k<=capacity and k==sum(stats[:32]),"count",params,head,k)
    out = []
    check = [0]*32
    for j in range(k):
        a,b = data[2*j],data[2*j+1]
        q = b >> 40
        n = b >> 32 & 255
        word = ((b & 0xffffffff)<<64) | a
        need(n in (params[0],params[0]-2,params[0]-3) and q<8,"shape")
        check[8*(params[0]-n)+q] += 1
        need(word.bit_length() < n and word >> (n-params[3])==head,"root")
        out.append((format(word,f"0{n}b"),q))
    need(check==stats[:32],"distribution")
    need(len(out)==len(set(out)),"duplicates")
    return out

def test_endpoints(path):
    dll = ctypes.CDLL(str(Path(path).resolve()))
    f = dll.end_test
    f.argtypes = [I,I,U,U]
    f.restype = U
    rng = random.Random(9716331)
    total = 0
    for n in range(1,97):
        for trial in range(150):
            cut = rng.randint(1,22) if trial%3==0 else 22
            x = rng.getrandbits(n)
            if n>=4 and trial%2:
                h = rng.randint(1,min(cut,n//4))
                colour = (trial>>1)&1
                for j in range(1,5):
                    b = j*h-1
                    x = (x & ~(1<<b)) | (colour<<b)
            want = 0
            s = format(x,f"0{n}b")
            for h in range(1,cut+1):
                if 4*h <= n and s[-h]==s[-2*h]==s[-3*h]==s[-4*h]:
                    want |= 1 << (h-1 + 32*int(s[-h]))
            need(f(n,cut,x&((1<<64)-1),x>>64)==want,"endpoint",n,cut,s)
            total += 1
    print("endpoint tests",total,flush=True)

def controls(path):
    test_endpoints(path)
    fn = cover_fn(path)
    count=0
    jobs=0
    params_list=[(10,1,5,1),(13,3,6,6),(15,2,18,7),
                 (16,3,26,10),(17,4,24,6),(18,4,23,8)]
    for params in params_list:
        for i in range(2**(params[3]-1)):
            a=get(fn,params,i,1 << (params[0]-params[3]+1))
            b=list(literal(*params,i))
            need(sorted(a)==sorted(b),params,i,len(a),len(b))
            count+=len(a)
            jobs+=1
    print("full short checks",jobs,count,flush=True)
    # Choose random upper bits and exhaust the last eight positions.
    rng=random.Random(101567)
    for n in (23,25,30,31,34,36):
        for i in range(40):
            params=(n,(n-1)//4,23,n-8)
            h=rng.randrange(1<<(n-9))
            a=get(fn,params,h,1024)
            b=list(literal(*params,h))
            need(sorted(a)==sorted(b),params,h,len(a),len(b))
            count+=len(a)
            jobs+=1
    print("through 36 sites",jobs,count,flush=True)
    for bad in ((96,22,4,23,1),(96,23,24,12,0),(96,22,26,23,1<<22)):
        need(fn(*bad,None,0,None)==(1<<64)-1,"invalid accepted",bad)
    need(fn(10,1,6,1,0,None,0,(U*129)())==(1<<64)-1,"overflow accepted")
    print("invalid prefixes, capacity and parameters rejected",flush=True)

if __name__=="__main__":
    controls(sys.argv[1])
