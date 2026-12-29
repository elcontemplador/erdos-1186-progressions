"""Partition the three-length enumeration into independently repeatable ranges."""
import argparse
import ctypes
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
from time import perf_counter

from check_cover import U, cover_fn, need

PARTS = 4096
HEADS = 128
WIDTH = 96
CUT = 22
RADIUS = 23
PREFIX = 20
PARAMS = [WIDTH, CUT, RADIUS, PREFIX]
LIMIT = (1 << 64)-1


def roots(part):
    # The affine map is a permutation modulo 2^19 since the multiplier is odd.
    need(0 <= part < PARTS, "batch", part)
    return [((HEADS*part+i)*324173+82357) % (1 << (PREFIX-1)) for i in range(HEADS)]


def checksum(row):
    return sha256(json.dumps(row,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def put_json(dest, row):
    body = {"summary": row, "check": checksum(row)}
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False, mode="w", encoding="ascii") as f:
        json.dump(body,f,sort_keys=True)
    Path(f.name).replace(dest)


def get_json(path):
    doc=json.loads(path.read_bytes())
    need(checksum(doc["summary"])==doc["check"],"damaged file",path)
    return doc["summary"]


def binary_digest(path):
    with path.open("rb") as f:
        return sha256_file(f)


def sha256_file(f):
    h = sha256()
    while data := f.read(4 << 20):
        h.update(data)
    return h.hexdigest()


def valid(row, part):
    need(row["part"]==part and row["params"]==PARAMS and row["roots"]==roots(part),
         "input",part)
    sizes = row["sizes"]
    hist = row["hist"]
    depth = row["depth"]
    need(len(sizes)==HEADS and len(hist)==32 and len(depth)==WIDTH+1, "shape",part)
    need(all(type(v) is int and v>=0 for v in sizes+hist+depth),"counter",part)
    need(sum(sizes)==sum(hist),"record count",part)
    need(not any(hist[8:16]+hist[22:24]+hist[29:]),"impossible count",part)
    need(not any(depth[:PREFIX]) and depth[PREFIX]<=HEADS,"heads",part)
    need(depth[76] < 1<<43,"level 76",part)
    need(all(b<=2*a for a,b in zip(depth[PREFIX:],depth[PREFIX+1:])),"growth",part)
    for skip in [0,2,3]:
        need(sum(hist[skip*8:skip*8+8]) <= depth[WIDTH-skip],"leaves",part)
    need(len(row["digest"])==64,"digest",part)


def load(folder,part,verify=True):
    path = folder / f"{part:04}.json"
    row = get_json(path)
    valid(row,part)
    if verify:
        data=path.with_suffix(".bin")
        need(data.stat().st_size==16*sum(row["sizes"]) and
             binary_digest(data)==row["digest"],"fixed list",part)
    return row


def generate(fn,part,stream):
    sizes = []
    capacity = 1<<16
    data = (U*(capacity*2))()
    totals = [0]*129
    digest = sha256()
    for head in roots(part):
        while True:
            counters = (U*129)()
            size = fn(*PARAMS,head,data,capacity,counters)
            if size != LIMIT:
                break
            capacity *= 2
            need(capacity<=1<<25,"output too large",head)
            data = (U*(capacity*2))()
        need(size<=capacity and size==sum(counters[:32]),"count",head)
        need(counters[32+76]<1<<43,"counter safety",head)
        sizes.append(size)
        totals = [a+b for a,b in zip(totals,counters)]
        raw = memoryview(data).cast("B")[:size*16]
        digest.update(raw)
        if stream is not None:
            need(stream.write(raw)==len(raw),"short write")
    row = dict(part=part,params=PARAMS,roots=roots(part),sizes=sizes,
               hist=totals[:32],depth=totals[32:],digest=digest.hexdigest())
    valid(row,part)
    return row


def compute(fn,folder,part,build):
    path = folder / f"{part:04}.json"
    if path.exists():
        row = load(folder,part)
        need(row["build"]==build,"use a fresh directory for this build",part)
        return row
    t = perf_counter()
    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as out:
        row = generate(fn,part,out)
    Path(out.name).replace(path.with_suffix(".bin"))
    row["build"] = build
    row["seconds"] = perf_counter()-t
    put_json(path,row)
    return row


def build_id(library):
    return [binary_digest(library),binary_digest(Path(__file__).with_name("cover.c")),
            binary_digest(Path(__file__)), binary_digest(Path(__file__).with_name("check_cover.py"))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library",type=Path)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--end",type=int,default=PARTS)
    parser.add_argument("--check",action="store_true",help="read completed batches only")
    opt = parser.parse_args()
    need(0<=opt.start<opt.end<=PARTS and 1<=opt.jobs<=64,"range")
    need(sys.byteorder=="little","write little endian words")
    fn=cover_fn(opt.library)
    build=build_id(opt.library)
    t0=perf_counter()
    folder=opt.folder
    if not opt.check:
        folder.mkdir(parents=True,exist_ok=True)
    schedule=range(opt.start,opt.end)
    need(len(set(h for j in schedule for h in roots(j)))==len(schedule)*HEADS,"partition")
    hist=[0]*32
    depth=[0]*97
    seconds=0
    completed=set()
    with ThreadPoolExecutor(opt.jobs) as pool:
        futures={}
        for j in schedule:
            if opt.check:
                f=pool.submit(load,folder,j)
            else:
                f=pool.submit(compute,fn,folder,j,build)
            futures[f]=j
        for f in as_completed(futures):
            row=f.result()
            j=futures[f]
            need(row["part"]==j and j not in completed,"duplicate batch")
            completed.add(j)
            seconds+=row["seconds"]
            hist=[a+b for a,b in zip(hist,row["hist"])]
            depth=[a+b for a,b in zip(depth,row["depth"])]
            if len(completed)%64==0 or len(completed)==len(schedule):
                print("parts",len(completed),"wall",round(perf_counter()-t0,1),
                      "batch seconds",round(seconds,2),"nodes",sum(depth),
                      "words",sum(hist),flush=True)
    need(completed==set(schedule),"omitted batch")
    print("range",opt.start,opt.end,"hist",hist,"peak",max(depth))
    if len(completed)==PARTS:
        print("Full fixed parity census.")
    else:
        print("Subset only.")


if __name__=="__main__":
    main()
