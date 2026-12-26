# A packing by sets of up to four primes

**elcontemplador · Erdős #1186 · 26 December 2026**

Count increasing monochromatic $k$-term arithmetic progressions in a two-colouring of $\{1,\ldots,n\}$. Let $A(n;k)$ be the minimum count and $\delta_k=\liminf_{n\to\infty} A(n;k)/n^2$. All logarithms are natural.

**Theorem.** For integers $m\ge k\ge3$ put $J=\lfloor(m-1)/(k-1)\rfloor$. Uniformly as $J\to\infty$,

$$
 \delta_k\ge (K-o(1))\frac{A(m;k)}{2(m-1)(m-k+1)\log J},
 \qquad K>2.72779.
$$

The main new step here is a polynomial bound for a family of sets with the same sum of labels. It has a finite verification for supports of size five through eleven. There is also [a shorter independent route](PAIRS.md) giving $K>2.5627$ without this finite search.

[David Rosa's endpoint argument, §1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md) already gives the block-placement gain $\zeta(2)$ and a coefficient of about $2.013$. It builds on his [bounds for short windows](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md). The [earlier note in this repository](../PACKING.md) used random orders of prime factors to raise the coefficient above $2.45$. This follow-up changes the divisor weights. The logarithmic loss remains. The order of magnitude of $\delta_k$ as $k$ grows is open.

## The polynomial inequality

We have a finite set of vertices with positive real labels $x_i$, and a family $\mathcal F$ of distinct subsets, called edges. Each has size two, three or four, and all have the same total label $s$. We impose the following genericity condition on each edge $S$. No nontrivial integer combination of its labels, with coefficients of absolute value at most $5^6$, vanishes. It is not assumed that labels in different edges are different or independent.

For $p_i\ge0$, $\sum p_i=1$, put
$$
 P_r=\sum_{S\in\mathcal F,\ |S|=r} r^r \prod_{i\in S}p_i,\qquad P=P_2+P_3+P_4.
$$

**Lemma.** $P\le1$.

Suppose the contrary and maximize this polynomial on the simplex. Choose a maximizer of minimum support and restrict to that support and the edges contained in it. Write $n$ for its size. Any two vertices lie in an edge. Otherwise one may put their combined probability on one of them without decreasing $P$, since at fixed sum the polynomial would be affine in the split. The labels on this support are therefore distinct.

All the derivatives $\partial P/\partial p_i$ are equal by variations inside the support. Multiplying by $p_i$ and summing shows their common value is
$$
 D=2P_2+3P_3+4P_4=4P-2P_2-P_3.
$$
Write $e_j$ for the elementary symmetric sums of the $p_i$. Each $(r-1)$-set occurs at most once as an edge of size $r$ with one vertex removed. Its missing label is determined by $s$. No such set can contain another edge, by positivity. In particular the two-edges form a matching. Let $U$ denote the total probability on their vertices, and let $z$ be the maximum sum of any two vertex probabilities.

Summing the derivatives, two-edges give $4U$, and three-edges give at most $27(e_2-P_2/4)$. For the four-edge terms remove from $e_3$ all the three-edges and all triples containing a two-edge. These exclusions are disjoint, and the latter have total weight at least $(1-z)P_2/4$. Thus with $b=256/27$,
$$
 4nP\le 4U+27e_2+256e_3+(n-b)P_3+
 (2n-27/4-64(1-z))P_2. \tag{1}
$$

### Large supports

Assume $n\ge12$. Since $n>b$ substitute $P_3\le P-P_2$ in (1). We get
$$
 (3n+b)P\le B+(n+b-27/4-64(1-z))P_2,\qquad
 B=4+27e_2+256e_3.
$$
Separating the two probabilities with sum $z$, we have
$$
 e_2\le\tfrac12-z^2/4,\qquad
 e_3\le \frac{z^2(1-z)}4+\frac{z(1-z)^2}2+\frac{(1-z)^3}6
 =\tfrac16-z^2/4+z^3/12 .
$$
If the last coefficient of $P_2$ is nonnegative, use $P_2\le P$. This requires
$$
 2n < B-27/4-64(1-z)\le
 -127/12+64z-\tfrac{128}3 z^2\le161/12
$$
by $z^3\le z^2$ and $e_2\le1/2$. This contradicts $n\ge12$. With that coefficient negative we need $3n+b<B$. When $z\ge1/2$ the two upper bounds for $e_2,e_3$ are decreasing and give $B\le45.146<36+b$. For $n\ge14$ no $z$ works. Indeed, maximizing each elementary symmetric sum at equal probabilities gives
$$
 B\le 4+\frac{27(n-1)}{2n}+\frac{256(n-1)(n-2)}{6n^2}<3n+b
$$
as is seen directly for $14,15,16$, and for $n\ge17$ already $4+27/2+256/6<3n+b$.

It remains to consider $n=12,13$ with $z<1/2$. Put $\tau=\sum_i p_i^2$.
The link of each vertex in the three-edges is a matching by uniqueness of the missing label. So $P_3\le(9/2)\tau$ by $p_i p_j\le (p_i^2+p_j^2)/2$, summing over all choices of a distinguished vertex. Maclaurin's inequalities give
$$
 e_2=(1-\tau)/2,\qquad e_3\le (n-2)e_2/(3n).
$$
The coefficient of $P_2$ in (1) is at most $-12$. To keep the saving when $U$ is large, add the squares of all sums on two-edges and the squares on unmatched vertices. This is $\tau+P_2/2$. By Cauchy applied to the vector of individual probabilities, replacing each probability in a matched pair by its pair sum divided by $\sqrt2$, we have
$$
 \tau+P_2/2\ \ge\ (1+(\sqrt2-1)U)^2/n.
$$
Consequently $4U-12P_2\le4-48/n+24\tau$. Indeed $4U-24(1+(\sqrt2-1)U)^2/n$ is increasing up to one for $n\ge12$.
Writing $a=27/2+128(n-2)/(3n)$, $d=9(n-b)/2$, (1) yields
$$
 4nP\le a+4-48/n-(a-d-24)\tau
 \le a+4-(a-d+24)/n <4n .
$$
Both final comparisons follow by substitution for $n=12,13$ and $\tau\ge1/n$.

### Small supports

The support must contain a four-edge unless it is just one edge. To see this in the absence of four-edges, suppose first that there is a two-edge $ij$ and other vertices. Every other vertex must form a three-edge with $i$ and separately with $j$. It cannot occur together with both. On the other vertices these two links give perfect matchings with respective fixed pair sums $x_j$ and $x_i$. Summing contradicts $x_i\ne x_j$. If all edges have size three then each link is a perfect matching with fixed pair sum $s-x_i$. Thus
$$
 \sum_{j\ne i}x_j=\tfrac{n-1}2(s-x_i)
$$
for every $i$. Subtracting two such equations gives $n=3$. A support of size at most four containing a four-edge has no other edge. Each family with one edge gives $P\le1$ by the arithmetic-geometric mean inequality.

For $5\le n\le11$, number the vertices from 1 through $n$ by increasing label. In the programs the indices are shifted down by one, and the length comparison accounts for the padding. The remaining finite statement is that no family satisfying our hypotheses and containing a four-edge can cover all pairs. It suffices to try subfamilies that cover the pairs. The four-edge need not belong to the chosen subfamily, as its role is to impose a rank bound on the full family. A search may stop as soon as every pair has been covered. We record here necessary tests, not sufficient conditions for label feasibility.

* Two edges cannot be comparable when their label indices are sorted from largest to smallest and padded with zeros. Strict dominance in at least one place forces different sums.
* For different edges $A,B$ the symmetric difference $A\triangle B$ cannot be contained in an edge $C$. Subtracting the sums on $A,B$ would give a nontrivial relation on $C$.
* Form a matrix with one row per chosen edge, consisting of its incidence vector followed by $1$. Its kernel contains the label vector with the coordinate $-s$ appended. The row rank must be unchanged on deleting the columns of any edge $S$ of the whole family. A drop in rank gives a row combination supported on $S$. More precisely, if the restricted matrix has rank $t$, choose $t$ rows and columns giving a nonzero minor there, and an additional row independent in the full matrix. Eliminate on those columns by determinants. The resulting nonzero row is zero everywhere outside $S$, and each coordinate is a signed minor of order $t+1$ of the full matrix. Such minors have magnitude at most $(\sqrt5)^{12}=5^6$ by the row norm bound. This contradicts genericity. In particular the full rank can never exceed $n-3$, since a four-edge must exist.

In [cover.py](cover.py) we use only the last consequence of the rank test. Row rank modulo two cannot exceed real rank, since any minor odd modulo two is a nonzero integer. At most $n-3$ pivots in $n+1$ columns means at least four vacant pivot slots.

The search starts with all candidate edges available and no pairs covered. Choose a still uncovered pair with the fewest options and try every available edge containing it. Within this loop, excluding the earlier options from later branches is valid by following the first option in any witness family. Deleting infeasible edges by the tests above preserves that branch. Each recursive step covers at least one new pair. When checking the cancellation rule for two selected edges $A,B$ and an available third $C$, the condition $A\triangle C\subseteq B$ is equivalent to $A\setminus B\subseteq C\subseteq A\cup B$. The code also tests the other two choices of containing edge.

| Vertices | Calls to the search | Covers passing all tests |
|---:|---:|---:|
| 5 | 14 | 0 |
| 6 | 33 | 0 |
| 7 | 103 | 0 |
| 8 | 677 | 0 |
| 9 | 5,288 | 0 |
| 10 | 47,505 | 0 |
| 11 | 525,947 | 0 |

The program raises an error if it finds even one cover or gets a different number of calls. A second implementation [independent.py](independent.py) orders edges differently. It replaces each label by the sum of its strictly positive successive increments and subtracts the first edge equation from all the others. This is an invertible change of variables, and eliminating the common sum reduces the permitted rank to $n-4$. The program eliminates with integer operations. Any resulting nonzero equation with coefficients of one sign is impossible. At coverage it tests whether the difference row space meets the span of the label forms of any chosen edge nontrivially. Such an intersection would violate the same minor test in the original coordinates. This implementation does not use cancellation or modular rank. For $n=5,\ldots,11$ it finds respectively 0, 1, 1, 6, 7, 181 and 693 covers before the last test. All 889 fail it.

This completes the finite part of the proof.

## Application to #1186

For completeness, here is the block argument. Write $X=n/m$ and use host steps $t$ in $[X/\log J,X]$. Let $w(t)$ be nonnegative and periodic before restriction to this interval, of period mean $\overline w$. We will ensure that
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

Let $S$ consist of the primes at most $J$ dividing $t$. Give $t$ zero weight unless the part of $t$ supported on those primes is squarefree and $|S|\le4$. Write $x_p=\log p/\log J$ and $s=\sum_{p\in S}x_p$.

Fix $0<\epsilon<1$. Require every mass to be at least $\epsilon$ and every nontrivial integer combination of the masses within $S$, with coefficients bounded in absolute value by $5^6$, to have absolute value at least $\epsilon$. For singleton sets also exclude masses within $\epsilon^2$ of any reciprocal positive integer. No such restriction is made across different sets. The empty set gets one. A remaining set of size $r\ge1$ has weight
$$
 (1-\epsilon)
 \begin{cases}
  1/\lfloor (1+s)/s\rfloor,&r=1,\\
  r^r\prod_{p\in S}\dfrac{x_p}{1+s},&2\le r\le4.
 \end{cases}
$$

To see that these weights obey the step constraint (2) for large $J$, suppose otherwise along a sequence tending to infinity. For a common test difference $d$ the retained candidates $t=d/j$, $1\le j\le J$, have the same part with primes above $J$. Their sets $S$ are distinct. The total masses of the candidate sets lie in an interval of length $\eta=\log\log J/\log J$. An empty candidate can only occur alone once $\eta<\epsilon$. The union outside each candidate has mass at most one since its prime product divides $j$. After passing to a subsequence and relabelling, one fixed family suffices as the union has at most $5/\epsilon$ vertices. We may suppose each vertex mass converges. The limiting family has common positive total $s$ on all members, union mass at most $1+s$, and the required genericity within each member. The unscaled weights are continuous at the limits by the singleton cut.

If there are $m_1$ singleton members, put $k_1=\lfloor(1+s)/s\rfloor$. Clearly $m_1\le k_1$. Larger members cannot use the singleton vertices. When larger members exist we have $m_1\le k_1-1$, and the sum of their weights before the factor $1-\epsilon$ is at most $(1-m_1s/(1+s))^2$ by normalizing the remaining vertex weights $p_i=x_i/(1+s)$ in the lemma. Indeed, if these weights sum to $\lambda$, then $\sum_{r=2}^4\lambda^r P_r(p/\lambda)\le\lambda^2$ since $0<\lambda\le 1-m_1s/(1+s)$. Thus the total before that factor is at most
$$
 \frac{m_1}{k_1}+\left(1-\frac{m_1s}{1+s}\right)^2
 \le \frac{m_1}{k_1}+\left(1-\frac{m_1}{k_1+1}\right)^2\le1
$$
in the mixed case, and the same bound of one is immediate with only singletons. This contradicts the limiting scaled total being at least one.

### Evaluating the mean

These weights before the interval restriction depend only on divisibility by $p$ and $p^2$ for the primes $p\le J$. The density of integers coprime to all these primes is $\rho_J=\prod_{p\le J}(1-1/p)\sim e^{-\gamma}/\log J$ by Mertens' product theorem. Relative to $\rho_J$ the density for a specified set $S$ of these primes with each exponent one is exactly $\prod_{p\in S}1/p$, by counting residues. By Mertens' prime sum theorem the measures $\sum_{p\le J}p^{-1}\delta_{x_p}$ restricted to $[\epsilon,1]$ converge weakly to $dx/x$ on this interval. For size $r$ the product measure must be divided by $r!$ to account for orders. For fixed positive $\epsilon$ all boundaries have measure zero, and as $\epsilon\downarrow0$ only finitely many hyperplanes of linear relations and countably many singleton cutoff points are lost. Monotone convergence applies. In the normalization relative to the rough density, the empty set and singletons contribute $1+L$, where
$$
 L=\sum_{j\ge1}\frac{\log(1+1/j)}{j+1}.
$$
The contribution of size $r\in\{2,3,4\}$ is
$$
 I_r=\frac{r^r}{r!}\int_{[0,1]^r}\frac{dx_1\cdots dx_r}{(1+x_1+\cdots+x_r)^r}
 =\frac{r^r}{r!(r-1)!}\int_0^\infty \frac{e^{-v}(1-e^{-v})^r}{v}\,dv.
$$
This follows by integrating the gamma integral for the reciprocal power. Expand the numerator as a sum of differences and integrate using $\int_0^\infty(e^{-v}-e^{-av})\,dv/v=\log a$ for $a>1$, which follows by integration over $1\le u\le a$ of $e^{-uv}$. Hence
$$
 I_2=2\log(4/3),\quad I_3=\tfrac94\log(32/27),\quad I_4=\tfrac{16}9\log(4096/3645).
$$
Taking $J\to\infty$ first and then $\epsilon\downarrow0$, we may use any constant strictly below
$$
 K=\zeta(2)e^{-\gamma}(1+L+I_2+I_3+I_4).
$$
Its numerical value is approximately $2.728$. No claim of optimality is intended.

### Checking the numbers

Run the following from this directory with Python 3.11 or later. All checks use only the standard library.

```sh
python -I -B cover.py
python -I -B independent.py
python -I -B coefficient.py
```

[coefficient.py](coefficient.py) certifies $K\ge 2.7277948941$ and checks the rational comparisons for $n\ge12$ in the lemma. It uses $\log(a/b)\ge2\sum_{j=1,3,\ldots,25} t^j/j$ with $t=(a-b)/(a+b)$ for $1<a/b\le2$. For the tail of $L$ after index $N=2048$, compare with $\sum_{i>N}1/(i+1)^2\ge 1/(N+2)$. With $h=200000$ and $H_h=\sum_{i\le h}1/i$, we use $e^{-\gamma}\ge h \exp(-H_h+1/(2(h+1)))$. Indeed
$$
 H_h-\log h-\gamma
 =\sum_{j\ge h}\int_j^{j+1}\left(\frac1u-\frac1{j+1}\right)du
 \ge \sum_{j\ge h}\frac1{2(j+1)^2}\ge\frac1{2(h+1)}.
$$
The checker rounds $H_h$ up and bounds $e^{-x}$ below by the odd Taylor polynomial of degree 17 at $-x/32$ raised to power 32, after checking positivity. The lower bound for $\zeta(2)$ uses the first $h$ terms and $1/(h+1)$. Every truncation to a fixed denominator goes in the direction required for a lower bound.
