"""Bind the free class to each of the saved parity representatives."""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
from time import perf_counter, sleep

import blocks
from check_merge import U, LIMIT, library, need

STRIDE=5
CASES=8


def placements(h):
    a=sum(h[24:28])
    b=sum(h[16:20])
    c=sum(h[16:22])
    d=sum(h[:8])
    return [a,a,b,sum(h[24:29]),c,c,d,d]


def validate(row,base,part):
    need(row["part"]==part and row["source"]==base["digest"],"input",part)
    need(row["span"] in range(1,97),"order",part)
    stats=row["stats"]
    need(len(stats)==3*CASES and all(type(x) is int and x>=0 for x in stats),
         "totals",part)
    need(stats[::3]==placements(base["hist"]),"placement mismatch",part)
    need(all(a<=b for a,b in zip(stats[::3],stats[1::3])),"visits",part)
    need(len(row["digest"])==64,"digest")


def load(folder,part,base,verify=True):
    path=folder/f"{part:04}.json"
    row=blocks.get_json(path)
    validate(row,base,part)
    if verify:
        dest=path.with_suffix(".bin")
        need(dest.stat().st_size==8*STRIDE*sum(row["stats"][2::3]) and
             blocks.binary_digest(dest)==row["digest"],"completions",part)
    return row


def compute(fn,source,folder,part,span,build,check):
    path=folder/f"{part:04}.json"
    base=blocks.load(source,part,verify=check or path.exists())
    if check or path.exists():
        row=load(folder,part,base)
        if not check:
            need(row["build"]==build and row["span"]==span,"use a fresh directory",part)
        return row
    t=perf_counter()
    raw=(source/f"{part:04}.bin").read_bytes()
    n=sum(base["sizes"])
    need(len(raw)==16*n and sha256(raw).hexdigest()==base["digest"],"fixed data",part)
    data=(U*(2*n)).from_buffer_copy(raw)
    del raw
    capacity=1<<16
    while True:
        stats=(U*(3*CASES))()
        buf=(U*(STRIDE*capacity))()
        size=fn(data,n,buf,capacity,stats,span)
        if size!=LIMIT:
            break
        capacity*=2
        need(capacity<=1<<25,"output too large",part)
    need(size<=capacity and size==sum(stats[2::3]),"invalid batch or count",part,size)
    binary=memoryview(buf).cast("B")[:8*STRIDE*size]
    row=dict(part=part,source=base["digest"],span=span,stats=stats[:],
             digest=sha256(binary).hexdigest(),build=build,seconds=perf_counter()-t)
    validate(row,base,part)
    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as out:
        need(out.write(binary)==len(binary),"short write",part)
    Path(out.name).replace(path.with_suffix(".bin"))
    blocks.put_json(path,row)
    return row


def build_id(path):
    names=["merge.c","check_merge.py","pair.py","blocks.py","check_cover.py"]
    return [blocks.binary_digest(path),*[blocks.binary_digest(Path(__file__).with_name(k))
                                       for k in names]]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library",type=Path)
    parser.add_argument("source",type=Path)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--jobs-file",type=Path,
                        help="optional text file giving the concurrency limit")
    parser.add_argument("--span",type=int,default=3)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--end",type=int,default=blocks.PARTS)
    parser.add_argument("--follow",action="store_true",help="wait for missing inputs")
    parser.add_argument("--check",action="store_true",help="recheck existing files")
    opt=parser.parse_args()
    need(0<=opt.start<opt.end<=blocks.PARTS and 1<=opt.jobs<=64,"range")
    need(1<=opt.span<=96 and sys.byteorder=="little","order or byte order")
    need(opt.source.resolve()!=opt.folder.resolve(),"distinct directories")
    lib=library(opt.library)
    build=build_id(opt.library)
    if not opt.check:
        opt.folder.mkdir(parents=True,exist_ok=True)
    t0=perf_counter()
    requested=set(range(opt.start,opt.end))
    pending=requested.copy()
    completed=set()
    totals=[0]*(3*CASES)
    seconds=0
    with ThreadPoolExecutor(max_workers=64) as pool:
        futures={}
        queue=[]
        while futures or pending:
            jobs=opt.jobs
            if opt.jobs_file and opt.jobs_file.is_file():
                jobs=int(opt.jobs_file.read_text(encoding="ascii").strip())
                need(1<=jobs<=64,"worker count")
            if len(futures)<jobs and pending and not queue:
                # The .json file is installed atomically after its data.
                if opt.follow:
                    ready=[j for j in pending if (opt.source/f"{j:04}.json").exists()]
                else:
                    ready=list(pending)
                # Dispatch the larger inputs first.
                queue=sorted(ready,key=lambda j:(opt.source/f"{j:04}.bin").stat().st_size)
            while queue and len(futures)<jobs:
                j=queue.pop()
                pending.remove(j)
                future=pool.submit(compute,lib.complete,opt.source,opt.folder,
                                   j,opt.span,build,opt.check)
                futures[future]=j
            if not futures:
                need(opt.follow and pending,"scheduler")
                sleep(3)
                continue
            done,_=wait(futures,return_when=FIRST_COMPLETED)
            for future in done:
                j=futures.pop(future)
                row=future.result()
                need(j==row["part"] and j not in completed,"duplicate batch",j)
                completed.add(j)
                seconds+=row["seconds"]
                totals=[a+b for a,b in zip(totals,row["stats"])]
                if len(completed)%64==0 or len(completed)==len(requested):
                    print("parts",len(completed),"wall",round(perf_counter()-t0,1),
                          "batch seconds",round(seconds,2),"nodes",sum(totals[1::3]),
                          "words",sum(totals[2::3]),flush=True)
    need(completed==requested,"omitted batch")
    print("range",opt.start,opt.end,"placements",totals[::3],
          "non-leaf visits",totals[1::3],"outputs",totals[2::3])
    print("Full completion." if len(completed)==blocks.PARTS else "Subset only.")


if __name__=="__main__":
    main()
