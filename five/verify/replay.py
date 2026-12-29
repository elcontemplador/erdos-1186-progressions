"""Repeat any range of the new searches. Keep just the leaves and counters."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import tempfile
from time import perf_counter

sys.path.insert(0,str(Path(__file__).resolve().parent))
import blocks
import check_merge
import manifest
import pair
import readback
from check_cover import U, cover_fn, need


def complete(lib,a,view):
    n=sum(a["sizes"])
    need(view.nbytes==16*n and sha256(view).hexdigest()==a["digest"],"input data")
    data=(U*(2*n)).from_buffer(view)
    size=65536
    while True:
        stats=(U*24)()
        dest=(U*(5*size))()
        count=lib.complete(data,n,dest,size,stats,3)
        if count!=blocks.LIMIT:
            break
        size*=2
        need(size<=1<<25,"capacity")
    need(count<=size and count==sum(stats[2::3]),"completion result",count)
    raw=memoryview(dest).cast("B")[:40*count]
    row=dict(part=a["part"],span=3,stats=stats[:],source=a["digest"],
             digest=sha256(raw).hexdigest())
    pair.validate(row,a,a["part"])
    return row,raw


def load(folder,part,build):
    path=folder/f"{part:04}.json"
    doc=blocks.get_json(path)
    need(doc["build"]==build,"use a fresh directory for this build",part)
    a,b=doc["fixed"],doc["joined"]
    need(a["part"]==part,"wrong part")
    row=manifest.summary(a,b)
    raw=path.with_suffix(".bin").read_bytes()
    need(len(raw)==sum(b["stats"][2::3])*40 and sha256(raw).hexdigest()==b["digest"],
         "corrupt output",part)
    return row,a,b,raw


def run(fn,lib,folder,part,build):
    path=folder/f"{part:04}.json"
    if path.exists():
        return load(folder,part,build)[0],False
    fixed=BytesIO()
    a=blocks.generate(fn,part,fixed)
    view=fixed.getbuffer()
    b,raw=complete(lib,a,view)
    # Check every reported input index against the actual array before freeing it.
    for record in readback.RECORD.iter_unpack(raw):
        w,x,idx,n,f,q,m,t=check_merge.decode(record)
        need(n>=188 and n in readback.G and idx<sum(a["hist"]),"unexpected result",part,record)
        lo,hi=readback.FIXED.unpack_from(view,16*idx)
        need(lo+((hi&0xffffffff)<<64)==w and hi>>32==((n+1-f)//2)+(q<<8),"record",part)
    doc=dict(fixed=a,joined=b,build=build)
    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as out:
        need(out.write(raw)==len(raw),"short write")
    Path(out.name).replace(path.with_suffix(".bin"))
    blocks.put_json(path,doc)
    return manifest.summary(a,b),True


def read(folder,build,part):
    row,a,b,raw=load(folder,part,build)
    yield from readback.inspect(part,a,b,raw)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("library",type=Path)
    p.add_argument("folder",type=Path,help="new for a fresh run, same to resume")
    p.add_argument("--jobs",type=int,default=4)
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--end",type=int,default=blocks.PARTS)
    p.add_argument("--no-manifest",action="store_true",help="skip comparison of counters")
    args=p.parse_args()
    need(sys.byteorder=="little" and 1<=args.jobs<=64,"platform or jobs")
    need(0<=args.start<args.end<=blocks.PARTS,"range")
    need(len({x for j in range(blocks.PARTS) for x in blocks.roots(j)})==
         1<<(blocks.PREFIX-1),"coverage")
    fn=cover_fn(args.library)
    lib=check_merge.library(args.library)
    build=blocks.build_id(args.library)+pair.build_id(args.library)+[
        blocks.binary_digest(Path(__file__).with_name(k))
        for k in ("replay.py","manifest.py","readback.py")]
    folder=args.folder
    folder.mkdir(parents=True,exist_ok=True)
    t0=perf_counter()
    parts=range(args.start,args.end)
    finished={}
    fresh=0
    with ThreadPoolExecutor(args.jobs) as pool:
        pending={pool.submit(run,fn,lib,folder,j,build):j for j in parts}
        for f in as_completed(pending):
            row,new=f.result()
            j=pending[f]
            need(row[0]==j and j not in finished,"batch mismatch")
            fresh+=new
            finished[j]=row
            if len(finished)%32==0 or len(finished)==len(parts):
                print("batches",len(finished),"fresh",fresh,"seconds",
                      round(perf_counter()-t0,1),flush=True)
    need(set(finished)==set(parts),"missing batch")
    rows=[finished[j] for j in parts]
    manifest.totals(rows)
    if not args.no_manifest:
        reference=manifest.reference()
        for row in rows:
            need(row==reference[row[0]],"differs from archived run",row[0])
        print("All requested counters and digests agree with the archived run.",flush=True)
    seen=readback.collect(folder,build,parts,reader=read)
    if len(parts)==blocks.PARTS:
        readback.conclusions(seen)
        print("All 4096 batches covered. Exact comparison and extensions passed.")
    else:
        print("Range",args.start,args.end,"only. No completeness conclusion.")
    print("Elapsed seconds",round(perf_counter()-t0,1))


if __name__=="__main__":
    main()
