"""Second check for the published threshold. Uses no project Python modules.
Run with the standard library, e.g. python -I -B independent.py.
The eight finite inequalities in PACKING.md are the hypotheses.
"""
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import accumulate
from math import gcd, isqrt, lcm, prod
from pathlib import Path
from time import perf_counter

if not __debug__:
    raise RuntimeError("Run without -O")

ROOT = Path(__file__).resolve().parent.parent
W, S, N, X = 10**8, 10**22, 4_000_000_000, 22_000_000
INPUTS = {"186":8, "187":9, "188":10, "190":11, "192":12,
          "194":14, "188B":12, "192B":15}
PRIMES = tuple(p for p in range(2, 46) if all(p % k for k in range(2, p)))
WHEEL = prod(PRIMES)
MU = prod(Fraction(p-1,p) for p in PRIMES)
timer = perf_counter()


def report(*args):
    print(round(perf_counter()-timer,2), *args, flush=True)


@cache
def phase(w, m, e):
    r = w-4
    assert 1 <= m and 1 <= e and m*e <= r
    mask = [0]*r
    for i in range(m):
        mask[i*e] = 1
    prefix = list(accumulate(mask*2, initial=0))
    # Maximal count over all translates of each possible interval modulo r.
    peak = [max(prefix[i+w-4*j]-prefix[i] for i in range(r)) for j in range(1,46)]
    return mask, prefix, peak


def check_row(u, key, a):
    assert key in INPUTS and 0 < a <= W and u > 0
    assert pow(WHEEL, u.bit_length(), u) == 0
    return int(key[:3]), INPUTS[key], {"188B":4, "192B":3}.get(key,2)


def positional(rows, x):
    starts = defaultdict(list)
    ends = defaultdict(list)
    gain = 0
    for u,key,z,a in rows:
        w,c,b = check_row(u,key,a)
        end = z+u-1+(w-1)*u
        assert 0 <= z and end < x
        gain += u*c*a
        for j in range(1,46):
            step = u*j
            h = a*(b if j==44 else 2)
            starts[step].append((z,h))
            ends[step].append((end-4*step,h))
    for step, arr in starts.items():
        sites, weights = zip(*sorted(ends[step]))
        departed = list(accumulate(weights,initial=0))
        arrived = 0
        for z,h in sorted(arr):
            arrived += h
            assert 0 <= arrived-departed[bisect_right(sites,z-1)] <= 2*W
    return lambda L: gain


def periodic(rows):
    den = lcm(*(m for u,key,m,e,a in rows))
    charges = defaultdict(int)
    events, partial = [], []
    for u,key,m,e,a in rows:
        w,c,b = check_row(u,key,a)
        mask, prefix, peak = phase(w,m,e)
        h = a*(den//m)
        for j,count in enumerate(peak,1):
            charges[j*u] += count*h*(b if j==44 else 2)
        cut = (w-1)*u
        if m == w-4:
            events.append((cut,h*c))
        else:
            partial.append((cut,u,w-4,m,a*c,mask,prefix))
    assert max(charges.values()) <= 2*W*den
    # Insert each change in slope when L passes its breakpoint.
    events.sort(reverse=True)
    prev = score = slope = 0
    def credit(L):
        nonlocal prev, score, slope
        assert L >= prev
        while events and events[-1][0] <= L:
            at, delta = events.pop()
            score += slope*(at-prev)
            slope += delta
            prev = at
        score += slope*(L-prev)
        prev = L
        result = score//den
        for cut,u,r,m,ac,mask,prefix in partial:
            if L <= cut:
                continue
            blocks, short = divmod(L-cut,u)
            periods, j = divmod(blocks,r)
            selected = (periods*m+prefix[j])*u + short*mask[j]
            result += selected*ac//m
        return result
    return credit


def staircase():
    orig, extra = [], []
    last = 186
    for row in (ROOT/"long/plan.txt").read_text("ascii").splitlines():
        q = row.split()
        if not q:
            continue
        if q[0] in ("R","P"):
            t, x, y = q[0], int(q[1]), int(q[2])
            assert x == last and (x < y or y == 0)
            last = y
            orig.append((t,x,y,[]))
        else:
            orig[-1][-1].append((int(q[0]), q[1], *map(int,q[2:])))
    assert last == 0
    data = iter((ROOT/"threshold/long.txt").read_text("ascii").splitlines())
    for size in data:
        rows = []
        for i in range(int(size)):
            u,a = map(int,next(data).split())
            rows.append((u,"192B",188,1,a))
        extra.append(rows)
    assert [len(r) for r in extra] == [4182,6798,9788]
    report("rows",sum(len(r[-1]) for r in orig),[len(r) for r in extra])
    func = [positional(rows,x) if t=="P" else periodic(rows) for t,x,y,rows in orig]
    add = [periodic(rows) for rows in extra]
    report("all loads checked")
    out = []
    record = tried = 0
    wins = Counter()
    for i,(tag,x,y,_) in enumerate(orig):
        options = [("own",func[i]),*enumerate(add)]
        for j in range(max(0,i-1), min(len(orig),i+2)):
            if j != i and orig[j][0]=="R":
                options.append(("neighbor",func[j]))
        length = x
        while length < (y or 10**9):
            scores = [(f(length),key) for key,f in options]
            best, choice = max(scores,key=lambda a:a[0])
            tried += 1
            if best > record:
                wins[choice] += 1
                out.append((length,best-record))
                record = best
            length += max(1,length>>10)
    assert (tried,len(out),out[-1]) == (15625,12742,(999315988,12349789152046647))
    report("sampled",tried,"records",len(out),out[-1],"wins",wins)
    return out


def table():
    # Enumerate candidates by a 30030-wheel and a single gcd per candidate.
    wheel = 30030
    residues = [i for i in range(1,wheel) if gcd(i,wheel)==1]
    rough = array("I")
    for i in range(0,X,wheel):
        rough.extend(i+r for r in residues if i+r <= X and gcd(i+r,WHEEL//wheel)==1)
    assert (len(rough),sum(rough)) == (3117812,34296695863620)
    report("rough integers",len(rough),sum(rough))
    return rough


def tail(rough,jumps):
    errs = [abs(210*sum(gcd(i,210)==1 for i in range(1,j+1))-48*k)
            for k in range(1,211) for j in (k-1,k)]
    assert max(errs)==318 and max(errs)*2**10 < 1551*210
    # Compare every left limit to the running minimum while merging
    # the descending rough integers with the descending rational N/a.
    best = (MU*S).__floor__() + (-4*1551*S)//X
    k, total = len(rough), sum(rough)
    terms = changes = 0
    for a,h in jumps+[(N+1,0)]:
        assert a>=186 and h>=0
        while k and rough[k-1]*a>N:
            k -= 1
            j = rough[k]
            total -= j
            z = 2*total*S//(j*j)
            if z < best:
                changes += 1
                best = z
        terms += h*best//(2*a*(a-1))
    assert k==total==best==0 and 9900*terms > W*S
    assert terms == 101139776576181552272039990
    report("tail",changes,terms,terms*10**15//(W*S))


def limit_check(jumps):
    # Constant intervals, including a final tail. Round down only after
    # subtracting the two endpoint masses.
    factor = 10**28
    units = acc = 0
    for (a,h), (b,_) in zip(jumps, jumps[1:]+[(0,0)]):
        units += h
        whole = -(-units//W)
        lo = Fraction(1,2*a*(a-1))
        hi = Fraction(1,2*b*(b-1)) if b else 0
        acc += int((lo-hi)*whole*factor)
    ans = MU*acc/factor
    assert 9820*ans > 1 and int(ans*10**15) == 101880130491
    report("limiting coefficient at scale 10^15",int(ans*10**15))


def coverage(rough,jumps):
    # H(q) = sum_d (n-qd)_+. Use C_a = H(a-1)-H(a)
    # with strict endpoint d < n/q, merging equal q before summation.
    coeff = Counter()
    for a,h in jumps:
        coeff[a-1] += h
        coeff[a] -= h
    pairs = sorted((q,b) for q,b in coeff.items() if b)
    pref = array("Q",accumulate(rough,initial=0))
    R = array("I",[0])*(X+1)
    for d in rough:
        R[d] = 1
    R = array("I",accumulate(R))
    def lower(n):
        value = 0
        x = n-1
        old = -1
        for q,b in pairs:
            if q >= n:
                break
            j = x//q
            if j != old:
                r = R[j]
                nr, s, old = n*r, pref[r], j
            value += b*(nr-q*s)
        return value
    at, raw = zip(*jumps)
    g = list(accumulate(raw,initial=0))
    def direct(n):
        value = 0
        for d in rough:
            if 185*d >= n:
                break
            q,r = divmod(n,d)
            value += (d-r)*g[bisect_right(at,q)]+r*g[bisect_right(at,q+1)]
        return value
    for n in (185,186,187,190,9999,10000,367518,367519,367520,N-1):
        assert lower(n)==direct(n)
    report("explicit chains passed including N-1")
    for n,end,target in [(186,10000,12500),(10000,N,9900)]:
        least, count = (10**40,None), 0
        while n < end:
            v = lower(n)
            top = target*v
            least = min(least,(10**10*top//(W*n*n)-10**10,n))
            nxt = isqrt(top//W)
            nxt += int(nxt*nxt*W < top)
            assert n < nxt and W*(nxt-1)**2 < top <= W*nxt*nxt
            n = nxt
            count += 1
        assert (count,n,least) == {12500:(42,11285,(537765405,1289)),
                                  9900:(3218,4010865217,(4149922,367519))}[target]
        report("intervals",target,count,n,least)


if __name__ == "__main__":
    jumps = staircase()
    rough = table()
    tail(rough,jumps)
    coverage(rough,jumps)
    limit_check(jumps)
