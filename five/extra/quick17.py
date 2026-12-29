"""All 196-site terminal records and their one-sided extensions through T=17.

Recompute full step distributions with intersections of five explicit colour
sets, and compare the smaller list. This does not certify the searches.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import receipts
import quick16
from quick16 import need, normal, hits
import near

LABELS = {
    196: "7b896bde235cea3db4203450b6ecfac2746770e085dc7477b4b1976761a9473e",
    197: "98f0a3c70b67831279e64c305717a106084113555b6d3f63f60e0b55094dd794",
}
ALT = "00001000110010111010001111011110110100010111010010000100101110100011110111101101000101110000100001000011101000101101111011110001011100001000010000111010001011011110111100010111010000100110101001110"


def scores(words, n, block=2048):
    """Bit i denotes a word in a block. Represent each colour by a set."""
    for off in range(0,len(words),block):
        part = words[off:off+block]
        need(all(len(s)==n and set(s)=={"0","1"} for s in part), "digits", n)
        universe = (1<<len(part))-1
        blue = [int("".join(col[::-1]),2) for col in zip(*part,strict=True)]
        red = [universe^a for a in blue]
        ans = [Counter() for s in part]
        for d in range(1,(n-1)//4+1):
            for i in range(n-4*d):
                mask = 0
                for c in (blue,red):
                    mask |= c[i] & c[i+d] & c[i+2*d] & c[i+3*d] & c[i+4*d]
                while mask:
                    j = mask.bit_length()-1
                    ans[j][d] += 1
                    mask ^= 1<<j
        for i,(s,c) in enumerate(zip(part,ans,strict=True)):
            if i%509==0:
                need(c==hits(s),"direct word check",n,off+i)
            yield s,c


def short(dist):
    return sum(k for j,k in dist.items() if j<=45)


def candidates(values):
    result = set()
    for x in values:
        need(type(x) is int and 0<=x<1<<196, "range")
        s = f"{x:0196b}"
        result.update((normal(s), normal(s[::-1])))
    return sorted(result)


def prove_rows(data):
    tab = Counter()
    h = sha256()
    for s,c in data:
        n = len(s)
        t = short(c)
        need(16<=t<=17 and s[0]=="0","reading",n,t)
        if n==196:
            need(t>=16 and t*2+c[46]>=34,"basic 196")
            need(t*5+c[44]>=90,"weighted 196")
            for j in (27,46):
                need(7*t+c[44]+2*c[j]>=126,"sevenths",j)
                for k in (4,17,35):
                    need(t+c[k]+c[j]>=18,"two steps",k,j)
            need(c[44]>=(10 if t==16 else 7),"step 44")
        elif n==197:
            need(t==17 and c[44]>=11 and c[27]==c[46]==c[47]==2 and
                 sum(c.values())==21,"steps at 197")
        else:
            raise ArithmeticError(("unexpected length",n))
        tab[t,sum(c.values())] += 1
        h.update(s.encode("ascii"))
    return tab,h.hexdigest()


def extension(words, n):
    raw = [s+v for s in words for v in "01"]
    return [(s,c) for s,c in scores(raw,n+1) if short(c)<=17]


def test(raw):
    words = candidates(raw)
    a = list(scores(words,196))
    counts, key = prove_rows(a)
    print("196",len(a),key,sorted(counts.items()))
    need(key==LABELS[196] and len(a)==42290 and counts[17,17]==282, "196 data")
    extremal = [s for s,c in a if sum(c.values())==17]
    around = [v[:k]+s+v[k:] for s in extremal for v in ("00","01","10","11") for k in range(3)]
    totals = Counter(sum(c.values()) for _,c in scores(around,198))
    need(len(around)==3384 and min(totals)==19 and totals[19]==716,"two-sided extensions")
    need(hits(ALT+"0")==hits(ALT)+Counter({44:1}),"198 example")
    print("Around the 282 minimizers",len(around),"extensions,",totals[19],"have 19 hits")
    small = {s for s,c in a if short(c)<=16}
    quick16.check(small)
    b = extension(words,196)
    counts, key = prove_rows(b)
    print("197",len(b),key,sorted(counts.items()))
    need(key==LABELS[197] and counts=={(17,21):228}, "197 data")
    need(not extension([s for s,c in b],197),"198 extensions")
    print("198 through cost 17 has no extension")
    for s in (near.EXAMPLE, ALT):
        need(len(s)==197 and set(s)=={"0","1"} and
             sum(hits(s[:196]).values())==17 and sum(hits(s).values())==18,
             "upper examples")
    print("Upper examples",[(n,sorted(hits(ALT[:n]).items())) for n in (196,197)])
    print("Stored readings and extensions passed. Completeness requires the full searches.")


def main():
    receipts.audit("border")
    end = receipts.audit("end")
    rim = receipts.audit("rim")
    test(end | rim)


if __name__=="__main__":
    main()
