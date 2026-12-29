"""Cross-check packed arithmetic, three extensions and damaged inputs."""
from contextlib import redirect_stdout
from io import StringIO
import lzma
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parent))
import quick
import readback
from quick import need
sys.path.insert(0,str(quick.HERE.parent/"long"))
import witness


def pack(values):
    return int.from_bytes(bytes(values),"little")


def columns(rows):
    return [pack([int(k) for k in pos]) for pos in zip(*rows)]


def control():
    cases=0
    values=list(range(128))
    unit=pack([1]*128)
    for k in range(129):
        need(quick.at_least(pack(values),k,unit)==pack([x>=k for x in values]),"comparison",k)
    for n in (188,192):
        rng=random.Random(n)
        rows=[format(rng.getrandbits(n),f"0{n}b") for _ in range(32)]
        rows+=["0"*n,"1"*n,"01"*(n//2),"10"*(n//2)]
        if n==192:
            rows+=list(witness.FACE.values())+[witness.SHORT_STEPS[:n]]
        for order in (rows,[s[::-1] for s in rows]):
            for x in ("","0","1"):
                current=[s+x for s in order]
                cols=columns(current)
                unit=pack([1]*len(current))
                for v in ("0","1"):
                    for lo,hi in ((1,45),(1,len(cols)//4),(46,len(cols)//4)):
                        direct=[sum(all(s[-a*d]==v for a in range(1,5))
                                    for d in range(lo,hi+1)) for s in current]
                        need(quick.extra(cols,int(v)*unit,unit,lo,hi)==pack(direct),
                             "extension",n,x,v,lo,hi)
                        cases+=len(direct)
    # A full extension can include long hits strictly inside its parent.
    s=witness.SHORT_STEPS
    h=lambda w: len(witness.hits(w))-len(witness.hits(w,45))
    need(h(s[:192])==4 and h(s[:193])==4 and len(witness.hits(s[:193],45))==13,
         "full-count example")
    p=s[:192]
    q,r,m,b=readback.recount(p)
    w=readback.normalized(p,int(q>r))
    quick.check(columns([w]),1)
    print("Packed comparisons",129,"extension checks",cases,
          "and long-step regression at 193.")


def mutations():
    rejected=0
    with TemporaryDirectory() as d:
        path=Path(d)/"copy.xz"
        for n in (188,192):
            with lzma.open(quick.HERE/f"{n}.txt.xz","rb") as f:
                a=f.readline()
                b=f.readline()
            def run(s,expected=False):
                with lzma.open(path,"wb",preset=0) as writer:
                    writer.write(s)
                with redirect_stdout(StringIO()):
                    return quick.verify(path,n,batch=1,expected=expected)
            need(run(a+b)[0]==2,"baseline")
            tests=[
                (a+a,False,"order or duplicate"),
                (b+a,False,"order or duplicate"),
                (a[:-1],False,"line ends"),
                (a[:7]+b"x"+a[8:],False,"alphabet"),
                (a[:-3]+b"1"+a[-2:],False,"normalization"),
                (b"0"*n+b"\n",False,"large total"),
                (a,True,"stored list"),
                (b"",True,"stored list"),
            ]
            for s,expected,label in tests:
                try:
                    run(s,expected)
                except ArithmeticError as e:
                    need(e.args[0][0]==label,"rejection",n,label,str(e))
                    rejected+=1
                else:
                    raise ArithmeticError(("accepted",n,label))
    print("Rejected",rejected,"damaged or incomplete inputs.")


if __name__=="__main__":
    control()
    mutations()
