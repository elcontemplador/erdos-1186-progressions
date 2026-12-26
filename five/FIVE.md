# A finite minimum for five-term progressions and a packing consequence

**elcontemplador · Computer-assisted proof · 26 December 2026**

In a two-colouring of $[0,n-1]$ let $A(n;5)$ be the minimum number of
monochromatic five-term progressions, counted by start and positive
step. Set $\delta_5=\liminf_{n\to\infty} A(n;5)/n^2$.

**Theorem.** $A(186;5)=8$, even if the minimum is taken using
only steps at most 45. Consequently $\delta_5>5.5680\cdot10^{-5}$.
This addresses a fixed length in [Erdős 1186](https://erdosproblemaday.com/problem/1186). The order for growing lengths and the exact value of $\delta_5$ remain open.

[David Rosa, Section 1 of Three overlapping windows](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/joint.md)
already gave the eight-hit colouring below, a lower bound of six,
and the restriction on the two parity classes when there are at most
seven hits. The remaining search concerns a smaller internal count
of exactly three. We include all four cases, without depending on an
earlier program, and compute the minimum by two different enumerations.
Our counting argument uses the periodic windows and the separation
of rough and smooth factors from [his subsequent packing](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/residue_packing.md)
which obtained $\delta_5>4.57145\cdot10^{-5}$. We allow separated marks
and choose the rule according to the actual length of each chain.

## 1. Finite statement

The following three lines concatenate to the example obtained by
prepending zero to Rosa's length-185 word.

```text
01001000011101000111101111011010001011101001000010010111010001
11101111011010001011101001000010010111010001011011110110100010
11100001000010000111010001111011110110100010111000010011000100
```

Its eight pairs (start, step), including the check for step 46, are
$(0,44),(0,45),(1,9),(5,44),(6,44),(8,44),(71,27),(142,9)$.

For the converse, ignore all step-46 progressions. A hit means a
monochromatic progression of step at most 45. Steps $2,4,\dots,44$
give the internal hits in each parity class, each of size 93.
Reflection swaps the classes. If there are at most seven hits,
we may suppose the zero-based even class has the smaller internal
count $q$, so $0\le q\le 3$. Colour exchange fixes one bit of it.
The other class can have at most $7-q$ hits together with all
mixed hits. The number of mixed hits is at most $7-2q$. We keep
both necessary tests. We need not require at least $q$ hits in the
remaining class.

For each fixed class build constraints on the free class. A mixed
progression has either three or two fixed letters. If they disagree,
discard this test. If the fixed letters all have colour $v$, count
a hit exactly when all the remaining letters have colour $v$.
This gives binary and ternary tests. Each free internal test and
each mixed test is charged when its last letter is installed.
For pruning, if both colours at some future site would already pay
for at least one incident binary test, reserve at least one hit
there. Such reservations at distinct sites concern distinct tests
as their other endpoints are assigned. The second method also uses ternary tests with two assigned letters and a single free letter in this reservation. The same disjointness argument applies.

The primary search fixes the last even bit to zero, enumerates
all 89-letter prefixes in descending position order with at most
three hits, and extends to 93. In this direction each newly charged
internal hit ends at the newest bit in reading order. At length $b$
the mask for the next colour tests the four offsets $d,2d,3d,4d$
for $1\le d\le\lfloor b/4\rfloor$. For $b\le92$ the bound is
truncated to 22 in the last extension. Search the free bits from
the centre in a growing interval with alternating ends.

The other search fixes the central even bit to zero and constructs
a representative up to reversal by appending both endpoints to an
odd interval. The first unequal equidistant pair, looking outwards,
has the left letter zero. Count the hit using both new endpoints
separately. Restore both orientations unless the class is palindromic.
Install a suffix of the free class from left to right, then the
remaining prefix in reverse order. Independently recount internal
hits of each fixed class via adjacent changes along the relevant step.

The two searches produce the following totals. A class denotes an oriented fixed
class up to colour exchange. The column for step 44 is a positive
control restricted to $q\le2$. Each of its 240 completions has
seven hits through step 44 and at least one extra at step 45,
in agreement with Rosa.

| $q$ | Classes | Completions through 44 | Completions through 45 |
|---:|---:|---:|---:|
| 0 | 43,046 | 9 | 0 |
| 1 | 371,604 | 33 | 0 |
| 2 | 2,262,558 | 198 | 0 |
| 3 | 11,802,898 | omitted | 0 |

## 2. A length-dependent packing

Let $P$ denote the product of $(1-1/p)$ over primes $p\le43$.
For every $d$ coprime to all those primes take the residue chains
of step $d$ in $[0,n-1]$, with $1\le d<n$. Each chain has some integer length $L$.
A profile consists of positive integers $u,m,e$ with $u$ having
only prime factors at most 43, and $me\le182$. Split this chain into
$u$ subchains by index modulo $u$, allowing empty ones. Place
186-term windows on each subchain at zero-based starts
$$
 ie+182h,\qquad 0\le i<m,\quad h\ge0,
$$
whenever they fit. Give each window weight $1/m$.

For a fixed step $j$ in a subchain, $1\le j\le45$, a test is in
at most $186-4j$ consecutive candidate starts. These starts span
at most one period. The selected positions, including across a
period boundary, are at least $e$ apart. The charge is bounded by
$$
 C_{m,e}(j)=\frac{\min\{m,\lceil(186-4j)/e\rceil\}}m .
$$
A band $x\le L<y$ of integer lengths comes with a list of profiles
and positive integer multipliers $a$. The divisor for multipliers
is $W=10^8$, so the final weight of a window is $a/(Wm)$. The final band uses $y=0$ for infinity. Use nothing for
$L<186$. In each band the certificate [`plan.txt`](plan.txt) satisfies
$$
 \sum_{u,m,e,a\,:\;uj=v,\ 1\le j\le45} a C_{m,e}(j) \ \le\ W
$$
for every $v$. Every test of step $dv$ used here has a unique such
$d$ by prime factorization and lies in a unique chain of step $d$.
Within each profile it is in a unique subchain if it contributes.
Thus each actual hit carries total weight at most one. Every
window guarantees eight hits at steps up to 45 by Section 1.

## 3. Evaluation by integer arithmetic

After division by $n^2$, the limiting number of step-$d$ chains of
length exactly $L\ge186$, summed over the permitted $d$, is
$$
 \frac{P}{(L-1)L(L+1)}.
$$
Indeed, the normalized count of chains of length at least $L$ at
a fixed $d$ is $(1-(L-1)s)_+-(1-Ls)_+$ with $s=d/n$, after division
by $n$. Integrate by Riemann sums over the permitted residue classes
modulo the product of the primes. Subtract the formula for $L+1$
to get the display. We may sum first over finitely many $L$ and
then let this finite bound increase, since all window weights are
nonnegative.

For $z=185+ie+182h$ there are $\min(u,(L-zu)_+)$ admissible
subchain starts in a chain of length $L$ at that index. This counts
residues $r\in[0,u-1]$ satisfying $r+zu<L$. To sum these values
use the elementary telescoping identity, for $D\ge185$,
$$
 F(D,x)=\sum_{2\le L<x}\frac{(L-D)_+}{(L-1)L(L+1)}
   =\frac{(x-1-D)_+(x-D)_+}{2D x(x-1)},\qquad
 F(D,\infty)=\frac1{2D}.
$$
The finite formula follows by differencing at consecutive $x$.
Put
$$
 H(x,u,m,e)=\sum_{i,h}\big(F(zu,x)-F((z+1)u,x)\big)
$$
over the indices above. For $m=182$ necessarily $e=1$ and the sum
telescopes to $F(185u,x)$. Only this kind is used at infinity. Other
profiles require a finite sum. Consequently
$$
 \delta_5\ge\frac{8P}{W}\sum_{\text{bands}}\sum_{u,m,e,a}
   \frac{a}{m}\left(H(y,u,m,e)-H(x,u,m,e)\right).
$$

The verifier [`packing.py`](packing.py) clears denominators of the charges. For each
occurrence of $F$ it multiplies by $10^{27}$ and rounds down to an
integer. The floor plus one is an upper bound. Each contribution to
$W\delta_5/(8P)$ uses lower bounds at $y$, upper bounds at $x$,
and rounds down after multiplying by $a$ and dividing by $m$. It gives
261 bands, 36,693 profiles with positive weight and the lower bound
$$
 \frac{75185298668849913115695011378131299}
 {1350291501048326492309570312500000000000}>5.5680\cdot10^{-5}.
$$

A second implementation [`audit.py`](audit.py) counts all placements
at each finite length by successive differences. It scans every phase
of a period for each charge. For a profile in the infinite band the
number of windows before weighting is $(L-185u)_+$. With
$b=\max(x,185u+1)$ its contribution before the constant factors is
$$
 \sum_{L\ge b}\frac{L-185u}{(L-1)L(L+1)}
   =\frac{2b-1-185u}{2(b-1)b}.
$$
This check rounds down at scale $10^{40}$ after using a common
multiple of all mark counts. It verifies at least the displayed
fraction and gives maximum charge $1-6/(91 W)$ after normalization.

## 4. Details for replay

See [build and run instructions](README.md). Either finite method can
be run alone. Both implement the reduction in Section 1. In
`verify.py both` all 14,480,106 fixed classes are normalized to put
the last even bit at zero and compared entry by entry with their
counts $q$. All 240 control completions are normalized and compared too.

### Prefix search

[`seeds5.c`](seeds5.c) uses all $2^{13}$ possible 14-bit starting
words with the high bit zero. The initial cost is computed directly.
For a step $d$ the four offsets use zero-based bit positions
$d-1,2d-1,3d-1,4d-1$ with the newest bit at position zero.
Selecting the indicated bits into four strings and intersecting them
counts the new hits of either colour. At length 89 there are
66,554, 637,280, 4,251,214 and 24,692,357 prefixes respectively.
[`other5.c`](other5.c) appends the remaining bits using only steps
up to 22 in the even class. [`join5.c`](join5.c) exports the same
extension for the optional comparison.

Write $F_i$ for position $2i$ and $R_i$ for $2i+1$. For odd step
$h=2g+1$, starting at $F_i$ uses
$$
 (F_i,R_{i+g},F_{i+h},R_{i+g+h},F_{i+2h}).
$$
Starting at $R_i$ uses
$$
 (R_i,F_{i+g+1},R_{i+h},F_{i+g+1+h},R_{i+2h}).
$$
These are exactly the binary and ternary tests. For the latter the
last free site installed is one of the endpoints because the
assigned interval grows by one site at an end. The other free
distances are then $h,2h$. Binary tests have one edge for each
pair of endpoints since the free pair determines its step and start.
The assigned interval is stored with both orientations.

### Middle-out search

[`middle5.c`](middle5.c) begins at each canonical 13-letter centre.
The central zero is fixed by colour exchange. There are
$(2^{12}+2^6)/2=2080$ canonical centres including palindromes.
Before adding the endpoints to an odd initial interval of length
$b$, count new hits separately at either end using only old letters.
A hit involving both new endpoints has step $(b+1)/4$. Check it
only when this is an integer at most 22. Its middle letter is zero,
and the two other interior letters are at distance $(b+1)/4$ from
their respective new ends. The reversal flag records whether any
unequal pair has occurred.

For each orientation [`suffix5.c`](suffix5.c) assigns free sites
$31,32,\ldots,92,30,29,\ldots,0$. In the increasing part of this order
the last free site $R_j$ of a binary test has fixed neighbours
$F_{j-g},F_{j-3g-1},F_{j+g+1}$. A ternary ending there has the
first two of these fixed sites. In the decreasing part it is instead
the leftmost site. For the binary test the fixed sites are
$F_{j-g},F_{j+g+1},F_{j+3g+2}$ and for the ternary they are the
last two. At every step masks impose both the interval boundaries
and the assigned-run length. These formulas follow from the two
displays above. The implementation of future reservations only
applies while the suffix grows.

[`controls.py`](controls.py) compares both methods with direct
enumeration on short words, checks the masks on all single-bit
inputs and selected other patterns, recovers the upper example
with both cutoffs, and rejects deliberately altered packing tables.
All of the mathematical bounds use integer arithmetic.
