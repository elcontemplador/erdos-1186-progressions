"""Exercise every five-term hit that uses the second parity, in both colours.

The hit count is read only at the stage of its last free site. The pending
test is read at that site's bit. The other colour may have unrelated hits.
The four one-site changes test that every other input matters. These probes
are structural tests, not a certificate of the search tree.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial

N, R, SPAN = 198, 99, 4
MASK = (1 << R)-1


def order():
    left, right = 49, 48
    for i in range(R):
        if not left or (right < R-1 and i % 8 < 4):
            right += 1
            yield right
        else:
            left -= 1
            yield left


def check(lib, f):
    raw = (trial.U*(7*R))()
    calls = 0

    def trace(x,y):
        nonlocal calls
        calls += 1
        trial.need(lib.trace_line(N, f, SPAN, *trial.b.limbs(x),
                                  *trial.b.limbs(y), raw) == R, "trace")

    seq = list(order())
    trial.need(sorted(seq) == list(range(R)), "placement order")
    rank = {2*j+1-f:k for k,j in enumerate(seq)}
    expected = [[0,0] for _ in seq]
    total = checks = windows = 0
    for d in range(1,50):
        for start in range(N-4*d):
            line = tuple(start+d*j for j in range(5))
            free = sorted((i for i in line if i in rank), key=rank.get)
            if not free:
                continue
            total += 1
            mixed = len(free) != 5
            last = free[-1]
            k = rank[last]
            a = rank[free[-2]]
            j = last//2
            expected[k][int(not mixed)] += 1
            for v in (0,1):
                # Give the tested colour only to this line, then corrupt it.
                base = 0 if v else MASK
                buf = [base,base]
                for i in line:
                    buf[i%2] ^= 1 << (i//2)
                for bad in (-1, *(i for i in line if i != last)):
                    if bad >= 0:
                        buf[bad%2] ^= 1 << (bad//2)
                    trace(buf[f],buf[1-f])
                    if bad >= 0:
                        buf[bad%2] ^= 1 << (bad//2)
                    got = (raw[7*k+1], raw[7*k+2])
                    want = (int(mixed and bad < 0), int(not mixed and bad < 0))
                    trial.need(got == want, "hit",f,line,v,bad,k,got,want)
                    offset = 3+2*v+j//64
                    bit = 1 << (j%64)
                    # No other set of four tested-colour sites can force last.
                    for t in range(k):
                        trial.need(bool(raw[7*t+offset] & bit) ==
                                   (mixed and bad < 0 and a <= t),
                                   "obligation",f,line,v,bad,t,k)
                        checks += 1
                    if mixed and bad < 0:
                        windows += k-a
    for value in (0,MASK):
        trace(value,value)
        trial.need(raw[::7] == seq, "insertions",f)
        for k,r in enumerate(expected):
            trial.need(raw[7*k+1:7*k+3] == r, "constant word",f,k)
    print("Placement",f,"lines",total,"mixed",sum(z[0] for z in expected),
          "traces",calls,"pending checks",checks,"required bits",windows)
    return total, sum(z[0] for z in expected)


if __name__ == "__main__":
    dll = trial.library(sys.argv[1])
    for f in (0,1):
        total, odd = check(dll,f)
        trial.need((total,odd) == (3626,2450), "independent totals",total,odd)
