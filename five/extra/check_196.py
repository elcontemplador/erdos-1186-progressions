"""Production-width controls for width196.py. Use both placements of each class."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import width196 as W
from width196 import cp, U, need, near, rb, outer
from check_plus import a,b


def cases():
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"long"))
    import witness
    rows = (witness.UPPER[:192],witness.SHORT_STEPS[:192],
            *witness.FACE.values(),near.EXAMPLE[:192])
    return rows


def end_tests(lib):
    inputs = set()
    for word in cases():
        for f in range(2):
            s = a.first(word[f::2])
            q, z, _ = a.direct(s,22,23)
            if q <= 7:
                inputs.add((int(s,2),q,int(q==7 and z>0)))
    total = low = faults = 0
    for w,q,special in sorted(inputs):
        x,y = b.limbs(w)
        data = (U*2)(x,y + (96<<32) + (q<<40))
        k,out,stats = W.end_search(lib,data,1,4,special)
        need(sum(stats[::3])==2,"placements")
        got = set()
        for i in range(k):
            fixed,free,idx,n,f,h,m,t = b.decode(out[5*i:5*i+5])
            need((fixed,idx,n,h)==(w,0,192,q),"terminal row")
            got.add((f,free,m,t))
        ref = set()
        for f in range(2):
            rows,_ = b.solve(lib,192,f,16,1,1,w)
            ref.update((f,y,m,t) for y,(h,m,t) in rows.items())
        need(got==ref and len(ref)==k,"different order")
        if k:
            for index,change in ((0,1),(4,1<<16),(4,1<<24),(4,1<<32)):
                out[index] ^= change
                need(lib.extract15(data,1,out,k,(U*17)())==outer.LIMIT,"tampering",index)
                out[index] ^= change
                faults += 1
        hist,_ = W.compact(lib,data,1,out,k)
        n = k-hist[16]
        expect = {v for v in ref if v[-1]<=15}
        seen = set()
        for i in range(n):
            _,y,_,_,f,_,m,t = b.decode(out[5*i:5*i+5])
            seen.add((f,y,m,t))
        need(seen==expect and len(seen)==n,"compact result")
        need(lib.sixteen(data,1,out,1,(U*48)(),4,1-special)==outer.LIMIT-1,"layer")
        if k:
            need(lib.sixteen(data,1,out,k-1,(U*48)(),4,special)==outer.LIMIT,"capacity")
        total += k
        low += n
    print("End",len(inputs),total,"of which low",low,"rejected mutations",faults,flush=True)
    need(total>low>0 and {z for w,q,z in inputs}=={0,1},"empty controls")


def middle_tests(lib):
    # The lift removes just one site at each end of the fixed class.
    # This positive test of the lift uses one clean site per end. It need
    # not pass the stronger two-site test of the input generator.
    word = "0100011000100101110100010110111101101000101110000100001000011101000111101111011010001011101001000010010111010001011011110111100010111000010000100001110100011110111101101000101110100100011101001100"
    need(sum(near.direct(word,False).values()) == 17,"sample cost")
    rows = set()
    for s in (word, word[::-1]):
        for f in range(2):
            fixed = s[f::2]
            hits = [(i,i+4*d) for d in range(1,23) for i in range(98-4*d)
                    if len(set(fixed[i:i+4*d+1:d]))==1]
            if len(hits)<=8 and all(1<=i<=j<97 for i,j in hits):
                w = rb.first(b.integer(fixed),98)
                rows.add((w,len(hits)))
    found = set()
    count = 0
    for w,q in sorted(rows):
        v = (w>>1) & ((1<<96)-1)
        data = (U*2)(w & outer.LIMIT,(w>>64)+(q<<56))
        k,out,stats = W.rim_mix(lib,data,1,5)
        ref = set()
        for f in range(2):
            other,_ = b.solve(lib,192,f,17,0,1,v)
            ref.update((f,y) for y in other)
        got = set()
        for i in range(k):
            _,y,_,_,f,_,_,_ = b.decode(out[5*i:5*i+5])
            got.add((f,y))
        need(ref==got and len(ref)==k,"rim order")
        for s in W.lifts(data,1,out,k):
            found.update((s,s.translate(rb.FLIP)))
        count += k
    print("Rim",len(rows),count,"lifts with colours",len(found),flush=True)
    need(word in found,"lost sample")


if __name__=="__main__":
    end_tests(W.end_lib(Path(sys.argv[1])))
    middle_tests(outer.library(Path(sys.argv[2])))
