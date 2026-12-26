# Arbitrarily many prime labels and a bound for monochromatic progressions

**elcontemplador · 26 December 2026 · Partial result on [Erdős #1186](https://erdosproblemaday.com/problem/1186)**

Let $A(n;k)$ denote the least number of monochromatic increasing arithmetic progressions of length $k$ in a two-colouring of $\{1,\dots,n\}$. Each is counted once by its first term and positive difference. Set $\delta_k=\liminf_{n\to\infty} A(n;k)/n^2$. All logarithms are natural.

**Theorem.** For integers $m\ge k\ge3$ let $J=\lfloor(m-1)/(k-1)\rfloor$. Uniformly as $J\to\infty$,
$$
\delta_k\ge (K-o(1))\frac{A(m;k)}{2(m-1)(m-k+1)\log J},
\qquad K>2.866035 .
$$
We still lose a logarithmic factor in this comparison. The order of magnitude of $\delta_k$ as $k$ grows remains open.

The new step is a [rank inequality for set polynomials](RANK.md), proved by a covariance trace estimate and a third derivative. It includes unequal set sizes. This removes the enumeration of set families from the [four-label argument](../labels/FOUR_LABELS.md) and lets the maximum number of distinct primes grow without bound after the other limits. The numerical constant can already be certified using sets of at most sixteen primes.

[David Rosa’s endpoint argument, §1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md) supplies the block-placement gain $\zeta(2)$ and a coefficient of about $2.013$. It builds on his [work on short windows](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md). Our [earlier random-order bound](../PACKING.md) gave a coefficient above $2.45$. Here only the divisor weights change from the four-label version. We include the full placement argument to specify all limits.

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

### Choosing the weights

Let $S$ consist of the primes at most $J$ dividing $t$. Fix an integer $h\ge2$. Give $t$ zero weight unless the part of $t$ supported on those primes is squarefree and $|S|\le h$. Write $x_p=\log p/\log J$ and $s=\sum_{p\in S}x_p$.

Fix $0<\epsilon<1$. Require every mass to be at least $\epsilon$ and every nontrivial integer combination of the masses within $S$, with coefficients bounded in absolute value by $B_h$ from the [rank lemma](RANK.md), to have absolute value at least $\epsilon$. For singleton sets also exclude masses within $\epsilon^2$ of any reciprocal positive integer. Set the weight to zero if any of the exclusions applies. No such restriction is made across different sets. The empty set gets one. A remaining set of size $r\ge1$ has weight
$$
 (1-\epsilon)
 \begin{cases}
  1/\lfloor (1+s)/s\rfloor,&r=1,\\
  r^r\prod_{p\in S}\dfrac{x_p}{1+s},&2\le r\le h.
 \end{cases}
$$

To see that these weights obey the step constraint (2) for large $J$, suppose otherwise along a sequence tending to infinity. For a common test difference $d$ the retained candidates $t=d/j$, $1\le j\le J$, have the same part with primes above $J$. Their sets $S$ are distinct. The total masses of the candidate sets lie in an interval of length $\eta=\log\log J/\log J$. An empty candidate can only occur alone once $\eta<\epsilon$. The union outside each candidate has mass at most one since its prime product divides $j$. After passing to a subsequence and relabelling, one fixed family suffices as the union has at most $(h+1)/\epsilon$ vertices. We may suppose each vertex mass converges. The limiting family has common positive total $s$ on all members, union mass at most $1+s$, and the required genericity within each member. The unscaled weights are continuous at the limits by the singleton cut.

If there are $m_1$ singleton members, put $k_1=\lfloor(1+s)/s\rfloor$. Clearly $m_1\le k_1$. Larger members cannot use the singleton vertices. When larger members exist we have $m_1\le k_1-1$, and the sum of their weights before the factor $1-\epsilon$ is at most $(1-m_1s/(1+s))^2$ by normalizing the remaining vertex weights $p_i=x_i/(1+s)$ in the rank lemma. Write $P_r$ for the part of (1) in the rank lemma from edges of size $r$. If these weights sum to $\lambda$, then $\sum_{r=2}^h\lambda^r P_r(p/\lambda)\le\lambda^2$ since $0<\lambda\le 1-m_1s/(1+s)$. Thus the total before that factor is at most
$$
 \frac{m_1}{k_1}+\left(1-\frac{m_1s}{1+s}\right)^2
 \le \frac{m_1}{k_1}+\left(1-\frac{m_1}{k_1+1}\right)^2\le1
$$
in the mixed case. For the last step use convexity on $0\le m_1\le k_1-1$, with $4k_1\le(k_1+1)^2$ at the upper endpoint. The same bound of one is immediate with only singletons. This contradicts the limiting scaled total being at least one.

### Evaluating the mean

These weights before the interval restriction depend only on divisibility by $p$ and $p^2$ for the primes $p\le J$. The density of integers coprime to all these primes is $\rho_J=\prod_{p\le J}(1-1/p)\sim e^{-\gamma}/\log J$ by Mertens' product theorem. Relative to $\rho_J$ the density for a specified set $S$ of these primes with each exponent one is exactly $\prod_{p\in S}1/p$, by counting residues. By Mertens' prime sum theorem the measures $\sum_{p\le J}p^{-1}\delta_{x_p}$ restricted to $[\epsilon,1]$ converge weakly to $dx/x$ on this interval. For size $r$ the product measure must be divided by $r!$ to account for orders. For fixed positive $\epsilon$ all boundaries have measure zero, and as $\epsilon\downarrow0$ only finitely many hyperplanes of linear relations and countably many singleton cutoff points are lost. Monotone convergence applies. In the normalization relative to the rough density, the empty set and singletons contribute $1+L$, where
$$
 L=\sum_{j\ge1}\frac{\log(1+1/j)}{j+1}.
$$
The contribution of size $2\le r\le h$ is
$$
 I_r=\frac{r^r}{r!}\int_{[0,1]^r}\frac{dx_1\cdots dx_r}{(1+x_1+\cdots+x_r)^r}
 =\frac{r^r}{r!(r-1)!}\int_0^\infty \frac{e^{-v}(1-e^{-v})^r}{v}\,dv.
$$
This follows by integrating the gamma integral for the reciprocal power. Expand the numerator as a sum of differences and integrate using $\int_0^\infty(e^{-v}-e^{-av})\,dv/v=\log a$ for $a>1$, which follows by integration over $1\le u\le a$ of $e^{-uv}$. Hence
$$
 I_2=2\log(4/3),\quad I_3=\tfrac94\log(32/27),\quad I_4=\tfrac{16}9\log(4096/3645).
$$

### Constants and order of limits

For each fixed $h$ the coefficient obtained after $J\to\infty$ and then $\epsilon\downarrow0$ is
$$
 K_h=\zeta(2)e^{-\gamma}\left(1+L+\sum_{r=2}^h I_r\right).
$$
All cutoffs used to exclude integer relations depend only on $h$. The limit $K=\lim_{h\to\infty}K_h$ is finite. Indeed $(1-e^{-v})/v\le1$ in the integral gives
$$
 I_r\le\frac{r^r}{r!(r-1)!}\int_0^\infty e^{-v}(1-e^{-v})^{r-1}\,dv
 =\frac{r^r}{(r!)^2}.
$$
Successive majorants have ratio at most $e/(r+1)$. For any coefficient below $K$, first choose a fixed $h$ admitting it, then a fixed small enough $\epsilon$, and finally take $J$ sufficiently large. The finitely many parameters are independent of $m,k$ apart from $J$. The inner limit in $n$ always takes place for fixed $m,k$. This proves the claimed uniform asymptotic inequality.

### An integer check

Run `python -I -B rank_check.py` in this directory with Python 3.10 or later. [The checker](rank_check.py) uses the standard library only. It proves $K_{16}\ge2.866035517212$. The discrepancy from the numerical estimate $K\approx2.8660356843$ comes from truncation and rounding.

For the rational lower bound on $I_r$ we use
$$
 \int_0^\infty\frac{e^{-v}(1-e^{-v})^r}{v}\,dv
 =\sum_{i=1}^r(-1)^{i+1}\binom{r-1}{i-1}\log\frac{i+1}{i}.
$$
This follows by expanding $(1-e^{-v})^{r-1}$, leaving a difference of two exponentials. With $t=1/(2i+1)$ retain the odd powers through 35 in $2\sum_{j\ge1,\ j\ {\rm odd}} t^j/j$ and bound the remaining positive tail by $2t^{37}/(37(1-t^2))$. For negative coefficients use the upper bound. Bound the tail of $L$ after $m_0=2048$ by $\sum_{i>m_0}1/(i+1)^2\ge 1/(m_0+2)$ from below.

Finally for $b=200000$ let $H_b$ be the harmonic sum. Then
$$
 H_b-\log b-\gamma
 =\sum_{j\ge b}\int_j^{j+1}\left(\frac1u-\frac1{j+1}\right)du
 \ge\sum_{j\ge b}\frac1{2(j+1)^2}
 \ge\frac1{2(b+1)}.
$$
Hence $e^{-\gamma}\ge b\exp(-H_b+1/(2(b+1)))$. The checker rounds $H_b$ up and bounds $e^{-x}$ from below with the degree-21 Taylor polynomial at $-x/32$ raised to power 32 after a positivity check. For $\zeta(2)$ it uses the first $b$ terms and $1/(b+1)$. All fixed-denominator roundings are directed.
