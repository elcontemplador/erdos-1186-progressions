"""Boundary and mutation tests for the through-15 readback."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import itertools
import lzma
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import quick15 as q
from quick15 import cross195 as c, need


def hits(s,n=45):
    return [(i,d) for d in range(1,n+1) for i in range(len(s)-4*d)
            if s[i]==s[i+d]==s[i+2*d]==s[i+3*d]==s[i+4*d]]


def normal(s):
    h=hits(s)
    bal=sum((1 if i%2==0 else -1) for i,d in h if d%2==0)
    if bal>0:
        s=s[::-1]
    return s if s[-2]=="0" else s.translate(str.maketrans("01","10"))


def encode(s):
    return int(s,2).to_bytes(24,"big")


def reject(fn,*args):
    with redirect_stdout(StringIO()):
        try:
            fn(*args)
        except ArithmeticError:
            return 1
    raise AssertionError("a damaged input was accepted")


def check():
    final=(q.HERE/"rows195.txt").read_text(encoding="ascii").splitlines()
    c.check(final)
    sample=sorted({normal(s[:192]) for s in final[::19]})
    with lzma.open(q.FILE,"rb") as f:
        rows=f.read(24*20)
    sample+= [format(int.from_bytes(rows[i:i+24],"big"),"0192b")
              for i in range(0,len(rows),24)]
    sample=sorted(set(sample))
    unit=int.from_bytes(bytes([1]*len(sample)),"little")
    packed=b"".join(map(encode,sample))
    cols=list(q.columns(packed,unit))
    t,b=q.root(cols,unit)
    for j,s in enumerate(sample):
        h=hits(s)
        need((t>>(8*j))&255==len(h),"direct count")
        need((b>>(8*j))&255==sum(d==44 for i,d in h),"step 44")
    found=set()
    for a in (cols,cols[::-1]):
        q.descend(a,t,b,unit,found)
    want=set()
    for s in sample:
        for a in (s,s[::-1]):
            for last in itertools.product("01",repeat=3):
                w=a+"".join(last)
                if len(hits(w))<=15:
                    want.add(w if w[0]=="0" else w.translate(str.maketrans("01","10")))
    need(found and found==want and found<=set(final),"extensions")
    need(sorted(d for i,d in hits(c.UPPER,48))==[9,27,37]+[44]*13,"upper")
    failed=0
    for z in (final[:-1],final+[final[0]],final[:-1]+[c.UPPER],
              final[:-1]+["0"*195],final[:-1]+["1"+final[-1][1:]]):
        failed+=reject(c.check,z)
    with TemporaryDirectory() as folder:
        path=Path(folder)/"test.xz"
        for raw in (b"",packed,packed[:-1],packed[24:]+packed[:24],
                    packed[:24]+packed,bytes(24),bytes([255])*24,
                    packed[:23]+bytes([packed[23]^2])):
            path.write_bytes(lzma.compress(raw,preset=0))
            failed+=reject(q.check,path,7)
    print("Sample",len(sample),"terminals",len(found),"mutations rejected",failed)


if __name__=="__main__":
    check()
