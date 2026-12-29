"""Recover the arguments of every elementary bit test at the target widths."""
from collections import Counter
import ctypes as C
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_cover import U, I, P, need
from check_merge import lines,limbs

TYPES=7
SLOTS=23


def indices(a):
    while a:
        yield (a&-a).bit_length()-1
        a &= a-1


def columns(masks):
    # A conjunction is identified by its truth value on the constant
    # input and the list of single-site changes which make it false.
    base = masks[0]
    groups = {b:[] for b in indices(base)}
    for i,m in enumerate(masks[1:]):
        need(m & ~base == 0, "inactive slot",i)
        for b in indices(m^base):
            groups[b].append(i)
    return groups


def fixed(lib):
    total = 0
    for n in range(96):
        for v in (0,1):
            start = (1<<n)-1 if v else 0
            bits = []
            for j in range(-1,n):
                x = start if j<0 else start^(1<<j)
                mask = lib.end_test(n,22,*limbs(x))
                bits.append((mask>>(32*v)) & ((1<<32)-1))
            rows = columns(bits)
            want = {d-1:[k*d-1 for k in range(1,5)] for d in range(1,min(22,n//4)+1)}
            need(rows==want, "fixed test",n,v)
            total += len(rows)
    print("Fixed endpoint conjunctions",total)


def literal(n,f,rank):
    close, warn = Counter(), Counter()
    for points in lines(n):
        sites = sorted((i for i in points if i in rank),key=rank.get)
        if not sites:
            continue
        close[sites[-1],len(sites),points] += 1
        if len(sites)<5:
            warn[sites[-2],sites[-1],points] += 1
    return close,warn


def inspect(lib,n,f,span,v):
    nr = (n+f)//2
    raw = (C.c_uint32*((n+1)*nr*TYPES))()
    order = (I*nr)()
    targets = (I*(nr*TYPES*SLOTS))()
    ok = lib.probe(n,f,span,v,raw,order,targets)
    need(ok==nr, "probe",n,f,span,v,ok)
    need(sorted(order)==list(range(nr)),"permutation")
    rank = {2*j+1-f:k for k,j in enumerate(order)}
    left,right=order[0],order[0]
    for k,j in enumerate(order):
        left,right=min(j,left),max(j,right)
        need(right-left==k,"interval")
    close,warn = Counter(),Counter()
    for k,j in enumerate(order):
        here = 2*j+1-f
        for category in range(TYPES):
            offset = TYPES*k+category
            for b,old in columns(raw[offset::TYPES*nr]).items():
                need(b<SLOTS,"slot")
                points = [here,*old]
                if category<3:
                    close[here,(5,2,3)[category],tuple(sorted(points))] += 1
                else:
                    dst = targets[offset*SLOTS+b]
                    need(0<=dst<nr,"destination")
                    there = 2*dst+1-f
                    points.append(there)
                    warn[here,there,tuple(sorted(points))] += 1
    expected, pending = literal(n,f,rank)
    need(close==expected, "closing rows",n,f,span,v,list((expected-close).items())[:1])
    need(warn==pending, "obligations",n,f,span,v,list((pending-warn).items())[:1])
    return sum(close.values()),sum(warn.values())


def run(path,spans):
    lib = C.CDLL(str(path.resolve()))
    lib.end_test.argtypes = [I,I,U,U]
    lib.end_test.restype = U
    lib.probe.argtypes = [I]*4+[P]*3
    lib.probe.restype = I
    fixed(lib)
    for span in spans:
        hit = due = 0
        for n in (186,187,188,192):
            for f in (0,1):
                for v in (0,1):
                    a,b = inspect(lib,n,f,span,v)
                    hit += a
                    due += b
        print("span",span,"closing tests",hit,"obligations",due,flush=True)
    print("Every reconstructed clause agrees with the literal progression list.")


if __name__=="__main__":
    run(Path(sys.argv[1]),list(map(int,sys.argv[2:])) or [3,4])
