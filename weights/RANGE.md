# An extension of the incidence inequality

**29 December 2026 · elcontemplador · [Context and original proof](POWERS.md)**

Let $\mathcal F$ be a nonempty finite family of distinct nonempty subsets of $[n]$. For every $I$ containing at least one edge assume that the incidence vectors of the edges inside $I$ have affine dimension at most $|I|-r_I$, where $r_I$ is the largest size of an edge in $I$. For each incidence $i\in E$ give an exponent $a_{i,E}\ge1$. Write $h_E=\sum_{i\in E}a_{i,E}$.

**Theorem.** Suppose that for each vertex $i$ and any edges $H,F$ through $i$ with $|H|>|F|$,
$$
 \frac{a_{i,H}-1}{|H|}\ \le\ \frac{2a_{i,F}-1}{|F|}. \tag{C}
$$
Then, on the probability simplex,
$$
 \sum_{E\in\mathcal F}\prod_{i\in E}
 \left(\frac{h_E p_i}{a_{i,E}}\right)^{a_{i,E}}\le1. \tag{1}
$$
There is no constraint between edges of equal size. Thus for a uniform family the exponents may be arbitrarily large, independently at every incidence. For a general family the same holds for any choice of one exponent per vertex. A further sufficient rule, permitting independent choices, is
$$
 1\le a_{i,E}\le 2+\frac1{|E|-1} \qquad(|E|\ge2).
$$
Indeed $|F|\le |H|-1$. Singletons are disjoint from all other edges by the affine-dimension assumption. The constant one is attained by placing the mass on one edge in proportion to its exponents.

## Proof

Fix the exponents and take a maximum. Restrict to the positive support and the edges contained in it, reusing $n$ and writing $r$ for the largest remaining edge size. The maximum is positive and any unused coordinate would give a strict improvement by redistributing it proportionally over the others.

Choose a random remaining edge $E$ with probability proportional to its summand. Set $Z_i=[i\in E]$, $Y_i=Z_i a_{i,E}$ (zero outside the edge), $R=|E|$, $d_i=\mathbb E Z_i$, $D_i=\mathbb E Y_i>0$ and $D=\operatorname{diag}(D_i)$. For $p^\top f=0$, substituting $p_i(1+t f_i)$ and differentiating twice at zero gives
$$
 D\mathbf 1=(\mathbb E h_E)p,\qquad
 \mathbb E(Y^\top f)^2\le f^\top D f .
$$
Let $V$ be the intersection of the linear span of the possible $Z$ with $\mathbf1^\perp$. Its dimension is at most $n-r$, since linear span adds at most one dimension to affine dimension and intersection removes one. Put
$$
 L=\mathbb E R^2,\quad b=\frac{\mathbb E[RZ]}{L},\quad B=Z-Rb.
$$
Here $\sum_i b_i=1$ and $B\in V$. If $P$ projects orthogonally onto $D^{-1/2}V$, applying the second variation with $f=D^{-1/2}v$ for each vector $v$ of an orthonormal basis of this space gives
$$
 n-r\ \ge\ \mathbb E\|P D^{-1/2}Y\|^2
 \ \ge\ \sum_i \frac{\mathbb E[2Y_iB_i-B_i^2]}{D_i}. \tag{2}
$$
The last inequality follows by expanding the squared distance to $D^{-1/2}B$.

Write $z=1/b_i$ and abbreviate $a_{i,E}$ to $a$ on incident edges. The following identity gives the required comparison.
$$
 \frac{\mathbb E[2Y_i B_i-B_i^2]-(1-rb_i)D_i}{b_i}
   =\mathbb E\left[ Z_i \big((r-R)a+(z-R)(a-1)\big) \right]. \tag{3}
$$
Indeed $\mathbb E[RZ_i]=Lb_i$ and $\mathbb E B_i^2=d_i-Lb_i^2$. Products with $Z_i=0$ are interpreted as zero.

If $z>r$, (3) is nonnegative, with equality only if every incident edge has size $r$ and exponent one at $i$. For $z\le r$ let
$$
 \lambda=\max\left(\{0\}\cup
  \left\{\frac{a_{i,H}-1}{|H|}: i\in H,\ |H|>z\right\}\right).
$$
For $R>z$ the integrand in parentheses is at least $\lambda R(z-R)$ by dropping $(r-R)a$ and using the negative sign of $z-R$. For $R\le z$ it is at least $(z-R)(2a-1)$, which is at least $\lambda R(z-R)$ by (C). Consequently (3) is at least
$$
 \lambda\,\mathbb E[Z_i R(z-R)]
   =\lambda\,\mathbb E[(1-Z_i)R^2]\ \ge\ 0.
$$
In (2) we have now accounted for $\sum_i(1-rb_i)=n-r$. Hence we must have equality for every vertex.

For $d_i<1$ and $z\le r$ equality forces $\lambda=0$. Each incident edge larger than $z$ then has exponent one at $i$, and a smaller edge would have strictly positive contribution in (3). An incident edge of size exactly $z$ must have size $r$ by the first term of (3). The case $z=r$ with all incident edges of size $r$ is impossible for $d_i<1$, since $z=\mathbb E R^2/\mathbb E[R Z_i]>r$ in that case. Thus in all cases a noncommon vertex is incident only with edges of size $r$ and has exponent one in them.

If only one edge remains, (1) follows by weighted AM–GM. Otherwise no edge contains another, by applying the rank condition to the larger edge. Every edge therefore has a noncommon vertex, and all have size $r$. Let $C$ be their intersection and put $t=r-|C|$, $q=1-\sum_{i\in C}p_i$. Each summand is bounded by $t^t\prod_{i\in E\setminus C}(p_i/q)$, since their ratio is
$$
 \left(\frac{h_E q}{t}\right)^t
 \prod_{i\in C}\left(\frac{h_E p_i}{a_{i,E}}\right)^{a_{i,E}}\le1
$$
by weighted AM–GM. The reduced edges retain the rank condition by adjoining $C$ to each tested set of vertices. Apply the [unweighted rank inequality](../rank/RANK.md). This proves (1), with precisely the [same description of equality](POWERS.md#reduction-and-equality).

The numerical upper bound depending on size persists on deleting coordinates while retaining the other exponents on nonempty edges. Its upper limit increases when the edge shrinks. The rank assumption and distinctness still need to be justified for any such projection. This observation does not extend to an arbitrary instance of (C). The proof makes no claim that (C) is necessary.
