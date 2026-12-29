"""Case of 196 sites with every 192-site window costing at least 16."""
import argparse
from concurrent.futures import FIRST_COMPLETED,ThreadPoolExecutor,wait
from hashlib import sha256
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_rim
from check_rim import BASE,LIMIT,U,b,blocks,library,need,rb,unpack

PARTS=2*blocks.PARTS
PREFIX=blocks.PREFIX
EACH=blocks.HEADS//2


def heads(j):
    a=j%2
    return blocks.roots(j//2)[a*EACH:(a+1)*EACH]


def inputs(lib,h):
    cap=65536
    while True:
        hist=(U*108)()
        buf=(U*(cap*2))()
        k=lib.rim(*BASE,PREFIX,h,buf,cap,hist)
        need(k!=LIMIT and k<=(1<<24),"fixed size",h,k)
        if k<=cap:
            break
        cap=k
    need(sum(hist[:9])==k and hist[9+PREFIX]<=1 and hist[-1]>=k,"fixed counters")
    return k,buf,hist[:]


def finish(lib,buf,k,span):
    cap=256
    while True:
        out=(U*(5*cap))()
        stats=(U*54)()
        n=lib.inward(buf,k,out,cap,stats,span,16)
        if n!=LIMIT:
            break
        cap*=2
        need(cap<=1<<22,"capacity")
    need(n<=cap and sum(stats[::3])==2*k and sum(stats[2::3])==n,"counts",k,n)
    return n,out,stats[:]


def restore(buf,k,out,n):
    # Recount the middle window. Try all four assignments to the two
    # free sites, directly counting every hit in each of the full words.
    for i in range(n):
        w,x,idx,width,f,q,m,t=b.decode(out[5*i:5*i+5])
        need(idx<k and width==192,"which word")
        v,h=unpack(buf[2*idx],buf[2*idx+1])
        need(q==h and w==(v>>1)&((1<<96)-1),"which parity")
        s=b.join(192,f,w,x)
        q0,r0,m0,b0=rb.recount(s)
        if f:
            q0,r0=r0,q0
        need(q==q0 and m==m0 and t==q0+r0+m0 and t<=16 and 2*q+m<=16,
             "expense",s)
        for word in check_rim.lift(s,f,v):
            score=sum(rb.recount(word)[:3])
            if score<=16:
                yield word


def validate(record,j,span,build):
    need(record["j"]==j and record["heads"]==heads(j) and record["base"]==list(BASE)
         and record["span"]==span,"input",j)
    need(record["build"]==build,"library mismatch",j)
    hist=record["hist"]
    z=record["stats"]
    sizes=record["sizes"]
    need(len(hist)==108 and len(z)==54 and len(sizes)==EACH,"counter lengths")
    need(all(type(v)is int and v>=0 for v in hist+z+sizes),"counter format")
    need(sum(sizes)==sum(hist[:9])<=hist[-1] and hist[9+PREFIX]<=EACH,"generation")
    need(z[::3]==[h for h in hist[:9] for f in (0,1)],"placements")
    need(all(a<=b for a,b in zip(z[::3],z[1::3])),"visited")
    need(len(record["solutions"])<=4*sum(z[2::3]),"lifts")
    for s in record["solutions"]:
        need(len(s)==196 and set(s)=={"0","1"} and sum(rb.recount(s)[:3])<=16,"output",s)
    need(len(record["digests"])==2 and all(len(g)==64 for g in record["digests"]),"digests")


def process(lib,dest,j,build,span,check):
    path=dest/f"{j:04}.json"
    if check or path.exists():
        doc=blocks.get_json(path)
        validate(doc,j,span,build)
        return doc,False
    start=time.perf_counter()
    fixed=sha256()
    leaves=sha256()
    sizes=[]
    hist=[0]*108
    stats=[0]*54
    solutions=[]
    for h in heads(j):
        k,buf,count=inputs(lib,h)
        sizes.append(k)
        hist=[a+b for a,b in zip(hist,count)]
        fixed.update(memoryview(buf).cast("B")[:16*k])
        if not k:
            continue
        n,out,s=finish(lib,buf,k,span)
        leaves.update(memoryview(out).cast("B")[:40*n])
        stats=[a+b for a,b in zip(stats,s)]
        solutions.extend(restore(buf,k,out,n))
    doc=dict(j=j,heads=heads(j),base=list(BASE),build=build,span=span,sizes=sizes,
             hist=hist,stats=stats,solutions=solutions,seconds=time.perf_counter()-start,
             digests=[fixed.hexdigest(),leaves.hexdigest()])
    validate(doc,j,span,build)
    blocks.put_json(path,doc)
    return doc,True


def build_id(path):
    d=Path(__file__).resolve().parent
    files=[path,d/"rim.c",d/"check_rim.py",d/"outer.py"]
    files.extend(d.parent/"verify"/name for name in
                 ("blocks.py","cover.c","merge.c","readback.py","check_merge.py"))
    return [blocks.binary_digest(f) for f in files]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library",type=Path)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--jobs-file",type=Path)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--end",type=int,default=PARTS)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--span",type=int,default=3)
    p=parser.parse_args()
    need(0<=p.start<p.end<=PARTS and 1<=p.jobs<=64,"parameters")
    need(1<=p.span<=96 and sys.byteorder=="little","order or byte order")
    need(sorted(h for j in range(PARTS)for h in heads(j))==list(range(1<<(PREFIX-1))),
         "prefix coverage")
    lib=library(p.library)
    build=build_id(p.library)
    if not p.check:
        p.folder.mkdir(parents=True,exist_ok=True)
    stats=[0]*54
    hist=[0]*108
    start=time.perf_counter()
    seconds=0.
    done=set()
    fresh=0
    solutions=set()
    pending=list(reversed(range(p.start,p.end)))
    running={}
    with ThreadPoolExecutor(max_workers=64)as pool:
        while pending or running:
            jobs=p.jobs
            if p.jobs_file and p.jobs_file.is_file():
                jobs=int(p.jobs_file.read_text(encoding="ascii").strip())
                need(1<=jobs<=64,"worker setting")
            while pending and len(running)<jobs:
                j=pending.pop()
                f=pool.submit(process,lib,p.folder,j,build,p.span,p.check)
                running[f]=j
            finished,_=wait(running,return_when=FIRST_COMPLETED)
            for f in finished:
                j=running.pop(f)
                doc,is_new=f.result()
                need(j==doc["j"] and j not in done,"wrong job")
                done.add(j)
                fresh+=is_new
                stats=[x+y for x,y in zip(stats,doc["stats"])]
                hist=[x+y for x,y in zip(hist,doc["hist"])]
                solutions.update(doc["solutions"])
                seconds+=doc["seconds"]
                if len(done)%64==0 or len(done)==p.end-p.start:
                    print("batches",len(done),"fresh",fresh,
                          "wall",round(time.perf_counter()-start,1),
                          "summed seconds",round(seconds,1),"fixed",sum(hist[:9]),
                          "inner",sum(stats[2::3]),"lifts",len(solutions),flush=True)
    need(done==set(range(p.start,p.end)),"missing work")
    print("Fixed counts",hist[:9],"nodes",sum(hist[9:]))
    print("Inner visits",stats[1::3],"inner outputs",stats[2::3])
    print("Distinct lifts",len(solutions))
    for s in sorted(solutions)[:5]:
        print(s)
    print("Full coverage of outer case." if len(done)==PARTS else "Sample only.")


if __name__=="__main__":
    main()
