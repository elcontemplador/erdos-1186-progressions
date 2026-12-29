"""Run all the fast controls against a shared library built from both C files."""
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_cover
import check_merge
import check_pair
import readback
from check_cover import need
from check_merge import string, count


def controls():
    check_cover.controls(sys.argv[1])
    check_merge.main()
    check_pair.main()
    rng=random.Random(118600)
    tested=0
    for n in (186,187,188,189,190,191,192,193,194,195):
        for t in (0,(1<<n)-1,*[rng.getrandbits(n) for _ in range(24)]):
            s=string(t,n)
            q,r,m,b=count(s,0)
            need(readback.recount(s)==(q,r,m,b),"whole-word counts",s)
            cost=q+r+m
            for cap in (cost,cost+1,cost+10):
                out=readback.extend({int(s,2):cost},n,cap)
                want={}
                for x in ("0","1"):
                    k=sum(count(s+x,0)[:3])
                    if k<=cap:
                        want[int(s+x,2)]=k
                need(out==want,"extensions",s,cap)
            tested+=1
    print("whole-word counts and extensions",tested)


if __name__=="__main__":
    controls()
