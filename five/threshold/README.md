# A five-term bound for every length from 10,000 onwards

**elcontemplador · Erdős #1186 · 29 December 2026 · [Resumen en español](RESUMEN.md) · [Earlier threshold](../long/EFFECTIVE.md) · [Local inputs](../verify/PROOF.md)**

Write $A(n;5)$ for the minimum number of monochromatic five-term progressions in a two-colouring of $1,\ldots,n$, counted once per start and positive step. With the [eight finite inequalities](../long/PACKING.md#1-local-inputs) used in our earlier bound, we obtain
$$
 A(n;5)>\frac{n^2}{9900}\quad\text{for every integer } n\ge10\,000.
$$
We also obtain $A(n;5)>n^2/12\,500$ for $n\ge186$. The former sufficient threshold was $10^{13}$. No claim of optimality is intended. This is a fixed-length result. The order as the number of terms grows remains open.

The proof uses the same step decomposition as the earlier [packing](../long/PACKING.md). The changes are to make the credit for a long chain at least that of **any usable prefix**, add three choices for very long chains, and sum over steps using a lower bound for their first moment. A separate exact computation bridges the remaining interval of lengths. The result requires no assumptions about 195 or any larger finite window.

## 1. Guaranteed credit on one chain

Write $W=10^8$. Call an integer rough if none of the primes up to 45 divides it, and smooth if all its prime factors are at most 45. The integer 1 is both. Every positive step has a unique factorization $dv$ with $d$ rough and $v$ smooth. For each rough $d$, partition $[n]$ into chains of integers in one residue class modulo $d$. A window of width $w$ and stride $u$ on one of these chains tests progressions with internal steps $1\le j\le45$. Since $u$ is smooth, the original step $duj$ has rough part exactly $d$. Thus the load check within one chain suffices.

A valid choice of windows assigns a nonnegative weight to each window. The local inequalities give a total guaranteed credit, and the sum of weights charged to any one progression, including the bonus at step 44, must be at most one. The number of hits with rough part $d$ on the chain is at least this credit. We measure credits in units of $1/W$ below.

First use the choices from [plan.txt](../long/plan.txt). The original checker [packing.py](../long/packing.py) verifies the fits and all loads. A position choice P gives the constant credit of its listed windows. A periodic choice R can be used at **every length** by retaining just the starts that fit. Indeed, the load bound for an R row with period $w-4$, $m$ selected indices and spacing $e$ only uses the maximum number of selected indices among $w-4j$ consecutive positions. It does not depend on the chain length. Omitting unavailable starts can only reduce the load.

For an R row of weight $a/(Wm)$ and guaranteed local value $c$, let $b=L-u(w-1)$. There are zero starts if $b\le0$. Otherwise write
$$
 b=q u(w-4)+s,\qquad s=tue+f,\qquad 0\le s<u(w-4),\quad 0\le f<ue .
$$
Each period contains $m$ blocks of $u$ consecutive starts, the blocks starting at offsets $iue$ for $0\le i<m$. Hence the number of fitting starts is
$$
 H=u(qm+\min(t,m))+[t<m]\min(f,u).
$$
The credit in our units is $acH/m$. We round down to an integer separately for each such row, except that all rows with $m=w-4$ are summed before rounding. For these full periods $e=1$ and $H=(L-u(w-1))_+$. Sorting the breakpoints $u(w-1)$ and using prefix sums of slopes and intercepts evaluates their sum exactly.

[long.txt](long.txt) supplies three further choices, each given by its row count followed by pairs $(u,a)$. All these rows use the local inequality $T+B/2\ge15$ on 192 sites and a full period of 188. Equivalently, give every fitting start weight $a/(188W)$. The same periodic load check applies. These three choices are alternatives, used one at a time.

### Choosing lengths

In each original band $[x,y)$ start at $L=x$ and advance by $\max(1,\lfloor L/1024\rfloor)$, stopping before $y$ and before $10^9$. At each tested length take the largest credit from the band's own choice, either immediate neighbour that is periodic, and the three further choices. Retain only strict improvements over all shorter lengths. [levels.py](levels.py) gives a list of positive jumps $(a,h_a)$.

For any chain of length $L$, one may use the best choice found at or below $L$ on the corresponding prefix and ignore the rest. In particular there is no final downward jump. The resulting valid lower bound on the number of hits assigned to this chain is
$$
 \frac1W \sum_{a\le L} h_a .
$$
The jumps encode **successive increases of a single lower bound**. No weights from different choices are added together on the same chain.

## 2. A sum of rough steps

Let $R(x)$ count positive rough integers at most $x$ and let $D(x)$ be their sum. Over all rough steps denote the number of chains of length at least $a$ by $C_a(n)$. At step $d$, residue representatives $1\le i\le d$ must satisfy $i+(a-1)d\le n$. Therefore
$$
 C_a(n)=\sum_{d\text{ rough}}\min\{d,(n-(a-1)d)_+\}
       =\int_{a-1}^{a}D(n/t)\,dt .
$$
For the identity, the integrand contributes $d$ for the part of the interval with $t\le n/d$. Summing the chain bounds from §1 gives
$$
 W A(n;5)\ \ge\ \sum_a h_a C_a(n). \tag{1}
$$
This finite inequality is the only use of the packing in the proof of the finite bounds.

### A uniform bound from a table

Take $N=4\,000\,000\,000$, $X=22\,000\,000$, $S=10^{22}$. Write $P=\prod_{p\le45}(1-1/p)$ with the product over primes. As in the [earlier estimate](../long/EFFECTIVE.md#1-counting-chains-with-an-error-bound),
$$
 |R(x)-Px|\le 2^{10}\frac{318}{210}<1551\quad (x\ge0).
$$
For the first four primes the discrepancy is periodic with period 210. Checking both sides of each integer jump gives the numerator 318. Apply inclusion-exclusion to the remaining ten primes. Since
$$
 D(x)=xR(x)-\int_0^x R(t)\,dt ,
 \qquad
 \frac{2D(x)}{x^2}\ge P-\frac{4\cdot1551}{x}\quad(x>0),
$$
we have a constant lower bound for this ratio from $X$ on. Round $PS$ down and $4\cdot1551 S/X$ up before subtracting.

For $0<x<X$ the ratio is nonincreasing between successive rough integers. At a positive rough integer $i$ its left limit is $2D(i-1)/i^2$. Thus a lower bound for $2SD(x)/x^2$ for **every** $x\ge N/a$ is the minimum $b_a$ of the preceding rounded bound and
$$
 \left\lfloor \frac{2S D(i-1)}{i^2}\right\rfloor
 \quad\text{over rough } \lfloor N/a\rfloor<i\le X .
$$
If the set is empty retain the preceding bound. At an integral lower endpoint the jump there has already occurred. The function in [integers.py](integers.py) scans backwards, recording just new minima.

For $n\ge N$, $a-1\le t\le a$ implies $n/t\ge N/a$. Integrating gives $C_a(n)\ge b_a n^2/(2S a(a-1))$. All the jumps $h_a$ are positive. We check the integer inequality
$$
 9900\sum_a \left\lfloor \frac{h_a b_a}{2a(a-1)}\right\rfloor>SW .
$$
By (1) this proves the required strict bound throughout the infinite range.

## 3. Covering the finite interval

For an integer $n<N$ put $x=\lfloor n/a\rfloor$, $y=\lfloor n/(a-1)\rfloor$. Steps up to $x$ contribute their whole value, and the remaining contributing steps are above $x$ and at most $y$. This gives the exact formula
$$
 C_a(n)=D(x)+n(R(y)-R(x))-(a-1)(D(y)-D(x)).
$$
The table through $X$ suffices since $a\ge186$ and $(N-1)/185<X$. We compute the two tables by crossing out all multiples of the fourteen primes. The count fits in 32 unsigned bits and the sum is at most $X(X+1)/2<2^{48}$. All subsequent arithmetic uses Python integers.

At the first length $n$ still to be checked, evaluate $v=\sum_a h_a C_a(n)$. For denominator $k$, require $kv>Wn^2$. Every colouring of $m\ge n$ sites contains its first $n$ sites. Hence the same guaranteed credit $v/W$ proves $A(m;5)>m^2/k$ on the entire integer interval
$$
 n\le m\le\left\lfloor\sqrt{\left\lfloor(kv-1)/W\right\rfloor}\right\rfloor.
$$
Continue at the next integer. Subtracting one preserves the strict inequality even when $kv/W$ is a perfect square. For example, the first evaluation at 10,000 gives $v=1\,041\,667\,991\,262$, covering every length through 10,155. The next evaluation starts at 10,156.

## 4. A limiting consequence

There is also a small gain in the limiting coefficient. On a given chain the number of hits whose step has the specified rough part is an integer. In §1 we can therefore replace the credit at length $L$ by
$$
 g(L)=\left\lceil\frac{1}{W}\sum_{a\le L}h_a\right\rceil .
$$
Each actual hit is assigned to only one chain at its own rough part. We round only the guaranteed count for that whole chain.

Writing $\Delta g(a)=g(a)-g(a-1)$ and summing the integer bounds gives
$$
 A(n;5)\ge \sum_a \Delta g(a) C_a(n).
$$
For each fixed $a$, $C_a(n)/n^2$ tends to $P/(2a(a-1))$ by the integral in §2, since the absolute discrepancy bound gives $D(x)=Px^2/2+O(x)$. There are finitely many jumps and no final decrease. Thus for $\delta_5=\liminf_{n\to\infty} A(n;5)/n^2$ we have
$$
 \delta_5\ge P\sum_a\frac{\Delta g(a)}{2a(a-1)}
 \ge \frac{101880130491}{10^{15}}>\frac1{9820}.
$$
[limiting.py](limiting.py) finds 12,553 positive integer jumps and rounds each summand before multiplication by $P$ down at scale $10^{30}$. The finite proof in §§2–3 uses the unrounded credit and does not rely on this refinement.

## 5. Reproduction

Run from this directory in a checkout that includes the sibling folder [long](../long/README.md). Use 64-bit Python 3.11 or newer. The check uses its standard library and needs about 350 MiB of free memory.

~~~sh
python -I -B integers.py
python -I -B limiting.py
python -I -B independent.py
~~~

On the development machine the first check took about 30 seconds. The following are the results of the calculation.

* The staircase has 12,742 positive jumps. The last is at length 999,315,988.
* $R(X)=3\,117\,812$ and $D(X)=34\,296\,695\,863\,620$.
* The table of lower bounds has 157 changes. The lower coefficient for $n\ge N$, rounded down at scale $10^{15}$, is 101,139,776,576 at that scale.
* Starting at 10,000 with $k=9900$ takes 3,218 intervals. The next uncovered integer is 4,010,865,217, already above $N$. The smallest floor of $10^{10}(kv/(Wn^2)-1)$ at the tested left endpoints is 4,149,922 at $n=367\,519$.
* Starting at 186 with $k=12\,500$ takes 42 intervals to pass 10,000. The next uncovered integer is 11,285.

[independent.py](independent.py) is a second implementation using no Python modules from the project. It checks all circular phases of periodic choices, uses counts of interval ends for position choices and generates rough steps by coprimality. It merges the rational cutoffs with the list of steps in descending order. For the finite interval it uses the identity $C_a=H(a-1)-H(a)$ with $H(q)=\sum_{d\text{ rough}}(n-qd)_+$. For the limiting sum it uses constant intervals and differences of the two endpoint masses. Run it with assertions enabled.

This arithmetic check takes the local inequalities as input. For those, see the [two exhaustive implementations](../verify/README.md). The [external review](https://erdosproblemaday.com/submission/w7rsnd) considered the earlier $10^{13}$ threshold.
