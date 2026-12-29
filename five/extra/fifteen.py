"""Census of 192-site words through truncated cost 15. Two disjoint fixed lists."""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import tempfile
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_plus
from check_plus import blocks, U, need
import pair
from check_cover import cover_fn

PARTS=blocks.PARTS


def validate(a,b,j):
    part=j%PARTS
    blocks.valid(a,part)
    need(b["j"]==j and b["source"]==a["digest"],"input",j)
    need(b["span"] in range(1,97) and len(b["digest"])==64,"order or output",j)
    if j>=PARTS:
        need(a["hist"][7]==sum(a["hist"]),"special input",j)
    v=b["stats"]
    need(len(v)==48 and all(type(x) is int and x>=0 for x in v),"counts",j)
    need(v[::3]==[h for h in a["hist"][:8] for f in (0,1)],"placements",j)
    need(all(x<=y for x,y in zip(v[::3],v[1::3])),"visits",j)


def read(folder,j,build=None,span=None):
    path=folder/f"{j:04}.json"
    doc=blocks.get_json(path)
    a=doc["fixed"]
    b=doc["joined"]
    validate(a,b,j)
    if build is not None:
        need(build==doc["build"] and span==b["span"],"incompatible resume",j)
    raw=path.with_suffix(".bin").read_bytes()
    need(len(raw)==40*sum(b["stats"][2::3]) and sha256(raw).hexdigest()==b["digest"],
         "file contents",j)
    return doc,raw


def base_inputs(lib,fn,j,source):
    part=j%PARTS
    if j<PARTS and source is not None:
        a=blocks.load(source,part,verify=False)
        buf=bytearray((source/f"{part:04}.bin").read_bytes())
        return a,memoryview(buf)
    stream=BytesIO()
    a=blocks.generate(fn if j<PARTS else lib.special,part,stream)
    return a,stream.getbuffer()


def search(lib,j,a,buf,span):
    n=sum(a["hist"])
    need(buf.nbytes==16*n and sha256(buf).hexdigest()==a["digest"],"fixed data",j)
    data=(U*(2*n)).from_buffer(buf)
    cap=65536
    while True:
        stats=(U*48)()
        dest=(U*(5*cap))()
        count=lib.fifteen(data,n,dest,cap,stats,span,int(j>=PARTS))
        if count!=blocks.LIMIT:
            break
        cap*=2
        need(cap<=1<<25,"output too large",j)
    need(count<=cap and count==sum(stats[2::3]),"bad records or placement count",j,count)
    raw=memoryview(dest).cast("B")[:40*count]
    b=dict(j=j,span=span,stats=stats[:],source=a["digest"],digest=sha256(raw).hexdigest())
    validate(a,b,j)
    return b,raw


def compute(lib,fn,j,source,folder,build,span,check):
    path=folder/f"{j:04}.json"
    if check or path.exists():
        return read(folder,j,build,span)[0],False
    t=perf_counter()
    a,buf=base_inputs(lib,fn,j,source)
    dt=perf_counter()-t
    b,raw=search(lib,j,a,buf,span)
    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as out:
        need(out.write(raw)==len(raw),"short write",j)
    Path(out.name).replace(path.with_suffix(".bin"))
    doc=dict(fixed=a,joined=b,build=build,seconds=perf_counter()-t,fixed_seconds=dt)
    blocks.put_json(path,doc)
    return doc,True


def build_id(path):
    return blocks.build_id(path)+pair.build_id(path)+[
        blocks.binary_digest(Path(__file__).with_name(k))
        for k in ("plus.c","check_plus.py","fifteen.py")]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("library",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--source",type=Path,help="reuse fixed records produced by blocks.py")
    p.add_argument("--jobs",type=int,default=4)
    p.add_argument("--jobs-file",type=Path)
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--end",type=int,default=2*PARTS)
    p.add_argument("--span",type=int,default=4)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    need(0<=args.start<args.end<=2*PARTS and 1<=args.span<=96,"range or order")
    need(1<=args.jobs<=64 and sys.byteorder=="little","platform or jobs")
    need(args.source is None or args.source.resolve()!=args.folder.resolve(),"separate data")
    need(len({x for j in range(PARTS) for x in blocks.roots(j)})==1<<(blocks.PREFIX-1),
         "partition")
    lib=check_plus.methods(args.library)
    fn=cover_fn(args.library)
    build=build_id(args.library)
    if not args.check:
        args.folder.mkdir(parents=True,exist_ok=True)
    t0=perf_counter()
    todo=list(range(args.start,args.end))
    if args.source is not None and not args.check:
        def size(j):
            if j>=PARTS:
                return -1
            return (args.source/f"{j:04}.bin").stat().st_size
        todo.sort(key=size)
    else:
        todo.reverse()
    done=set()
    stats=[0]*48
    fresh=0
    seconds=0.
    fixed_nodes=0
    with ThreadPoolExecutor(max_workers=64) as pool:
        running={}
        while todo or running:
            jobs=args.jobs
            if args.jobs_file and args.jobs_file.is_file():
                jobs=int(args.jobs_file.read_text(encoding="ascii").strip())
                need(1<=jobs<=64,"worker setting")
            while todo and len(running)<jobs:
                j=todo.pop()
                f=pool.submit(compute,lib,fn,j,args.source,args.folder,build,args.span,args.check)
                running[f]=j
            finished,_=wait(running,return_when=FIRST_COMPLETED)
            for f in finished:
                j=running.pop(f)
                doc,new=f.result()
                b=doc["joined"]
                need(j==b["j"] and j not in done,"wrong batch")
                done.add(j)
                fresh+=new
                seconds+=doc["seconds"]
                fixed_nodes+=sum(doc["fixed"]["depth"])
                stats=[x+y for x,y in zip(stats,b["stats"])]
                if len(done)%64==0 or len(done)==args.end-args.start:
                    print("batches",len(done),"fresh",fresh,"wall",round(perf_counter()-t0,1),
                          "summed seconds",round(seconds,1),"generation including reused",fixed_nodes,
                          "visits",sum(stats[1::3]),"words",sum(stats[2::3]),flush=True)
    need(done==set(range(args.start,args.end)),"omission")
    print("range",args.start,args.end,"placements",stats[::3],"visits",stats[1::3],
          "outputs",stats[2::3])
    print("Both layers complete." if len(done)==2*PARTS else "Partial range only.")


if __name__=="__main__":
    main()
