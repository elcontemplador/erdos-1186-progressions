"""Exhaust all normalized 25-bit words in parallel as Python integer bitsets.

No native calls. Independently predicts the first six generation counters of
each batch. At these depths every hit costs 48, so the fifth is fatal.
"""
from functools import lru_cache


@lru_cache(maxsize=1)
def bitsets():
    size = 1 << 24
    one = (1 << size)-1
    cols = [0]
    for j in range(23,-1,-1):
        if j < 3:
            raw = bytes([(0xaa,0xcc,0xf0)[j]])*(size//8)
        else:
            width = 1 << (j-3)
            raw = (bytes(width) + b"\xff"*width)*(size//(16*width))
        cols.append(int.from_bytes(raw,"little"))
    # above[t] records at least t+1 hits, counting in descending order.
    above = [0]*5
    veto = 0
    tables = []
    for end in range(25):
        for d in range(1, end//4+1):
            start = end-4*d
            a,b,c,e,f = cols[start:end+1:d]
            same = (a & b & c & e & f) | (one ^ (a | b | c | e | f))
            if start == 0:
                veto |= same
            for t in (4,3,2,1):
                above[t] |= same & above[t-1]
            above[0] |= same
        if end >= 19:
            raw = (one ^ (above[4] | veto)).to_bytes(size//8,"little")
            tables.append(memoryview(raw).cast("I"))
    return tables


def direct(head, n):
    count = 0
    for extra in range(1 << (n-20)):
        s = f"{(head << (n-20)) + extra:0{n}b}"
        hits = [i for i in range(n) for d in range(1,(n-1-i)//4+1)
                if s[i:i+4*d+1:d] == s[i]*5]
        count += int(0 not in hits and len(hits) <= 4)
    return count


def counts(head):
    return [t[head].bit_count() >> (5-i) for i,t in enumerate(bitsets())]


def test_batch(j, sizes, counters):
    totals = [0]*6
    for i, size in enumerate(sizes):
        head = (82357+324173*(32*j+i)) % (1 << 19)
        part = counts(head)
        if size and not part[-1]:
            raise ArithmeticError(("impossible descendants",j,i))
        for k,v in enumerate(part):
            totals[k] += v
    if totals != counters[30:36]:
        raise ArithmeticError(("prefix counts", j, totals, counters[30:36]))


if __name__ == "__main__":
    from random import Random
    cases = [0, (1<<19)-1, 82357, 47318] + Random(1186198).sample(range(1<<19),128)
    for h in cases:
        if [direct(h,n) for n in range(20,26)] != counts(h):
            raise ArithmeticError(("literal mismatch", h))
    print("Literal comparisons", len(cases)*63)
    print("All heads, depth 20 through 25",
          [sum(x.bit_count() for x in t) >> (5-i) for i,t in enumerate(bitsets())])
