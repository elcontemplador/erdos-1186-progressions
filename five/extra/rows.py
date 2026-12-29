"""Rebuild the sorted fixed-even list of 192-site answers through cost fifteen.

Each 24-byte record is a 192-bit integer in big-endian order.
Reading the compressed files requires only the Python standard library.
"""
import argparse
from hashlib import sha256
import lzma
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fifteen
from fifteen import need, blocks, PARTS
import readback as rb

HERE=Path(__file__).resolve().parent
DATA=HERE/"roots15.xz"
LOG=HERE/"through15.jsonl.xz"
import json


def pack(row):
    w,x,idx,n,f,q,m,t=rb.decode(row)
    need(n==192 and not (w>>95 or x>>96),"width")
    s=rb.join(n,f,w,x)
    return int(rb.normalized(s,f),2)


def records(doc):
    a=doc["fixed"]
    b=doc["joined"]
    return [b["j"],a["sizes"],a["hist"],a["depth"],a["digest"],b["span"],b["stats"],b["digest"]]


def transcript(path):
    sizes=stats=depth=visits=outputs=0
    peak=0
    rows=[]
    with lzma.open(path,"rb") as f:
        for i,s in enumerate(f):
            r=json.loads(s)
            j,c,h,d,x,w,t,y=r
            need(i==j and 0<=j<2*PARTS,"order")
            k=j%PARTS
            a=dict(part=k,params=blocks.PARAMS,roots=blocks.roots(k),sizes=c,hist=h,depth=d,digest=x)
            b=dict(j=j,span=w,source=x,stats=t,digest=y)
            fifteen.validate(a,b,j)
            need(sum(t[2::3])<=1<<25,"leaf bound")
            peak=max(peak,sum(t[2::3]))
            sizes+=sum(c)
            stats+=sum(t[::3])
            depth+=sum(d)
            visits+=sum(t[1::3])
            outputs+=sum(t[2::3])
            rows.append(r)
    need(len(rows)==2*PARTS and outputs==10_113_328,"incomplete transcript")
    print("Batches, generated, generation nodes",len(rows),sizes,depth)
    print("Placements, nodes, answers, peak",stats,visits,outputs,peak)
    return rows


def collect(folder):
    a=set()
    builds=set()
    repeats=set()
    rows=[]
    t0=time.perf_counter()
    for j in range(2*PARTS):
        doc,raw=fifteen.read(folder,j)
        builds.add((tuple(doc["build"]),doc["joined"]["span"]))
        rows.append(records(doc))
        for row in rb.RECORD.iter_unpack(raw):
            value=pack(row)
            if value in a:
                fixed=format(value,"0192b")[::2]
                need(fixed==fixed[::-1] and value not in repeats,"unexpected duplicate",j)
                repeats.add(value)
            a.add(value)
        if (j+1)%1024==0:
            print("Read",j+1,"distinct",len(a),"seconds",round(time.perf_counter()-t0,1),flush=True)
    need(len(builds)==1,"changing code")
    need(len(repeats)==199 and len(a)==10_113_129,"counts",len(a),len(repeats))
    print("Repeated records, fixed subsequence palindromic",len(repeats))
    return rows,sorted(a)


def process(folder,dest):
    rows,words=collect(folder)
    if dest is not None:
        full=dest/DATA.name
        log=dest/LOG.name
        with lzma.open(log,"xb",preset=5) as f:
            for r in rows:
                f.write(json.dumps(r,separators=(",",":")).encode("ascii")+b"\n")
        with lzma.open(full,"xb",preset=4) as f:
            for j in range(0,len(words),8192):
                f.write(b"".join(w.to_bytes(24,"big")for w in words[j:j+8192]))
    else:
        full,log=DATA,LOG
    need(rows==transcript(log),"transcript mismatch")
    h=sha256()
    with lzma.open(full,"rb") as f:
        for j in range(0,len(words),8192):
            b=b"".join(w.to_bytes(24,"big")for w in words[j:j+8192])
            need(f.read(len(b))==b,"word list",j)
            h.update(b)
        need(not f.read(1),"extra data")
    print("Word-for-word comparison passed",len(words),h.hexdigest(),full.stat().st_size)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",nargs="?",type=Path)
    p.add_argument("--save",type=Path)
    args=p.parse_args()
    if args.folder:
        process(args.folder,args.save)
    else:
        need(args.save is None,"missing input")
        transcript(LOG)
        print("Transcript only. Run with the directory of regenerated batches to compare.")
