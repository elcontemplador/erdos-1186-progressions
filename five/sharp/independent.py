"""Independent arithmetic and loads check. No local modules or LP software.

Apply the indicated finite window inequalities. This program does not prove them.
"""
import argparse
from hashlib import sha256
import lzma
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

ROOT = Path(__file__).resolve().parent
W, S, N, X = 10**8, 10**22, 4_000_000_000, 23_000_000
EARLY = {178:1,179:2,180:3,181:4,183:5,185:6}
PLAIN = {186:8,187:9,188:10,190:11,192:12,193:13,194:14,195:15,196:16,197:17,198:18,236:19,312:20}
SPECIAL = {
    "188B":(12,{44:1}), "192B":(15,{44:Fraction(1,2)}),
    "195B":(16,{44:Fraction(1,9)}), "195S":(16,{46:Fraction(1,2)}),
    "196Q":(17,{46:Fraction(1,2)}), "196B":(18,{44:Fraction(1,5)}),
    "196C":(18,{44:Fraction(1,7),27:Fraction(2,7)}),
    "196S":(18,{44:Fraction(1,7),46:Fraction(2,7)}),
    "196M":(18,{4:1,46:1}), "196N":(18,{17:1,46:1}), "196V":(18,{35:1,46:1}),
    "196D":(18,{35:1,27:1}), "196E":(18,{17:1,27:1}),
    "197B":(18,{44:Fraction(1,11)}), "197D":(18,{27:Fraction(1,2)}),
    "197S":(18,{46:Fraction(1,2)})}
UNIT = lcm(*(p.denominator for b,d in SPECIAL.values() for p in d.values()))
GOALS = {15:(11200,9600,9250), 16:(10500,9100,8750), 17:(9900,8600,8300)}
SHORT = {15:(11200,9600,9400), 16:(10500,9100,8900), 17:(9900,8600,8400)}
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
    peak = [max(prefix[i+w-4*j]-prefix[i] for i in range(r)) for j in range(1,47) if w>4*j]
    return mask, prefix, peak



@cache
def rule(key, level, short=False):
    w = int(key[:3])
    if len(key)==3:
        if w in EARLY:
            return w, EARLY[w], (UNIT,)*44
        c, extra = PLAIN[w], {}
    else:
        c, extra = SPECIAL[key]
    if w >= 196:
        extra_hits = 0 if short else int(w>=236) + int(w>=312)
        c = min(c, level + 1 + extra_hits)
    rates = tuple(int(UNIT*((j<=45) + extra.get(j,0))) for j in range(1,47))
    return w, c, rates[:46 if rates[-1] else 45]


def check_row(u, key, a, level, short=False):
    assert 0 < a <= W and u > 0
    assert pow(WHEEL, u.bit_length(), u) == 0
    return rule(key,level,short)


def positional(rows, x, level, short=False):
    starts = defaultdict(list)
    ends = defaultdict(list)
    gain = 0
    for u,key,z,a in rows:
        w,c,b = check_row(u,key,a,level,short)
        end = z+u-1+(w-1)*u
        assert 0 <= z and end < x
        gain += u*c*a
        for j,rate in enumerate(b,1):
            step = u*j
            h = a*rate
            starts[step].append((z,h))
            ends[step].append((end-4*step,h))
    for step, arr in starts.items():
        sites, weights = zip(*sorted(ends[step]))
        departed = list(accumulate(weights,initial=0))
        arrived = 0
        for z,h in sorted(arr):
            arrived += h
            assert 0 <= arrived-departed[bisect_right(sites,z-1)] <= UNIT*W
    return -(-gain//W)


def periodic(rows, level, short=False):
    den = lcm(*(m for u,key,m,e,a in rows))
    charges = defaultdict(int)
    events, partial = [], []
    for u,key,m,e,a in rows:
        w,c,b = check_row(u,key,a,level,short)
        mask, prefix, peak = phase(w,m,e)
        h = a*(den//m)
        assert len(peak)>=len(b)
        for j,rate in enumerate(b,1):
            charges[j*u] += peak[j-1]*h*rate
        cut = (w-1)*u
        if m == w-4:
            events.append((cut,h*c))
        else:
            partial.append((cut,u,w-4,m,h*c,mask,prefix))
    assert max(charges.values()) <= UNIT*W*den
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
        result = score
        for cut,u,r,m,ac,mask,prefix in partial:
            if L <= cut:
                continue
            blocks, short = divmod(L-cut,u)
            periods, j = divmod(blocks,r)
            selected = (periods*m+prefix[j])*u + short*mask[j]
            result += selected*ac
        return -(-result//(den*W))
    return credit


def staircase(level, path, short=False):
    groups = []
    with lzma.open(path,"rt",encoding="ascii") as fh:
        for line in fh:
            fields = line.split()
            if not fields:
                continue
            t = fields[0]
            if t in ("R","P"):
                x,y = map(int,fields[1:])
                groups.append((t,x,y,[]))
            else:
                groups[-1][-1].append((int(t),fields[1],*map(int,fields[2:])))
    record = {}
    func = []
    edges = [178]
    for t,x,y,rows in groups:
        assert rows and x>=178
        if t=="P":
            assert x not in record and y==x+1
            record[x] = positional(rows,x,level,short)
        else:
            assert edges[-1]==x and (x<y or y==0)
            edges.append(y)
            func.append(periodic(rows,level,short))
    assert edges[-1]==0
    report("all loads checked",len(func),len(record),sum(len(r[-1]) for r in groups))
    for i,x in enumerate(edges[:-1]):
        choices = func[max(0,i-1):i+2]
        stop = edges[i+1] or 10**9
        while x < stop and x<10**9:
            best = max(fn(x) for fn in choices)
            record[x] = max(record.get(x,0),best)
            x += max(1,x>>11)
    stack = []
    prev = 0
    for x,g in sorted(record.items()):
        if g > prev:
            stack.append((x,g-prev))
            prev = g
    assert stack[0]==(178,1)
    report("jump count and digest",len(stack),
           sha256(b"".join(b"%d %d\n"%(a,h) for a,h in stack)).hexdigest())
    return stack


def table():
    # Enumerate candidates by a 30030-wheel and a single gcd per candidate.
    wheel = 30030
    residues = [i for i in range(1,wheel) if gcd(i,wheel)==1]
    rough = array("I")
    for i in range(0,X,wheel):
        rough.extend(i+r for r in residues if i+r <= X and gcd(i+r,WHEEL//wheel)==1)
    totals = {23000000:(3259540,37485578599416), 46000000:(6519151,149942171513819)}
    assert (len(rough),sum(rough)) == totals[X]
    report("rough integers",len(rough),sum(rough))
    return rough


def tail(rough,jumps,target,lower=None):
    errs = [abs(210*sum(gcd(i,210)==1 for i in range(1,j+1))-48*k)
            for k in range(1,211) for j in (k-1,k)]
    assert max(errs)==318 and max(errs)*2**10 < 1551*210
    # Compare every left limit to the running minimum while merging
    # the descending rough integers with the descending rational N/a.
    cutoff = N if lower is None else lower
    factor = 4*1551
    if lower is not None:
        # Iterate the actual discontinuities of the first seven-prime count.
        step = prod(PRIMES[:7])
        phi = prod(p-1 for p in PRIMES[:7])
        points = [j for j in range(1,step) if gcd(j,step)==1]
        assert len(points) == phi
        peak = max(abs(step*(k+side)-phi*j)
                   for k,j in enumerate(points) for side in (0,1))
        assert peak == 2776560 and 4*peak*2**len(PRIMES[7:]) < 2800*step
        factor = 2800
    best = (MU*S).__floor__() + (-factor*S)//X
    k, total = len(rough), sum(rough)
    terms = changes = 0
    for a,h in jumps+[(cutoff+1,0)]:
        assert a>=178 and h>=0
        while k and rough[k-1]*a>cutoff:
            k -= 1
            j = rough[k]
            total -= j
            z = 2*total*S//(j*j)
            if z < best:
                changes += 1
                best = z
        safe = best
        if lower is not None:
            analytic = MU - Fraction(factor*a, lower)
            safe = max(safe, (S*analytic).__floor__())
        terms += h*safe//(2*a*(a-1))
    assert k==total==best==0 and target*terms > S
    report("tail",changes,terms,terms*10**15//S)


def limit_check(jumps,target):
    # Constant intervals, including a final tail. Round down only after
    # subtracting the two endpoint masses.
    factor = 10**28
    units = acc = 0
    for (a,h), (b,_) in zip(jumps, jumps[1:]+[(0,0)]):
        units += h
        whole = units
        lo = Fraction(1,2*a*(a-1))
        hi = Fraction(1,2*b*(b-1)) if b else 0
        acc += int((lo-hi)*whole*factor)
    ans = MU*acc/factor
    assert target*ans > 1
    report("limiting coefficient at scale 10^15",int(ans*10**15))


def coverage(rough,jumps,level,short=False,large=False):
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
            if 177*d >= n:
                break
            q,r = divmod(n,d)
            value += (d-r)*g[bisect_right(at,q)]+r*g[bisect_right(at,q+1)]
        return value
    for n in (177,178,179,180,181,185,196,197,198,9999,10000,367518,367519,367520,N-1):
        assert lower(n)==direct(n)
    report("explicit chains passed including N-1")
    a,b,c = (SHORT if short else GOALS)[level]
    ranges = [(10_000_000,N,c)] if large else [(180 if level==15 else 181,10000,a),(10000,N,b)]
    for n,end,target in ranges:
        least, count = (10**40,None), 0
        while n < end:
            v = lower(n)
            top = target*v
            least = min(least,(10**10*top//(n*n)-10**10,n))
            nxt = isqrt(top)
            nxt += int(nxt*nxt < top)
            assert n < nxt and (nxt-1)**2 < top <= nxt*nxt
            n = nxt
            count += 1
        report("intervals",target,count,n,least)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--level",type=int,choices=sorted(GOALS),default=17)
    p.add_argument("--file",type=Path,default=ROOT/"windows.txt.xz")
    p.add_argument("--short",action="store_true",help="use prefix bounds on long windows")
    p.add_argument("--large",action="store_true",help="additional level-17 thresholds from ten million")
    args = p.parse_args()
    if args.large:
        if args.level != 17:
            p.error("--large is available at level 17")
        N,X = 8_000_000_000,46_000_000
    jumps = staircase(args.level,args.file,args.short)
    rough = table()
    _,b,c = (SHORT if args.short else GOALS)[args.level]
    tail(rough,jumps,c if args.large else b)
    if args.large:
        if args.short:
            tail(rough,jumps,8358,100_000_000_000_000)
        else:
            tail(rough,jumps,8263,10_000_000_000_000)
    coverage(rough,jumps,args.level,args.short,args.large)
    limit_check(jumps,c)
