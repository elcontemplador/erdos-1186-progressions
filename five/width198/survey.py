"""Exact search for a word of length 198 with total at most 18, under the
necessary endpoint conditions proved from the archived 196-site search."""
from argparse import ArgumentParser
import os, time, sys, json, ctypes
from pathlib import Path
from concurrent.futures import FIRST_COMPLETED,ThreadPoolExecutor,wait
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial as a
from trial import b,U,need,blocks
import examples as ex
from check_rim import unpack

PREFIX=20
EACH=32
PARTS=(1<<(PREFIX-1))//EACH
PARAMS=(99,24,9,24,1,PREFIX)
SPAN=4

def heads(j):
    return [((EACH*j+i)*324173+82357)%(1<<(PREFIX-1)) for i in range(EACH)]

def audit_answers(n,out,buf,k):
    for i in range(n):
        w,x,idx,width,f,q,m,t=b.decode(out[5*i:5*i+5])
        need(idx<k and width==198,"source")
        v,h=unpack(buf[2*idx],buf[2*idx+1])
        need((q,w)==(h,v),"wrong ancestor")
        s=b.join(198,f,w,x)
        groups=list(ex.groups(s))
        mixed=sum((r[1]-r[0])%2 for r in groups)
        fixed=sum((r[1]-r[0])%2==0 and (r[0]-1)%2==f for r in groups)
        need((len(groups),mixed,fixed)==(t,m,q) and t<=18 and 2*q+m<=18,"wrong hit counts")
        yield s

def validate(r,j,build):
    need(r["j"]==j and r["heads"]==heads(j) and r["params"]==list(PARAMS)
         and r["span"]==SPAN,"inputs",j)
    need(r["build"]==build,"library mismatch",j)
    hist=r["hist"]
    z=r["stats"]
    sizes=r["sizes"]
    need(len(hist)==110 and len(z)==60 and len(sizes)==EACH,"counter lengths")
    need(all(type(v)is int and v>=0 for v in hist+z+sizes),"counter format")
    need(sum(sizes)==sum(hist[:10])<=hist[-1] and hist[10+PREFIX]<=EACH,"generation")
    need(not any(hist[10:10+PREFIX]) and hist[10+76]<1<<41,"safety")
    need(all(y<=2*x for x,y in zip(hist[10+PREFIX:],hist[11+PREFIX:])),"levels")
    need(z[::3]==[h for h in hist[:10] for f in (0,1)],"placements")
    need(all(x<=y for x,y in zip(z[::3],z[1::3])),"visited")
    need(len(r["solutions"])==sum(z[2::3]),"terminal count")
    for s in r["solutions"]:
        need(len(s)==198 and set(s)=={"0","1"} and len(list(ex.groups(s)))<=18,"output",s)
    need(len(r["digests"])==2 and all(len(g)==64 for g in r["digests"]),"digests")

def process(lib,dest,j,build,check):
    path=dest/f"{j:05}.json"
    if check or path.exists():
        doc=blocks.get_json(path)
        validate(doc,j,build)
        return doc,False
    start=time.perf_counter()
    fixed=sha256()
    leaves=sha256()
    sizes=[]
    hist=[0]*110
    stats=[0]*60
    solutions=[]
    for h in heads(j):
        k,buf,count=a.fixed(lib,h,PARAMS)
        sizes.append(k)
        hist=[x+y for x,y in zip(hist,count)]
        fixed.update(memoryview(buf).cast("B")[:16*k])
        if not k:continue
        n,out,s=a.finish(lib,buf,k,SPAN)
        leaves.update(memoryview(out).cast("B")[:40*n])
        stats=[x+y for x,y in zip(stats,s)]
        solutions.extend(audit_answers(n,out,buf,k))
    doc=dict(j=j,heads=heads(j),params=list(PARAMS),build=build,span=SPAN,sizes=sizes,
             hist=hist,stats=stats,solutions=solutions,seconds=time.perf_counter()-start,
             digests=[fixed.hexdigest(),leaves.hexdigest()])
    validate(doc,j,build)
    blocks.put_json(path,doc)
    return doc,True

def build_id(path):
    d=Path(__file__).resolve().parent
    files=[path,d/"lanes.c",d/"pair.c",d/"trial.py",d/"survey.py",Path(b.__file__),
           Path(ex.__file__),Path(blocks.__file__)]
    return [blocks.binary_digest(f) for f in files]

def priority():
    if os.name=="nt":
        api=ctypes.windll.kernel32
        api.GetCurrentProcess.restype=ctypes.c_void_p
        api.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_uint32]
        need(api.SetPriorityClass(api.GetCurrentProcess(),0x4000),"below normal priority")
    elif hasattr(os,'nice'):
        os.nice(10)

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("library",type=Path)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--jobs-file",type=Path)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--end",type=int,default=PARTS)
    parser.add_argument("--check",action="store_true")
    p=parser.parse_args()
    priority()
    need(0<=p.start<p.end<=PARTS and 1<=p.jobs<=64,"parameters")
    need(sys.byteorder=="little","byte order")
    need(sorted(h for j in range(PARTS) for h in heads(j))==list(range(1<<(PREFIX-1))),
         "prefix coverage")
    lib=a.library(p.library)
    build=build_id(p.library)
    if not p.check:p.folder.mkdir(parents=True,exist_ok=True)
    stats=[0]*60
    hist=[0]*110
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
                need(0<=jobs<=64,"worker setting")
            if jobs==0:pending=[]
            while pending and len(running)<jobs:
                j=pending.pop()
                f=pool.submit(process,lib,p.folder,j,build,p.check)
                running[f]=j
            if not running:break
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
                if doc["solutions"]:
                    print("WITNESS",j,doc["solutions"])
                    pending=[]
                if len(done)%128==0 or not pending and not running:
                    print("batches",len(done),"fresh",fresh,
                          "wall",round(time.perf_counter()-start,1),
                          "summed seconds",round(seconds,1),
                          "generator",sum(hist[10:]),"inputs",sum(hist[:10]),
                          "visits",sum(stats[1::3]),"leaves",sum(stats[2::3]))
    print("Completed" if len(done)==p.end-p.start else "Partial",len(done),p.start,p.end)
    print("Histogram",hist)
    print("Completions",stats)
    print("Answers",sorted(solutions))

if __name__=="__main__":main()
