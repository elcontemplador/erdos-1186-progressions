"""Recompute the six early minima through step 44. See EARLY.md."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import ctypes as C
from pathlib import Path
from time import perf_counter

# Matching examples from D. Rosa, rare.md sections 2 and 5, joint.md section 1.
WORD = "0110111101111000101110100100001000011101000101101111011010001011100001000010010111010001011011110110100010111010010000100001110100011110111101111000101110000100001001011101000111101"
SECOND = "0010000111010001111011110110100010111010010000100101110100011110111101101000101110100100001001011101000101101111011010001011100001000010000111010001111011110110100010111000010011000100"
LAST = "1" + SECOND
COUNTS = {178:1, 179:2, 180:3, 181:4, 182:4, 183:5, 184:5, 185:6}
WIDTHS = (178,179,180,181,183,185)
U = C.c_uint64
SIZE = 48+94
BLOCKS = 1024
PREFIX = 20

def witness():
    for n,c in COUNTS.items():
        w = (WORD if n<=181 else SECOND if n in (183,184) else LAST)[:n]
        if n==182:
            w = "10001100100001110100010110111101111000101110000100001000011101000111101111011010001011101001000010000111010001011011110110100010111010010000100101110100011110111101101000101110000100"
        ds = [d for d in range(1,(n-1)//4+1) for i in range(n-4*d)
              if len(set(w[i:i+5*d:d]))==1]
        if len(w)!=n or not set(w)<={"0","1"} or len(ds)!=c or max(ds)>44:
            raise ValueError((n,len(w),ds))
        print("example",n,ds)

def main():
    parser = ArgumentParser()
    parser.add_argument("library")
    parser.add_argument("--jobs",type=int,default=1)
    parser.add_argument("--span",type=int,default=4)
    args = parser.parse_args()
    witness()
    lib = C.CDLL(str(Path(args.library).resolve()))
    fn = lib.early
    fn.argtypes = [C.c_int,U,U,C.POINTER(U),C.c_int]
    fn.restype = C.c_int
    size = (1<<(PREFIX-1))//BLOCKS
    if BLOCKS*size!=1<<(PREFIX-1):
        raise ArithmeticError("partition")
    def work(i):
        log = (U*SIZE)()
        code = fn(PREFIX,i*size,(i+1)*size,log,args.span)
        if code!=0:
            raise ArithmeticError(("candidate or error",i,code))
        # Through depth 47 the direct binary bound suffices. Each later
        # level has at most twice as many visits as the preceding level.
        bound = size
        for n in range(PREFIX,94):
            if bound>=1<<63 or log[48+n]>bound:
                raise ArithmeticError(("count",i,n,bound))
            bound = 2*log[48+n]
        return tuple(log)
    t = perf_counter()
    totals = [0]*SIZE
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        for i,row in enumerate(ex.map(work,range(BLOCKS)),1):
            totals = [x+y for x,y in zip(totals,row)]
            if i%64==0:
                print(i,BLOCKS,round(perf_counter()-t,2),flush=True)
    for k,n in enumerate(WIDTHS):
        for f in (0,1):
            offset = 4*(2*k+f)
            print(n,f,*totals[offset:offset+4])
    print("Fixed nodes",sum(totals[48:]),"at stopping lengths",totals[48+89:])
    print("No violating leaf")

if __name__=="__main__":
    main()
