# A packing from complementary pairs

Here is a separate proof for the general coefficient of [the main note](FOUR_LABELS.md). It gives $K>2.5627$ without searching over finite families. Its main step is an induction on set size. The only computation needed for the decimal is a rational lower bound on an integral.

## Finite lemma

Let a finite set of vertices have positive masses $x_i$, with total at most $T$. A family consists of distinct subsets of the same total mass $s>0$. No subset uses two equal masses. For sets of cardinality at least two define
$$
 V_T(\{i,j\})=\frac{4x_ix_j}{T^2},\qquad
 V_T(S)=\sum_{i\in S}\frac{x_i}{T}\,V_{T-x_i}(S-\{i\})
 \quad(|S|\ge 3).
$$
For $T\ge U\ge s$, $V_T(S)\le (U/T)^2 V_U(S)$, by the recurrence or its expansion. The claim is that the sum of $V_T$ over all members of cardinality at least two is at most one. By scaling the parameter to the actual total mass this implies the bound $(U/T)^2$ if the available vertices have mass at most $U$.

Induct on the largest cardinality, ignoring singletons. Partition the vertices involved in pairs into groups by the unordered pair of masses $a,b$ with $a+b=s$. Include all copies of these two masses, whether or not they occur in a recorded pair. Groups are disjoint by uniqueness of the complement. Larger members contain at most one vertex from each group. They cannot take two of a kind, and taking both kinds would already give mass $s$.

For a vertex outside such groups, the terms of the recursion starting there sum to at most $x_i/T$, by the induction hypothesis after deleting that vertex and retaining the relevant remainders. For a group with total masses $Tu,Tv$ on its two sides, put $h=u+v$. The pairs in the group contribute at most $4uv$. The recursive terms starting at vertices on the first side together cost at most
$$
 \sum_{i\text{ on first side}}\frac{x_i}T
 \left(\frac{T(1-h)}{T-x_i}\right)^2
 \le u\left(\frac{1-h}{1-u}\right)^2.
$$
Indeed, the remainders are supported entirely outside the group. Use the same estimate with $v$ on the other side. The total including pairs is at most $h$. To see this, subtract the two bounds for recursive terms from $h$ and divide by $uv$. The result is $f(u)+f(v)$ for
$$
 f(t)=\frac1{1-t}+\frac{1-h}{(1-t)^2}.
$$
By convexity this is at least $2f(h/2)\ge4$ since $h(1-h)\ge0$. This proof includes the pair-only case with the absent recursive terms simply zero. Summing over groups and other vertices proves the claim.

For $T=1+s$, give a singleton weight $1/k$, $k=\lfloor T/s\rfloor$. With $m$ singletons one has $m\le k$. If no larger member exists the claim follows. Otherwise $m\le k-1$ and the remaining vertices have mass at most $T-ms$. The total is bounded by
$$
 \frac{m}{k}+(1-ms/T)^2\le
 \frac m k+\left(1-\frac{m}{k+1}\right)^2\le1
$$
using $m\le k-1$.

## Applying the lemma

Keep the same host interval, prime masses and block-placement proof as in [the earlier note](../PACKING.md), including David Rosa's earlier gains. Fix $0<\epsilon<1$ and an integer cap $M$. For a host step $t$ require its full part supported on primes at most $J$ to be squarefree. Let $S$ be its set of prime divisors at most $J$ and require at most $M$ members, all masses at least $\epsilon$ and separated in pairs by at least $\epsilon$. As before the mass of $p$ is $\log p/\log J$. Stay a fixed distance $\epsilon^2$ from each reciprocal positive integer if the set is a singleton. The empty set gets one. A nonempty set $S$ of mass $s$ uses the formula above with $T=1+s$, multiplied by $1-\epsilon$.

Here is why very close candidate masses suffice. If the weight bound failed for arbitrarily large $J$, take a sequence of such violations. For a common test difference $d$, the candidate host steps $t=d/j$ with $1\le j\le J$ have the same part with primes above $J$. Their sets $S$ are distinct and have totals in an interval of length $\eta=\log\log J/\log J$. An empty candidate can only occur alone once $\eta<\epsilon$. The union outside any candidate has mass at most one. The number of vertices is at most $(M+1)/\epsilon$, so after passing to a subsequence and relabelling one fixed family suffices, with all vertex masses convergent. Its members have one common positive mass $s$ in the limit and total available mass at most $1+s$. Within a member all masses stay distinct. The singleton cutoff keeps its floor continuous at its limit. All other weights are continuous. By the lemma the limiting total is at most $1-\epsilon$, a contradiction.

## Integral

Take the same Mertens limit as in [the earlier note](../PACKING.md), then let $\epsilon$ fall to zero and $M$ increase to infinity. The empty set contributes one and the singleton contribution is
$L=\sum_{j\ge1}\log(1+1/j)/(1+j)$. For the other sizes, expand the recursion down to the last pair $a,b$. The total probability of picking the remaining elements $F$ before those two and a dummy of mass one is
$$
 W_{1+a+b}(F)=(1+a+b)\int_0^\infty e^{-(1+a+b)t}\prod_{x\in F}(1-e^{-xt})\,dt.
$$
This follows by ordering independent exponential clocks of rates equal to their masses. The terminal factor is $4ab/(1+a+b)^2$. Under the product measure with factors $dx/x$ the labels of the last pair cancel the factorial down to $2|F|!$. Summing the nonnegative series gives
$$
 B=2\int_0^1\int_0^1\frac{T(a+b)}{1+a+b}\,da\,db,\quad
 T(s)=\int_0^\infty e^{H(t)-(1+s)t}\,dt,\quad
 H(t)=\int_0^t\frac{1-e^{-z}}z\,dz.
$$
The coefficient is $\zeta(2)e^{-\gamma}(1+L+B)$. The [rational checker](pair_check.py) gives $K\ge2.5627631688$.

## Checking the decimal

Run `python -I -B pair_check.py`. The bounds for $H$ and $T$ are those of [Sections 4–5 of the previous note](../PACKING.md). The function $H$ is concave, so on each cell of length $1/128$ in $[0,16]$ it dominates the chord joining its endpoint values. We use lower endpoint estimates from the even Taylor upper polynomial of degree 80 for $e^{-z}$. Jensen's inequality for the exponential then gives a lower bound for the average on each cell using the mean of the two lower endpoint values of $H(t)-(1+s)t$. Dropping the tail preserves the lower bound. Products on the grid $s=j/480$ are rounded down.

The function $T(s)/(1+s)$ is convex, for instance by writing the last factor as $\int_0^\infty e^{-(1+s)v}dv$ and using convexity inside the two integrals. Thus the average over each square of the $480$ by $480$ grid is at least the value at its midpoint. For each $1\le j<960$ the midpoint sum $a+b=j/480$ occurs $480-|480-j|$ times. The lower bound for $B$ follows. The checker uses the same bounds for $L,\zeta(2)$ and $e^{-\gamma}$ as [the previous checker](../packing_check.py).
