"""Read the execution records. These checks do not prove search completeness.

Without --write, compare local full reruns with the included xz files.
With --write, copy a completed run to a fresh compressed file instead.
"""
import argparse
from contextlib import ExitStack
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import guard
import rows
import width196 as w
from width196 import outer, blocks, need


FILES = {"end": "end17.jsonl.xz", "border": "border16.jsonl.xz", "rim": "rim17.jsonl.xz"}
FIELDS = {
    "end": ("j","span","fixed","stats","answers","hist","short","raw","n","words"),
    "border": ("j","span","sizes","hist","stats","digests","solutions"),
    "rim": ("j","span","fixed","sizes","stats","answers","raw","n","words")
}


def row(mode, folder, j, versions):
    doc = blocks.get_json(folder/f"{j:04}.json")
    build, span = doc["build"], doc["span"]
    need(build and span == (3 if mode=="border" else 4), "build or span", j)
    versions.add(tuple(build))
    data = [doc[k] for k in FIELDS[mode]]
    if mode == "border":
        outer.validate(doc,j,span,build)
        guard.level(doc["hist"])
    else:
        source, raw = w.read(folder,j,mode,span,build)
        need(source==doc, "changed input", j)
        data.append(raw.hex())
    return json.dumps(data,separators=(",",":")).encode("ascii")+b"\n"


def consistent(obj, mode, j):
    def digest(value, number):
        need(type(value)is str and len(value)==64 and all(d in "0123456789abcdef" for d in value),
             "digest syntax", mode, j)
        need((value==sha256(b"").hexdigest())==(number==0), "digest and count", mode, j)
    stats = obj["stats"]
    fixed = sum(stats[::3])//2
    answers = sum(stats[2::3])
    need(type(obj["j"]) is int and type(obj["span"]) is int, "integer labels")
    if mode!="end":
        need(all(type(v)is int and v>=0 for v in obj["sizes"]), "sizes", mode, j)
    if mode=="border":
        x,y = obj["digests"]
    else:
        x,y = obj["fixed"],obj["answers"]
        need(all(type(obj[k]) is int and obj[k]>=0 for k in ("raw","n")),
             "terminal counts", mode, j)
        need((obj["raw"]==0)==(obj["n"]==0), "empty deduplicated batch", mode, j)
        digest(obj["words"],obj["n"])
        if mode=="end":
            digest(obj["short"],sum(obj["hist"][:16]))
    digest(x,fixed)
    digest(y,answers)


def dominates(new, old, mode, j):
    need(new[::3]==old[::3] and all(x>=y for x,y in zip(new[2::3],old[2::3],strict=True)),
         "output counts by fixed cost and placement", mode, j)


def read(mode, stream):
    for j in range(w.COUNT):
        line = stream.readline()
        need(line, "missing record", mode, j)
        data = json.loads(line)
        raw = bytes.fromhex(data.pop()) if mode != "border" else b""
        obj = dict(zip(FIELDS[mode],data,strict=True))
        need(obj["j"]==j and obj["span"]==(3 if mode=="border" else 4),
             "unexpected order or span", mode, j)
        if mode == "border":
            obj.update(heads=outer.heads(j), base=list(outer.BASE), build=[])
            outer.validate(obj,j,3,[])
            guard.level(obj["hist"])
        else:
            obj.update(mode=mode,build=[])
            w.check_batch(obj,j,mode,4,[])
            need(len(raw)==25*obj["n"] and sha256(raw).hexdigest()==obj["words"],
                 "word data", mode, j)
            if mode=="end":
                need(all(type(v)is int and v>=0 for v in obj["hist"]), "bad histogram")
        consistent(obj,mode,j)
        yield obj, raw
    need(not stream.read(1), "trailing record", mode)


def full(mode, folder, destination=None):
    path = HERE/FILES[mode] if destination is None else destination
    need(path.is_file() if destination is None else folder is not None, "file or run")
    versions = set()
    with ExitStack() as stack:
        if destination is not None:
            fh = stack.enter_context(lzma.open(path,"xb",preset=3))
        else:
            fh = stack.enter_context(lzma.open(path,"rb"))
        digest = sha256()
        for j in range(w.COUNT):
            src = row(mode,folder,j,versions) if folder is not None else None
            if destination is None:
                line = fh.readline()
                need(line and (src is None or line==src), "batch mismatch", mode, j)
            else:
                line = src
                need(fh.write(line)==len(line), "write")
            digest.update(line)
        if destination is None:
            need(not fh.read(1), "extra records")
    need(len(versions)==int(folder is not None), "mixed builds")
    print(mode, "uncompressed SHA-256", digest.hexdigest(), flush=True)


def audit(mode, directory=HERE):
    """Check links to the lower-budget run and collect the actual words."""
    lower = rows.transcript(HERE/rows.LOG) if mode=="end" else None
    with ExitStack() as stack:
        def data(kind):
            fh = stack.enter_context(lzma.open(directory/FILES[kind],"rb"))
            return read(kind,fh)
        if mode=="rim":
            left = data("border")
        words, heads = set(), set()
        fixed = visited = inner = raw_count = kept = peak = 0
        label = sha256()
        for j,(d,raw) in enumerate(data(mode)):
            s = d["stats"]
            fixed += sum(s[::3])
            visited += sum(s[1::3])
            inner += sum(s[2::3])
            if mode=="border":
                heads.update(d["heads"])
                peak = max(peak,guard.level(d["hist"]))
                guard.prefixes(d)
                need(not d["solutions"], "nonempty cost-16 rim", j)
                label.update(bytes.fromhex(d["digests"][0]))
                continue
            if mode=="end":
                v = lower[j]
                need(d["fixed"]==v[4] and d["short"]==v[7] and d["span"]==v[5],
                     "different cost-15 search", j)
                dominates(s,v[6],mode,j)
                need(sum(d["hist"][:16])==sum(v[6][2::3]),
                     "cost-15 totals", j)
            else:
                other,_ = next(left)
                dominates(s,other["stats"],mode,j)
                need(other["digests"][0]==d["fixed"] and other["sizes"]==d["sizes"], "rim inputs", j)
            raw_count += d["raw"]
            kept += d["n"]
            previous = -1
            for i in range(0,len(raw),25):
                value = int.from_bytes(raw[i:i+25],"big")
                need(previous<value<1<<196, "bad reading", mode, j)
                words.add(value)
                previous = value
            label.update(j.to_bytes(2,"big"))
            for k in ("fixed","answers","words"):
                label.update(bytes.fromhex(d[k]))
        if mode=="border":
            need(heads==set(range(1<<19)), "missing prefix")
            print("Largest level 76", peak)
        if mode=="rim":
            need(next(left,None) is None, "border length")
    print(mode, "placements, visits, interiors, raw and saved",fixed,visited,inner,raw_count,kept)
    print(mode, "label", label.hexdigest(),flush=True)
    return words


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case",choices=FILES)
    p.add_argument("run",type=Path,nargs="?")
    p.add_argument("--write",type=Path)
    opt = p.parse_args()
    full(opt.case,opt.run,opt.write)
    if opt.write is None:
        audit(opt.case)
