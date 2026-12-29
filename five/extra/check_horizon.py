"""Literal generation controls and checks on the two-colour implications."""
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import horizon as h
from horizon import need


def literal(base, head):
    n,cut,cap,r,border = base
    cells = [0]*n
    result = []
    levels = [0]*131
    def visit(k,q,bias):
        if k>=len(head):
            levels[10+k] += 1
        if k==n:
            if bias<=0:
                x = int("".join(map(str,cells)),2)
                result.append((x,q))
                levels[q] += 1
            return
        for c in ([int(head[k])] if k<len(head) else [0,1]):
            cells[k] = c
            t,a = q,bias
            for d in range(1,min(cut,k//4)+1):
                i = k-4*d
                if cells[i]==cells[i+d]==cells[i+2*d]==cells[i+3*d]==c:
                    if i<border or k>=n-border:
                        break
                    t += 1
                    a += min(r,max(-r,n-1-2*(i+2*d)))
            else:
                if t<=cap and a<=(cap-t)*r:
                    visit(k+1,t,a)
    visit(0,0,0)
    return result,levels


def full(s,base):
    n,cut,cap,r,border = base
    hits = [(i,i+4*d) for d in range(1,cut+1) for i in range(n-4*d)
            if s[i:i+4*d+1:d] in ("00000","11111")]
    if len(hits)>cap or any(i<border or j>=n-border for i,j in hits):
        return None
    if sum(max(-r,min(r,n-1-i-j)) for i,j in hits)>0:
        return None
    return int(s,2),len(hits)


def branch(x,f,pivot,choice):
    """Literal implications on all 236 indices, without using masks."""
    cells = [None]*236
    cells[f::2] = list(map(int,f"{x:0118b}"[::-1]))
    cells[2*pivot+f+1] = choice
    pairs = []
    for d in range(1,46,2):
        for i in range(f,236-4*d,2):
            if i>=38 and i+4*d<198:
                continue
            c = cells[i]
            if c==cells[i+2*d]==cells[i+4*d]:
                pairs.append((i+d,i+3*d,c))
    changed = True
    while changed:
        changed = False
        for u,v,c in pairs:
            if cells[u]==cells[v]==c:
                return True
            if cells[u]==c and cells[v] is None:
                cells[v] = 1-c
                changed = True
            if cells[v]==c and cells[u] is None:
                cells[u] = 1-c
                changed = True
    for d in range(2,46,2):
        for i in range(1-f,236-4*d,2):
            if i>=38 and i+4*d<198:
                continue
            j = i+4*d
            if cells[i] is not None and len(set(cells[i:j+1:d]))==1:
                return True
    return False


def main():
    lib = h.library(Path(sys.argv[1]))
    solve = h.pivot_library(Path(sys.argv[2]))
    total = 0
    for spec in [(9,2,9,24,0),(12,2,0,3,1),(14,3,7,5,2),
                 (16,3,2,6,3),(17,4,0,24,0),(18,4,9,24,2)]:
        n = spec[0]
        for j in range(32):
            head = f"{j:06b}"
            answers,counts = h.search(lib,spec,6,j,1)
            need((answers,counts)==literal(spec,head),"generation",spec,head)
            every = [full(head+"".join(t),spec) for t in product("01",repeat=n-6)]
            need(answers==[row for row in every if row is not None],"all words")
            total += len(every)
    print("Small literal strings",total,flush=True)
    records = []
    for j in (39628631,499880470,306879774,46701085):
        head = f"{j:030b}"
        answers,counts = h.search(lib,h.BASE,30,j,1)
        need((answers,counts)==literal(h.BASE,head),"production width",head)
        print("Head",j,"nodes",sum(counts[10:]),"records",len(answers),flush=True)
        for x,q in answers:
            need(h.literal(x)==q,"direct charge")
            indices = h.pivots(x,solve)
            for f,k in enumerate(indices):
                for v in (0,1):
                    need(branch(x,f,k,v),"implication check")
            records.append((x,*indices))
    need(records,"positive controls")
    h.propagate(records)
    for bad in ([(0,-1,0)],[(0,0,117)],[(0,0,0)],[(0,0,0)]+records):
        try:
            h.propagate(bad)
        except ArithmeticError:
            continue
        raise ArithmeticError("accepted bad pivot data")
    print("Verified",4*len(records),"pivot cases and rejected four altered inputs.")


if __name__=="__main__":
    main()
