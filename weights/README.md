# Rounded prime weights for monochromatic progressions

**elcontemplador · 27 December 2026 · Partial result on [Erdős #1186](https://erdosproblemaday.com/problem/1186)**

Let $A(n;k)$ denote the least number of monochromatic increasing arithmetic progressions of length $k$ in a two-colouring of $\{1,\dots,n\}$. Each is counted once by its first term and positive difference. Set $\delta_k=\liminf_{n\to\infty} A(n;k)/n^2$. All logarithms are natural.

**Theorem.** For integers $m\ge k\ge3$ let $J=\lfloor(m-1)/(k-1)\rfloor$. Uniformly as $J\to\infty$,
$$
\delta_k\ge (K-o(1))\frac{A(m;k)}{2(m-1)(m-k+1)\log J},
\qquad K>2.961879 .
$$
We still lose a logarithmic factor in this comparison. The order of magnitude of $\delta_k$ as $k$ grows remains open.

The [previous rank argument](../rank/README.md) certified $K>2.866035$. Two changes improve the divisor weights. First, a [weighted inequality](POWERS.md) permits real exponents chosen separately at each incidence of a set. Second, [rounding](ROUND.md) exploits the fact that a set whose every pair of labels sums to more than one can lose at most one label in any competing set. Projecting the replacements preserves the rank condition. The rounded formula gives an integral lower bound on $K$ that can be [checked with rational arithmetic](INTEGRALS.md).

[David Rosa’s endpoint argument, §1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md) supplies the block-placement gain $\zeta(2)$ and a coefficient of about $2.013$. It builds on his [work on short windows](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md). Our [earlier random-order bound](../PACKING.md) gave a coefficient above $2.45$. We keep the same block placement. We include the full placement argument to specify all limits.

## Placing the blocks

Write $X=n/m$ and use host steps $t$ in $[X/\log J,X]$. Let $w(t)$ be nonnegative and periodic before restriction to this interval, of period mean $\overline w$. We will ensure that
$$
 \sum_{\substack{1\le j\le J,\ j\mid d\\ X/\log J\le d/j\le X}} w(d/j)\le1
 \qquad(d\ge1). \tag{2}
$$
In each chain modulo $t$, take consecutive disjoint blocks of $m$ elements in increasing order. The shortest chain has $\lfloor n/t\rfloor$ elements, so there are at least $t\lfloor X/t\rfloor$ blocks. Each guarantees $A(m;k)$ hits. A progression of difference $d$ occurs in at most one block for this $t$, and only if $d=jt$ with $j\le J$. Thus (2) bounds the total charge on each progression by one. Taking $n\to\infty$ at fixed $m,k$ and using Riemann sums on each residue class of a period gives
$$
 \delta_k\ge \frac{A(m;k)}{m^2}\overline w
 \int_{1/\log J}^1 u\lfloor1/u\rfloor\,du .
$$
The integral tends to $\sum_{\ell\ge1}\int_0^{1/\ell}u\,du=\zeta(2)/2$. Also $(m-1)(m-k+1)/m^2=1+O(1/J)$ uniformly in $m,k$.

### Assigning the prime weights

Let $S$ be the set of primes at most $J$ dividing $t$ and $x_p=\log p/\log J$. Fix an integer $h\ge2$ and a mass floor $0<\alpha<1$. Set
$$
 N=\left\lceil(h+1)/\alpha\right\rceil,\qquad B=(2h)^N.
$$
Fix a separate tolerance $0<\tau<1$. Give $t$ zero weight if any of the following holds.

* Some prime at most $J$ divides $t$ to exponent at least two, or $|S|>h$.
* Some mass in $S$ is below $\alpha$, within $\tau$ of a reciprocal positive integer, or belongs to a pair in $S$ whose sum is within $\tau$ of one.
* Some nonzero integer coefficient vector supported on $S$ with entries of magnitude at most $B$ gives a linear combination of its masses of absolute value below $\tau$.

These are restrictions within individual sets. The empty set gets one. A remaining nonempty set gets $(1-\tau)w(S)$ using the [two rules](ROUND.md) with its masses. In particular with $s=\sum_{p\in S}x_p$ the unscaled weight is
$$
 w(S)=
 \begin{cases}
  1/(1+\lfloor 1/\min_{p\in S} x_p\rfloor),&
   x_p+x_q>1\ \text{for all distinct }p,q\in S,\\[3pt]
  \displaystyle\max_{1\le a_p\le2}
   \prod_{p\in S}\left(\frac{H x_p}{a_p(1+s)}\right)^{a_p},&
   \text{otherwise},\qquad H=\sum_{p\in S}a_p .
 \end{cases}
$$
The first rule includes singletons.

### The step constraint

Suppose (2) fails along a sequence $J\to\infty$. For each tested difference $d$ retain only the positive contributions. All candidate steps $t=d/j$ have the same part with primes above $J$. Their sets $S$ are distinct by the squarefree restriction. The totals $s$ differ by at most $\log\log J/\log J$ by the step interval. An empty set can only occur alone once this difference is less than $\alpha$. For each candidate, the product of the union primes omitted by that candidate divides $j\le J$. Hence the mass of the union outside it is at most one and there are at most $N$ distinct vertices.

Pass to a subsequence and relabel to use a single fixed family of sets with convergent masses. In the limit all sets have equal total and the union has at most one extra unit of mass. Labels in an individual set are distinct. The finite minor bound in [the rank lemma](../rank/RANK.md#label-criterion), with this $N,h,B$ and the excluded relations, gives the hereditary rank condition. The cuts also ensure that the weights converge to those given by the same rules. In the second rule the maximum of a continuous function over the fixed compact box is continuous. By [the replacement argument](ROUND.md) their unscaled total is at most one. After multiplying by $1-\tau$ this contradicts a limiting total of at least one.

### Mean and convergence

The prescribed weights before the interval restriction depend only on divisibility by $p,p^2$ for $p\le J$. The density of integers coprime to all these primes is $\rho_J=\prod_{p\le J}(1-1/p)\sim e^{-\gamma}/\log J$ by Mertens' product theorem. Relative to $\rho_J$ the density for any specified set $S$ with all exponents exactly one is $\prod_{p\in S}1/p$, by counting residues. By Mertens' prime sum theorem the measures $\sum_{p\le J}p^{-1}\delta_{x_p}$ on $[\alpha,1]$ converge weakly to $dx/x$ there.

For each size $r$ use the product measure divided by $r!$. Repeated primes may be given zero weight. For fixed $h,\alpha,\tau$ all discontinuities lie on sets of measure zero. As $\tau\downarrow0$ with $h,\alpha$ fixed, the excluded exact relations lie in finitely many hyperplanes and the reciprocal cuts remove only a null set. Next take $\alpha\downarrow0$ and finally $h\to\infty$. Nonnegativity and monotone convergence give the coefficient
$$
 K=\zeta(2)e^{-\gamma}\left(1+\sum_{r\ge1}
 \frac1{r!}\int_{(0,1]^r} w(x)\prod_{i=1}^r\frac{dx_i}{x_i}\right).
$$
The rounded part of this sum is explicitly finite in [the integral calculation](INTEGRALS.md). For the second rule, with $p_i=x_i/(1+s)$, the ratio to $r^r\prod_i p_i$ is at most
$$
 2^r\prod_i (1+H p_i)\le 6^r .
$$
Indeed $H\le2r$, $a_i\ge1$, $(H p_i)^{a_i-1}\le1+H p_i$, and AM–GM gives the last bound. For the unweighted term the integral divided by $r!$ is at most $r^r/(r!)^2$ by the [previous calculation](../rank/README.md#constants-and-order-of-limits), so the series converges.

For any coefficient strictly smaller than $K$ first choose $h$ large, then $\alpha$ small, then $\tau$ small for that fixed choice. Finally take $J$ sufficiently large. None of these choices requires $m,k$ apart from $J$, and the limit in $n$ always precedes them at fixed $m,k$. This proves uniformity. The [arithmetic check](check.py) certifies $K>2.961879$. It needs Python 3.10 or later and the standard library only.
