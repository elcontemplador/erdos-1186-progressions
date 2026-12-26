# Packing short progressions inside long ones

Let $A(n;k)$ denote the minimum, over two-colourings of $[n]$, of the
number of monochromatic $k$-term arithmetic progressions. A progression
is a pair of integers $(a,d)$ with $a,d\ge1$ and $a+(k-1)d\le n$.
Write $\delta_k=\liminf_{n\to\infty} A(n;k)/n^2$.

**Theorem.** For integers $m\ge k\ge3$, uniformly as
$J=\lfloor(m-1)/(k-1)\rfloor\to\infty$,

$$
\delta_k\ \ge\ (K-o(1))\,
\frac{A(m;k)}{2(m-1)(m-k+1)\log J},\qquad K>2.45.
$$

In particular, for $m=W_2(k)$, the first length with $A(m;k)>0$, one
may use $1$ in the numerator in place of $A(m;k)$. Here $J$ tends to
infinity since a random colouring of $\lfloor 2^{k/3}\rfloor$ points
has expected count less than one for large $k$.

**Comparison.** [David Rosa's endpoint argument, Section 1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md)
(22 December 2026) already gives the block-placement gain $\zeta(2)$
uniformly for general $m,k$. His coefficient $\zeta(2)Ce^{-\gamma}$
is approximately $2.013$. It incorporates his [earlier Theorem 1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md)
with coefficient $Ce^{-\gamma}\simeq1.2238$. We retain the restricted
range of host steps and the placement gain. Our contribution is the
choice of divisor weights by exponential clocks and the use of
unsuccessful permutations. This raises the coefficient by a factor
of at least $1.217$, or about $22\%$, over the endpoint argument.
The logarithmic loss remains. Rosa's Theorem 2 limits the order obtainable
from weighted packings of this kind. This leaves the order of $\delta_k$
as $k$ grows open.

All logarithms are natural. We take $n\to\infty$ first for fixed $m,k$.

## 1. Disjoint blocks for each step

Let $R=\log J$, $X=n/m$. Consider $X/R\le t\le X$ with a nonnegative
weight $w(t)$, periodic before the interval restriction. We need

$$
\sum_{\substack{j\mid d,\ 1\le j\le J\\ X/R\le d/j\le X}} w(d/j)\ \le\ 1
\qquad (d\ge1). \tag{1}
$$

For each $t$, read $[n]$ in its $t$ residue chains in increasing order.
Cut each chain into consecutive disjoint blocks of $m$ elements and a
possible leftover. Each chain contains at least $\lfloor n/t\rfloor$
elements, giving at least $t\lfloor X/t\rfloor$ blocks in total.
Each block contains at least $A(m;k)$ monochromatic progressions.
For this step a given progression of difference $d$ can occur in at
most one block, and only if $d=jt$ with $1\le j\le J$. Thus (1) gives

$$
A(n;k)\ \ge\ A(m;k)\sum_{X/R\le t\le X} w(t)t\lfloor X/t\rfloor.
$$

Write $\overline w$ for the period mean. Taking Riemann sums in each
residue class of a period gives

$$
\delta_k\ \ge\ \frac{A(m;k)}{m^2}\overline w
   \int_{1/R}^1 u\lfloor1/u\rfloor\,du .
$$

As $J\to\infty$, the integral tends to $\sum_{j\ge1}\int_0^{1/j}u\,du=
\zeta(2)/2$. Also $(m-1)(m-k+1)/m^2=1+O(1/J)$.

## 2. Step weights

Fix $0<\varepsilon<1/4$ and take $J$ sufficiently large in terms of it.
Write $\eta=\log R/\log J<\varepsilon/32$. For primes $p\le J$ use masses $x_p=\log p/\log J$.
A step $t$ gets zero weight unless the part with prime factors at most $J$
is squarefree. Write $S$ for the set of its primes. Require that their
masses are all at least $\varepsilon$ and any two differ by at least
$\varepsilon$. Exclude masses within $6\eta$ of any $1/i$, $i\ge1$ an integer.

For $D>0$ put

$$
W_D(S)=\int_0^\infty D e^{-Du}\prod_{p\in S}(1-e^{-x_pu})\,du.
$$

For $|S|\ge 2$, group the possible last two elements of $S$ into
unordered pairs of masses $a<b$. With $F$ the set of other elements, put

$$
P_D(S;a,b)=W_{D+a+b}(F)\frac{ab}{D+a+b}
          \left(\frac1{D+a}+\frac1{D+b}\right).
$$

Define
$$
G(a,b)=\frac{1+a}{(2+a+b)(1+b-a)},\qquad
h(a,b)=\frac12-a\lfloor1/a\rfloor\left(\frac12-G(a,b)\right).
$$

These satisfy $0<G\le h\le1/2$ since $a<b$. For retained steps use the following weights.

* For the empty set use $1$.
* For a singleton of mass $x$ use $(1-10\eta/\varepsilon)/(1+\lfloor 1/x\rfloor)$.
* For $|S|\ge2$ use
  $\sum_{a<b} (1+h(a,b)-10\eta/\varepsilon)P_{1+4\eta}(S;a,b)$,
  summed over pairs in $S$.

These rules depend only on divisibility by $p$ and $p^2$ for all
primes $p\le J$, apart from the restriction on the size of the step.

## 3. A packing proof by swapping neighbours

Fix $d$ in (1). Call the retained sets there candidates. Their steps
have the same part supported on primes above $J$ since $j\le J$.
So the candidates are distinct, and their total masses lie in a common
closed interval $I$ of length $\eta$ since the steps vary by a factor
at most $R$. In the union of the candidates, the sum of masses outside
each $S$ is at most $1$. Indeed the corresponding product divides $d/t$.
An empty candidate can only occur alone. If there are no candidates
or the only one is empty, (1) is immediate.

Let $B_0$ be the minimum outside mass over the family, now assumed nonempty. Add
artificial elements of total mass $E=1-B_0+3\eta$, belonging to no candidate.
Use $\lceil4E/\varepsilon\rceil$ equal parts, so each has mass at most
$\varepsilon/4$. A single part has mass at least $3\eta$, and if
there are several, each has mass at least $\varepsilon/8>2\eta$.
They are distinct elements despite their equal masses.
Now for every candidate its outside mass $B$ satisfies
$1+3\eta\le B\le 1+4\eta$. Every element has mass greater than $2\eta$.

Order all elements by independent exponential clocks with rates their masses.
At any stage the probability of choosing a given next element is its mass
divided by the total mass remaining. A permutation succeeds if some prefix,
regarded as a set, is a candidate. At most one prefix can even have mass in
$I$. The probability of success with $S$ is $W_B(S)$, by conditioning on
the earliest clock outside $S$. This is at least $W_{1+4\eta}(S)$ by
monotonicity in the outside rate.

**A shorter version.** Taking just $w(t)=W_{1+4\eta}(S)$ for all retained
sets already proves (1), by disjointness. Its mean relative to the rough
density tends to $T(0)$ under the limiting argument of Section 4 with the
empty and linear terms included. This alone gives a coefficient
$\zeta(2)e^{-\gamma}T(0)>2.15$. The following refinement gives $K>2.45$.

We use some probability of the unsuccessful permutations too. For a success
of size $r$ interchange positions $r$ and $r+1$ when the two masses differ
by more than $\eta$. The new permutation fails. Its prefix of size $r$
has moved out of $I$, and all the other prefix masses are unchanged.
If the first prefix strictly above $I$ in a failure has size $j$, the only
possible sources are successes of sizes $j$ and $j-1$. For each size there
is at most one source, by reversing the swap.

Assign the probability of each such failure to its sources. If there is
one source it receives the whole amount. If there are two, the failure has the local form

$$
   (\ldots,x,y,z,\ldots)
$$

with $y$ at position $j$. The sources have consecutive portions
$(y,x,z)$ for the shorter success and $(x,z,y)$ for the longer one.
The two successful prefix sums give $|y-x-z|\le\eta$. The shorter
success went below $I$ under its swap, the longer went above.
Give the shorter source fraction $(1+z)/2$ and the longer source fraction
$(1-z)/2$ of the probability of this failure. All masses are at most
one. No probability is used twice.

For later use, consider a success ending with mass $b$, followed by an
outside element of mass $c$. The ratio of the probability of the swapped
order to the original order is $B/(B+b-c)$, by the two successive
selection probabilities. For a downward swap the credit relative to the
success probability is at least $(1-\eta)/2$. Indeed for a unique source
the ratio is at least $1/2$, and with two sources $b-c\le z+\eta$,
so the relative credit is at least $(1+z)/(2(1+z+\eta))$.

### Successes of size at least two

Group successes by $S$, the order of its first $r-2$ elements, its last
unordered pair $a<b$, and the first outside element of mass $c$.
Conditional on the initial order the probabilities of the two endings
$(a,b,c)$ and $(b,a,c)$ are

$$
P_{ab}=\frac{abc}{(B+a+b)(B+b)B},\qquad
P_{ba}=\frac{abc}{(B+a+b)(B+a)B}.
$$

Later elements can be summed out. The following estimates apply also
if the number of sources depends on the later order. Write
$u=P_{ab}/(P_{ab}+P_{ba})=(B+a)/(2B+a+b)$. Compare the assigned
failure probability to the combined success probability.

1. **$c$ within $\eta$ of one selected mass $a$ or $b$.** Only one
   of the two swaps is available, by separation. The corresponding
   failure has a unique source. For example, if $|c-a|\le\eta$, the
   swap from $(a,b,c)$ to $(a,c,b)$ is downward. Our success
   is therefore already the shorter possible source. A longer source
   would contain both elements of masses $a,c$, contrary to separation.
   If $|c-b|\le\eta$, the available swap from $(b,a,c)$ to $(b,c,a)$
   is upward. A shorter source would require $|c-b-a|\le\eta$,
   impossible since $a>2\eta$.
   When $c$ is close to $a$ we thus obtain at least

   $$
   u\frac B{B+b-c}
   \ \ge\ \frac{1+a}{2+a+b}\frac1{1+b-a+\eta}
   \ \ge\ G(a,b)-\eta .
   $$

   When $c$ is close to $b$ the swap is upward with full credit and
   $1-u\ge1/2$, so we obtain at least $1/2$.

2. **$|c-a-b|>\eta$ and neither close.** Both swaps are available.
   A downward swap earns at least $(1-\eta)/2$ of the corresponding
   success probability. An upward swap has only one source, since the
   relation for two sources would give $|c-a-b|\le\eta$. Its ratio
   exceeds one.

3. **$|c-a-b|\le\eta$.** Both swaps are upward. The failure ending in
   $(a,c,b)$ receives a share at least $(1-b)/2$ for the original
   success, and similarly $(1-a)/2$ for the other order. As $c\le1$,
   we have $a,b\le1-\varepsilon/2$. Thus

   $$
   \frac B{B+b-c}\ge\frac1{1-a+5\eta}
     \ge \frac{1-10\eta/\varepsilon}{1-a}
   $$

   with the corresponding bound for the other order after swapping
   $a,b$. Write $v=(1-b)/(1-a)\le1$. As $u\le1/2$, the relative
   credit for the two orders together is at least

   $$
   \frac{1-10\eta/\varepsilon}{2}
   \left(uv+(1-u)/v\right)
   \ \ge\ \frac{1-10\eta/\varepsilon}{4}(v+1/v)
   \ \ge\ \frac12-5\eta/\varepsilon.
   $$

The conditional law of the first outside element assigns it probability
$c/B$ in either order. If $v$ outside elements have masses within
$\eta$ of $a$, then $v(a-\eta)\le1+4\eta$. Thus $v\le\lfloor1/a\rfloor$,
since otherwise $1/v<a\le1/v+5\eta$, in an excluded interval. Their
total probability is at most $a\lfloor1/a\rfloor+\eta/\varepsilon$.
Writing $p$ for this probability, cases 1 to 3 give relative credit
at least
$$
\frac12-p(1/2-G(a,b))-p\eta-5\eta/\varepsilon
\ \ge\ h(a,b)-10\eta/\varepsilon.
$$
Here $p\eta$ is the loss from case 1. The error in replacing $p$
by $a\lfloor1/a\rfloor$ costs at most $\eta/(2\varepsilon)$ since
$0\le 1/2-G\le1/2$, and $p\eta\le\eta$.

Summing over all earlier orders and all outside elements gives success
probability $P_B(S;a,b)$ for the unordered last pair. In fact all of
$F$ must precede the pair and the outsiders, which has probability
$W_{B+a+b}(F)$, and then the two selected elements must come next.
Since $P_D$ is decreasing in $D$, the success and its share of failures
together cover the stated step weight.

### Singletons

If there are no singleton candidates the packing proof is complete.
Suppose there are $s\ge1$ singleton candidates. Their masses all have the
same $\ell=\lfloor 1/x\rfloor$ by the exclusions. Since the other $s-1$
singleton masses sum to at most one, $s\le\ell+1$. If there are only
singletons this proves (1) directly. Otherwise no nonsingleton can contain
a singleton element, by the width of $I$. All $s$ singleton elements are
therefore outside a nonsingleton candidate, so $s\le\ell$.

Fix a singleton of mass $x$. The total mass is $D=x+B$. Write $Q$ for
the mass outside all singleton elements. Each element counted by $Q$
has mass $c<x-\eta$. Indeed it is artificial or belongs to a candidate
with at least one other element. Conditional on the singleton coming
first, the second element comes from this group with probability $Q/B$.
Applying the downward swap estimate, we receive, including the original
success, a probability of at least

$$
\frac{x}{D}\left(1+\frac{(1-\eta)Q}{2B}\right).
$$

We have $D\le1+x+4\eta$ and
$Q\ge1-(\ell-1)x-\ell\eta$. In particular the last display is at least

$$
(1-10\eta/\varepsilon)\,g_\ell(x),\qquad
g_\ell(x)=\frac{x}{1+x}\left(1+\frac{1-(\ell-1)x}{2}\right).
$$

Indeed $x/D\ge(1-4\eta)x/(1+x)$ and
$(1-\eta)Q/B \ge 1-(\ell-1)x-(\ell+5)\eta$, with $\ell\le1/\varepsilon$.
On $[1/(\ell+1),1/\ell]$ the derivative of
$g_\ell$ is $(3-(\ell-1)x(2+x))/(2(1+x)^2)>0$,
and $g_\ell(1/(\ell+1))=1/(\ell+1)$.

This proves that all requested weights fit within the unit probability
space, establishing (1).

## 4. Mean weight

The density of steps with no prime factor at most $J$ is
$\rho_J=\prod_{p\le J}(1-1/p)\sim e^{-\gamma}/\log J$ by Mertens'
product theorem. Relative to $\rho_J$, the density for a specified set
$S$ with each exponent one is exactly $\prod_{p\in S}1/p$, by the Chinese
remainder theorem.

For fixed $\varepsilon$ and fixed cardinality $r$, Mertens' prime sum
theorem gives the limiting measure $dx/x$ on $[\varepsilon,1]$ for
$\sum_{p\le J}p^{-1}\delta_{x_p}$ restricted to this interval. In the
$r$-fold product the separation cut has boundary of measure zero, and
the extra exclusions around the finitely many relevant $1/i$ shrink
to null sets. Divide ordered tuples by $r!$. The factors $W_{1+4\eta}$
converge uniformly to $W_1$ here, for example by dominated convergence
of the exponential density in $L^1$. The same applies with the additional
rate $a+b$ in both expressions and thus to $P_D$ as $D\to1$. The floor
in $h$ has only a null set of discontinuities.

We may first keep only finitely many cardinalities, let $J\to\infty$,
then let $\varepsilon$ decrease to zero and the truncation increase to
infinity. All discarded contributions are nonnegative. Diagonals have
zero measure. The limiting singleton contribution relative to $\rho_J$ is

$$
L=\sum_{\ell=1}^{\infty}\frac{\log(1+1/\ell)}{\ell+1}.
$$

Define
$$
H(t)=\int_0^t\frac{1-e^{-v}}v\,dv,\qquad
T(s)=\int_0^\infty \exp(-(1+s)u+H(u))\,du \quad(s\ge0).
$$
These are finite since $H(t)\le 1+\max\{0,\log t\}$ for $t>0$.
Summing $P_1(S;a,b)$ over the possible last pairs gives $W_1(S)$,
by the same ordering argument with total outside rate one. Thus the
contribution before the extra credit for sets of size at least two is

$$
A=\sum_{r=2}^{\infty}\frac1{r!}\int_0^\infty e^{-u}
        \left(\int_0^1\frac{1-e^{-ux}}x\,dx\right)^r du
 = T(0)-1-\log 2 .
$$

Indeed the inner integral equals $H(u)$ and the linear term in the
exponential series integrates to $\int_0^1 dx/(1+x)=\log 2$.
All the exchanges are valid by nonnegativity.

For the additional credit, choose the last two masses $0<a<b<1$
and sum over the other elements $F$. For sets of size $r$ the
$r(r-1)$ choices for the ordered labels of $a,b$ leave a factor
$1/(r-2)!$. The factors $1/a,1/b$ from the density cancel the
numerator $ab$ of $P_1(S;a,b)$. Summing
$W_{1+a+b}(F)/(1+a+b)$ with the remaining product measures and
factorials gives $T(a+b)$ by the exponential series, now including
$F=\varnothing$. The extra contribution is therefore

$$
E=\int_{0<a<b<1} T(a+b)
   \left(\frac1{1+a}+\frac1{1+b}\right)h(a,b)\,da\,db.
$$

The empty set contributes one. Thus $\log J$ times the available mean
weight has lower limit at least $e^{-\gamma}(1+L+A+E)$, in the sense
that any fixed smaller constant holds for all large $J$ with suitable
fixed cuts. Section 1 proves the theorem with

$$
K=\zeta(2)e^{-\gamma}(1+L+A+E).
$$

## 5. A rational certificate for the decimal

The [rational checker](packing_check.py) uses integers and rational arithmetic.
It gives $K\ge 2.4518163386$. Here are the rounding arguments.

* For $n=32768$, use $e^{-\gamma}\ge n\exp(-\sum_{j\le n}1/j)$ and
  $\zeta(2)\ge\sum_{j\le n}1/j^2+1/(n+1)$. For $L$ after $i=2048$,
  bound each summand below by $1/(i+1)^2$ and use the integral test.
  Both bounds on $\log(1+1/i)$ follow by expanding
  $2\operatorname{arctanh}(1/(2i+1))$ with a geometric tail estimate.
* For $H(t)=\int_0^t(1-e^{-v})\,dv/v$, integration of the Taylor upper
  polynomial of degree 80 for $e^{-v}$ gives a lower bound. On $[0,16]$
  split into cells of length $1/64$. Since $H'(t)=\int_0^1 e^{-st}\,ds$
  decreases, $H(u)$ dominates its chord on each cell. Thus the cell
  average of $\exp(H(u)-(1+s)u)$ is at least the exponential of the average
  of the two lower endpoint values of $H(u)-(1+s)u$, by Jensen's inequality.
  For each cell, increasing $s$ by $1/240$ multiplies the exponential
  by a fixed positive ratio, which we also round down.
  Discard the positive tail. An odd Taylor polynomial of degree 19 at
  $-x/32$ raised to power 32 bounds $e^{-x}$ below after checking
  that the polynomial is positive. Both Taylor inequalities follow from
  the sign of the Lagrange remainder on the nonpositive axis.
* Every shortening to a fixed denominator rounds in the indicated
  direction. The final comparison with $245/100$ is rational.

Here are the additional details for $E$. Its integrand simplifies to

$$
\frac{T(a+b)}{(1+b)(1+b-a)}
\left[1+(1-a\lfloor1/a\rfloor)(b-a)\frac{3+a+b}{2(1+a)}\right].
$$

Use a square mesh of size $1/n$ with $n=240$. For zero-based cell
indices $i\le j$ the cell in the integration region is a full square
or, when $i=j$, a half-square. On each cell bound $b-a$ below by
$\max(0,j-i-1)/n$, and $1-a\lfloor1/a\rfloor$ below by zero if $i=0$
and by $\max(0,1-(i+1)\lfloor n/i\rfloor/n)$ otherwise.

With these two factors fixed, the resulting integrand is convex.
Indeed $T$ is log-convex by Hölder's inequality and reciprocal positive
affine functions are log-convex. Expand $3+a+b=1+(1+a)+(1+b)$ to write
the integrand as a sum of nonnegative multiples of products of these
functions. Jensen now bounds the cell average below by evaluation at
the centroid, where $a+b=(i+j+1)/n$ even for a half-square.
For the comparison with [Rosa's general consequence](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md),
both $\zeta(2)$ and $e^{-\gamma}$ cancel. In our notation
$$
C=15/8-\tfrac14\log(3/2)-\tfrac18\log(4/3)+L-\tfrac12\log 2.
$$
The rational checker compares $1+L+A+E$ from below with
$1.217 C$ from above. For an upper bound on $L$ after $i=N$ we use the telescoping
tail $\sum_{i>N}1/(i(i+1))=1/(N+1)$.
