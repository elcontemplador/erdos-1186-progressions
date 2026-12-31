"""Tamper checks and optional fresh replay of one batch of the vector run."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
import records as r

DEMO = 147


def sample(archive, j):
    with lzma.open(archive, "rb") as f:
        for i in range(j+1):
            row = json.loads(f.readline())
    r.validate(row,j)
    return row


def broken(row):
    x = deepcopy(row)
    x[0] += 1
    yield x
    for target, position, change in (
             (1,0,-1), (2,29,1), (2,30,-1), (2,34,-1), (2,86,1 << 41),
             (2,9,1), (3,0,1), (3,1,1), (3,2,1), (3,59,1)):
        x = deepcopy(row)
        x[target][position] += change
        yield x
    for index,key in ((0,"broken"),(0,r.EMPTY),(1,"0"*64)):
        x = deepcopy(row)
        x[4][index] = key
        yield x
    yield [row[0], [0]*32, [0]*110, [0]*60, [r.EMPTY,r.EMPTY]]
    x = deepcopy(row)
    x[2][58] = 2*x[2][57]+1
    yield x


def tamper(row):
    n = 0
    for x in broken(row):
        try:
            r.validate(x,DEMO)
        except (ValueError,ArithmeticError):
            n += 1
        else:
            raise ArithmeticError(("accepted change",n+1))
    print("Invalid records rejected",n)
    return n


def replay(row, dll):
    import survey as s
    s.priority()
    lib = s.a.library(dll)
    build = s.build_id(dll)
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        d, fresh = s.process(lib, folder, DEMO, build, False)
        r.require(fresh and r.full(folder,DEMO,set()) == row, "different replay")
        p = folder / f"{DEMO:05}.json"
        for k in ("heads","params","span","build","solutions","checksum"):
            x = deepcopy(d)
            if k in ("heads","params"):
                x[k][0] ^= 1
            elif k == "span":
                x[k] += 1
            elif k == "build":
                x[k][1] = "wrong"
            elif k == "solutions":
                x[k].append("0"*198)
            digest = sha256(r.canon(x)).hexdigest() if k != "checksum" else r.EMPTY
            p.write_bytes(r.canon({"summary":x,"check":digest}))
            try:
                r.full(folder,DEMO,set())
            except ValueError:
                continue
            raise ArithmeticError(("accepted changed input",k))
    print("Replayed vector batch",DEMO,"and rejected six modified run files")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--vector",type=Path)
    p.add_argument("--archive",type=Path,default=r.ARCHIVE)
    opt = p.parse_args()
    row = sample(opt.archive,DEMO)
    r.require(tamper(row)==16,"tamper count")
    if opt.vector:
        replay(row,opt.vector)
