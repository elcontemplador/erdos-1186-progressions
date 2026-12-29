"""Negative controls for the checks on 196-site execution records."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import receipts as r

EMPTY = sha256(b"").hexdigest()
NONEMPTY = sha256(b"example").hexdigest()


def reject(fn, *args):
    try:
        fn(*args)
    except ArithmeticError:
        return 1
    raise ArithmeticError(("accepted changed input", args))


def prefix_tests():
    from random import Random
    rand = Random(196)
    cases = 0
    for n in (20,21,22):
        for i in range(512):
            x = rand.randrange(1<<(n-1))
            s = format(x,"0"+str(n)+"b")
            start = [i for d in range(1,(n-1)//4+1) for i in range(n-4*d)
                     if len(set(s[i:i+4*d+1:d]))==1]
            allowed = len(start)<=4 and min(start,default=2)>=2
            if r.guard.admissible(n,x)!=allowed:
                raise ArithmeticError(("literal prefix",s))
            cases += 1
    print("Literal prefix tests",cases)
    demo = dict(j=0,heads=[0],sizes=[0],hist=[0]*108)
    r.guard.prefixes(demo)
    for pos in (29,30,31):
        bad = deepcopy(demo)
        bad["hist"][pos] += 1
        reject(r.guard.prefixes,bad)
    demo["sizes"]=[1]
    reject(r.guard.prefixes,demo)
    print("Rejected four altered prefix checks")


def check():
    count = 0
    for mode in ("end","border","rim"):
        doc = dict(j=0,span=3 if mode=="border" else 4,
                   stats=[1,10,0,1,11,0]+[0]*(42 if mode=="end" else 48),
                   hist=[0]*17,sizes=[1]+[0]*63,raw=0,n=0,fixed=NONEMPTY,answers=EMPTY,
                   words=EMPTY,short=EMPTY,digests=[NONEMPTY,EMPTY])
        r.consistent(doc,mode,0)
        changes = [("j",False),("span",float(doc["span"]))]
        if mode=="border":
            changes += [("digests",[NONEMPTY,"Z"*64]),("digests",[NONEMPTY,NONEMPTY]),
                        ("digests",[EMPTY,EMPTY])]
        else:
            changes += [("raw",1),("n",1),("n",-1),("raw",0.0),("words",NONEMPTY),
                        ("fixed",EMPTY),("answers",NONEMPTY),("answers","+"*64)]
        if mode=="end":
            changes.append(("short",NONEMPTY))
        else:
            changes.append(("sizes",[-1,2]+[0]*62))
        for key,value in changes:
            altered = deepcopy(doc)
            altered[key] = value
            count += reject(r.consistent,altered,mode,0)
    a = [1,100,0, 1,70,2]
    b = [1,110,1, 1,72,1]
    count += reject(r.dominates,a,b,"rim",0)
    count += reject(r.dominates,b,a,"end",0)
    print("Rejected",count,"altered record checks")


if __name__=="__main__":
    check()
    prefix_tests()
