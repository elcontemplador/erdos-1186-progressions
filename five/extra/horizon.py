"""Fixed-class concentration test for the 236-site window.

See HORIZON.md. The shorter lower bound is an independent input.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import ctypes
import json
import lzma
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"verify"))
import blocks
import check_merge as b
from check_cover import U, I, P, need

# Width of one parity class, internal step limit, budget, radius, border.
BASE = (118,22,9,24,19)
PARTS = blocks.PARTS
PREFIX = 20
FILE = HERE/"horizon.jsonl.xz"


def library(path):
    lib = b.library(path)
    lib.horizon.argtypes = [I]*6 + [U,P,U,P]
    lib.horizon.restype = U
    return lib


def search(lib, base, size, head, cap=64):
    while True:
        hist = (U*131)()
        store = (U*(2*cap))()
        k = lib.horizon(*base,size,head,store,cap,hist)
        if k != b.LIMIT:
            break
        cap = max(1,cap*4)
        need(cap<=1<<22,"buffer",head)
    need(k==sum(hist[:10]) and k<=cap, "counts", head)
    rows = []
    for i in range(k):
        x = store[2*i]+(store[2*i+1]<<64)
        q = x>>120
        x &= (1<<120)-1
        need(x>>(base[0]-size)==head and q<=base[2], "record", head)
        rows.append((x,q))
    return rows,hist[:]


def check_counts(hist):
    need(len(hist)==131 and all(type(a)is int and a>=0 for a in hist), "bad counters")
    count = hist[10:]
    need(not any(count[:PREFIX]+count[119:]) and count[PREFIX]<=128,"prefix counts")
    for x,y in zip(count[PREFIX:],count[PREFIX+1:]):
        need(2*x<1<<64 and y<=2*x,"depth")
    need(sum(hist[:10])<=count[118], "terminals")


def generate(lib,j):
    total = [0]*131
    output = []
    for head in blocks.roots(j):
        got,hist = search(lib,BASE,PREFIX,head)
        total = [x+y for x,y in zip(total,hist)]
        output.extend([f"{x:030x}",q] for x,q in got)
    check_counts(total)
    need(len(output)==sum(total[:10]),"batch size")
    return [j,total,output]


def build_id(path, old=False):
    shared = HERE.parent/"verify"
    files = [path,HERE/"horizon.c",shared/"cover.c",shared/"merge.c"]
    if not old:
        files += [HERE/"horizon.py",shared/"check_cover.py",shared/"blocks.py",shared/"check_merge.py"]
    lab = [blocks.binary_digest(p) for p in files]
    if not old:
        lab.append([*BASE,PREFIX,PARTS,blocks.HEADS])
    return lab


def verify_prefixes(local, hist):
    # Every hit by depth 22 starts before fixed position 19.
    # Enumerate independently up to that level from each normalized head.
    counts = [0,0,0]
    layer = list(local)
    for i in range(3):
        live = []
        for x in layer:
            n = PREFIX+i
            for d in range(1,(n-1)//4+1):
                y = x^(x>>d)
                if (~(y|(y>>d)|(y>>(2*d))|(y>>(3*d)))) & ((1<<(n-4*d))-1):
                    break
            else:
                live.append(x)
        counts[i] = len(live)
        layer = [v for a in live for v in (a*2,a*2+1)]
    need(hist[10+PREFIX:13+PREFIX]==counts,"wrong prefix census",counts)
    return counts


def run(opt):
    lib = library(opt.library)
    folder = opt.folder
    folder.mkdir(parents=True,exist_ok=True)
    identity = build_id(opt.library)
    def batch(j):
        target = folder/f"{j:04}.json"
        if target.is_file():
            doc = blocks.get_json(target)
            need(doc["build"]==identity and doc["record"][0]==j, "resume",j)
            data = doc["record"]
        else:
            data = generate(lib,j)
            blocks.put_json(target,dict(record=data,build=identity))
        return len(data[2]),sum(data[1][10:])
    t0 = time.perf_counter()
    kept = visits = 0
    with ThreadPoolExecutor(max_workers=opt.jobs) as pool:
        for i,(k,v) in enumerate(pool.map(batch,range(opt.start,opt.end)),1):
            kept += k
            visits += v
            if i%128==0 or i==opt.end-opt.start:
                print(i,"batches",kept,"words",visits,"nodes",round(time.perf_counter()-t0,1),flush=True)
    print("Fixed generation only. Recount and test both placements separately.")


def records(path, identity):
    for j in range(PARTS):
        d = blocks.get_json(path/f"{j:04}.json")
        need(d["build"]==identity and d["record"][0]==j,"build or batch", j)
        yield d["record"]


def literal(x):
    s = f"{x:0118b}"
    need(len(s)==118 and s[0]=="0","symmetry")
    q = score = 0
    for d in range(1,23):
        a = x ^ (x>>d)
        same = ~(a | a>>d | a>>(2*d) | a>>(3*d)) & ((1<<(118-4*d))-1)
        while same:
            low = same & -same
            end = 118 - low.bit_length()
            first = end - 4*d
            need(19<=first and end<99 and len(set(s[first:end+1:d]))==1,"rim")
            score += 24+max(-24,min(24,117-first-end))
            q += 1
            same -= low
    need(q<=9 and score<=24*q, "cost")
    return q


def pivot_library(path):
    lib = ctypes.CDLL(str(path.resolve()))
    lib.pivot.argtypes = [U,U,ctypes.POINTER(I)]
    lib.pivot.restype = I
    return lib.pivot


def pivots(x, fn):
    # The low bit of x is now the first fixed site. Reversal of the full
    # interval preserves the excluded outer sites, and we try both parities.
    out = (I*2)()
    need(fn(x & b.LIMIT,x>>64,out)==3,"missing pivot",x,list(out))
    return list(out)


def write(path, folder, fn, identity):
    with lzma.open(path,"xb",preset=3) as out:
        for j,hist,words in records(folder,identity):
            more = [[s,q,*pivots(int(s,16),fn)] for s,q in words]
            out.write(json.dumps([j,hist,more],separators=(",",":")).encode("ascii")+b"\n")


def propagate(rows):
    """Check all four cases for each word, using literal 236-site indices."""
    n = len(rows)
    full = (1<<n)-1
    # In a bit mask a 1 identifies a word in the block. The upper half
    # repeats the same block for the other colour of the chosen vertex.
    cols = list(zip(*(f"{x:0118b}" for x,u,v in rows),strict=True))[::-1]
    one = [int("".join(col[::-1]),2) for col in cols]
    zero = [full^z for z in one]
    all_bits = full | (full<<n)
    for f in (0,1):
        deny = []
        pure = []
        for d in range(1,46):
            for i in range(236-4*d):
                if i>=38 and i+4*d<198:
                    continue
                # Tests with three fixed and two free sites.
                if d%2 and i%2==f:
                    a,b0,c = i//2,(i+2*d)//2,(i+4*d)//2
                    u,v = (i+d)//2,(i+3*d)//2
                    for colour,B in enumerate((zero,one)):
                        m = B[a]&B[b0]&B[c]
                        if m:
                            deny.append((u,v,colour,m|(m<<n)))
                # Tests with all five sites in the free class.
                if d%2==0 and i%2!=f:
                    pure.append(tuple((i+k*d)//2 for k in range(5)))
        forced = [[0]*118,[0]*118]
        for j,row in enumerate(rows):
            pivot = row[1+f]
            need(type(pivot)is int and 0<=pivot<117,"invalid pivot")
            slot = pivot+f
            forced[0][slot] |= 1<<j
            forced[1][slot] |= 1<<(j+n)
        for sweep in range(237):
            changed = 0
            for u,v,c,m in deny:
                a,other = forced[c],forced[1-c]
                t = a[u]&m&~other[v]
                other[v] |= t
                changed |= t
                t = a[v]&m&~other[u]
                other[u] |= t
                changed |= t
            if not changed:
                break
        else:
            raise ArithmeticError("implications did not stabilize")
        bad = 0
        for a,b0 in zip(*forced):
            bad |= a&b0
        for D in forced:
            for a,b0,c,d,e in pure:
                bad |= D[a]&D[b0]&D[c]&D[d]&D[e]
        need(bad==all_bits,"unrefuted pivot",f,n,bad.bit_count())


def inspect(stream, folder=None, identity=None):
    total = [0]*131
    checked = set()
    heads = set()
    piece = []
    orig = records(folder,identity) if folder else None
    size = 0
    for j,line in enumerate(stream):
        number,hist,words = json.loads(line)
        need(number==j and 0<=j<PARTS,"unexpected index")
        if orig is not None:
            need(next(orig)==[number,hist,[r[:2] for r in words]],"rerun difference",j)
        check_counts(hist)
        total = [x+y for x,y in zip(total,hist)]
        local = set(blocks.roots(j))
        verify_prefixes(local,hist)
        heads.update(local)
        counts = [0]*10
        for digits, q, first, second in words:
            x = int(digits,16)
            need(digits==f"{x:030x}" and x>=0 and x>>98 in local and x not in checked, "fixed word")
            checked.add(x)
            need(type(q)is int and q==literal(x), "fixed count")
            counts[q] += 1
            piece.append((x,first,second))
            if len(piece)==8192:
                propagate(piece)
                piece.clear()
        need(counts==hist[:10], "per-cost counts")
        size += 1
    if piece:
        propagate(piece)
    need(heads==set(range(1<<19)) and size==PARTS, "coverage")
    print("First levels",total[30:33])
    print("Fixed words by hits",total[:10],"fixed nodes",sum(total[10:]))
    print(len(checked),"distinct fixed words,",4*len(checked),"pivot cases refuted")
    print("The transcript alone cannot establish completeness of fixed generation.")


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("library",type=Path,nargs="?")
    p.add_argument("folder",nargs="?",type=Path)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--end",type=int,default=PARTS)
    p.add_argument("--check",action="store_true",help="compare a regenerated directory")
    p.add_argument("--write",type=Path,help="new transcript from an existing run")
    p.add_argument("--pivot",type=Path,help="pivot library for --write")
    p.add_argument("--old-run",action="store_true",help="read original C-only build identifiers")
    args = p.parse_args()
    need(0<=args.start<args.end<=PARTS and 1<=args.jobs<=64,"ranges")
    need(bool(args.folder)==bool(args.library),"supply both library and directory, or neither")
    need(not args.write or (args.folder and args.pivot),"write input")
    need(not args.old_run or (args.folder and (args.check or args.write)),"old run only for readback")
    if args.check or args.write or not args.folder:
        lab = build_id(args.library,args.old_run) if args.library else None
        if args.write:
            write(args.write,args.folder,pivot_library(args.pivot),lab)
        with lzma.open(args.write or FILE,"rb") as f:
            inspect(f,args.folder,lab)
    else:
        run(args)
