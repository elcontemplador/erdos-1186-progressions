"""Record the deterministic part of the two-pass run, independent of timings."""
import argparse
import json
import lzma
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blocks
import pair
from check_cover import need

HERE=Path(__file__).resolve().parent
RECORD=HERE/"batches.jsonl.xz"


def summary(a,b):
    j=a["part"]
    need(b["span"]==3,"different order",j)
    blocks.valid(a,j)
    pair.validate(b,a,j)
    return [j,a["sizes"],a["hist"],a["depth"],a["digest"],b["stats"],b["digest"]]


def parse(line,j):
    k,counts,h,d,x,stats,y=json.loads(line)
    need(j==k,"batch order",j,k)
    a=dict(part=j,params=blocks.PARAMS,roots=blocks.roots(j),sizes=counts,hist=h,depth=d,digest=x)
    b=dict(part=j,span=3,stats=stats,source=x,digest=y)
    return summary(a,b)


def reference(path=RECORD):
    with lzma.open(path,"rb") as f:
        rows=[parse(line,j) for j,line in enumerate(f)]
    need(len(rows)==blocks.PARTS,"reference length")
    return rows


def totals(rows):
    for k,name in ((1,"heads"),(2,"hist"),(3,"depth"),(5,"stats")):
        v=list(map(sum,zip(*(r[k] for r in rows))))
        if k==1:
            print("fixed words",sum(v),"largest batch",max(sum(r[k]) for r in rows),
                  "largest prefix",max(max(r[k]) for r in rows))
        elif k==3:
            print("generation nodes",sum(v),"peak",max(v),
                  "largest batch at 76",max(r[k][76] for r in rows))
        elif k==5:
            print("placements",v[::3],"total",sum(v[::3]))
            print("completion nodes",v[1::3],"total",sum(v[1::3]))
            print("outputs",v[2::3],"total",sum(v[2::3]))
        else:
            print(name,v)


def save(fixed,joined,path):
    need(not path.exists(),"choose a new path")
    data=[]
    builds=set()
    seconds=[0.,0.]
    for j in range(blocks.PARTS):
        a=blocks.load(fixed,j)
        b=pair.load(joined,j,a)
        builds.add((tuple(a["build"]),tuple(b["build"])))
        seconds[0]+=a["seconds"]
        seconds[1]+=b["seconds"]
        data.append(summary(a,b))
        if (j+1)%512==0:
            print("validated batches",j+1,flush=True)
    need(len(builds)==1,"mixed builds")
    with lzma.open(path,"xt",encoding="ascii",newline="\n",preset=6) as out:
        for record in data:
            out.write(json.dumps(record,separators=(",",":"))+"\n")
    need(reference(path)==data,"write mismatch")
    print("summed batch seconds",seconds,"reference SHA256",blocks.binary_digest(path))
    totals(data)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--make",nargs=3,metavar=("FIXED","JOINED","DEST"),type=Path)
    opt=p.parse_args()
    if opt.make:
        save(*opt.make)
    else:
        totals(reference())
        print("Read the record only. No search performed.")
