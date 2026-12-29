# Arbitrary powers under a hereditary count condition

**elcontemplador · 29 December 2026 · [Context](RANGE.md)**

Here is a different sufficient condition, allowing any number of sizes. The proof uses the full trace of a second variation at an optimum over both probabilities and exponents. A boundary argument matters, since the optimizing exponents need not be uniformly bounded.

Let $\mathcal F$ be a finite family of distinct nonempty subsets of $[n]$. For every $I\subseteq[n]$ let $\mathcal F_I$ consist of the edges inside $I$. If this is nonempty write $r_I$ for its largest edge size. Suppose that
$$
 |\mathcal F_I|\le |I|-r_I+1 \tag{S}
$$
whenever the left side is positive. In particular, no edge properly contains another. This condition implies the affine rank hypothesis in [RANGE](RANGE.md). For an affinely independent collection of incidence vectors the two hypotheses coincide.

**Theorem.** Under (S), for any probabilities $p_i$ of total one and any real exponents $a_{i,E}\ge 1$ on the incidences,
$$
 F(p,a)=\sum_{E\in\mathcal F}\prod_{i\in E}
 \left(\frac{h_Ep_i}{a_{i,E}}\right)^{a_{i,E}}\le 1,
 \qquad h_E=\sum_{i\in E}a_{i,E}.
$$

## Passing to an interior maximum

Each term is at most one by weighted AM–GM. Suppose the theorem fails and take a counterexample family with the fewest vertices. Write $M>1$ for the supremum of $F$ over the simplex and all exponents at least one, keeping this family fixed. Choose a sequence tending to $M$, with probability vectors converging to a vector of support $S$. We can pass to subsequences throughout.

Two bounds on a term indexed by $E$ will be useful.

* If the mass of $E$ is $u$, the term is at most $u^{h_E}$ by weighted AM–GM.
* If $C\subsetneq E$ and $q=1-\sum_{i\in C}p_i>0$, delete $C$, replace the remaining probabilities by $p_i/q$ and keep the remaining exponents. The original term is at most the resulting term. Indeed the missing factor is
$$
 \left(\frac{h_E q}{b}\right)^b
 \prod_{i\in C}\left(\frac{h_Ep_i}{a_{i,E}}\right)^{a_{i,E}},
 \qquad b=\sum_{i\in E\setminus C}a_{i,E}.
$$
It is at most one by the same inequality.

Any edge neither contained in $S$ nor containing $S$ contributes a term tending to zero. Pick $i\in E\setminus S$ and use the second bound with $C=E\setminus\{i\}$. The denominator stays bounded below because $E$ misses a point of $S$. The remaining term is at most $p_i/q$.

If $S$ itself is an edge, only that edge can contribute in the limit, a contradiction. If some edge properly contains $S$, the only possible contributors are the edges strictly containing $S$. Delete $S$ from these edges by the second bound, normalizing the mass on its complement. At sequence points with zero remaining mass all these original terms are zero. The new family satisfies (S) by adjoining $S$ to any tested set. It has fewer vertices, so its contribution is at most one.

Otherwise the only possible contributors lie inside $S$. If $S$ is proper, restricting to it and renormalizing its mass again bounds their sum by one, by minimality. Thus $S=[n]$ and every edge is proper. Now every edge has limiting mass strictly below one, so unbounded exponents cannot improve the limiting value. More precisely, for each edge pass to a subsequence on which $h_E$ either converges finitely or tends to infinity. In the latter case its term tends to zero by the first bound, and assigning it exponents one at the limit gives a strictly positive term. For bounded sums also pass to limits of the individual exponents. Any strict improvement would contradict the supremum. Hence the supremum is attained at a positive vector with finite exponents.

## The full trace

At this maximum choose an edge with probability $\pi_E$ equal to its term divided by $M$. Write $R=|E|$, $r=\max R$, $h=h_E$, $\mu=\mathbb E h$, and $Y_i=a_{i,E}$ on $E$, zero elsewhere. Differentiating the logarithm of an individual term in one incident exponent gives $\log(hp_i/a_{i,E})$. For every incidence with exponent strictly greater than one the derivative vanishes. Consequently
$$
 \sum_i\frac{Y_i(Y_i-1)}{p_i}=h(h-R). \tag{1}
$$
The equality holds edge by edge, since only exponents greater than one contribute on the left.

For $p^\top f=0$, vary the probabilities to $p_i(1+t f_i)$ with the exponents now fixed. The first and second derivatives imply
$$
 \mathbb E Y=\mu p,\qquad
 \mathbb E (Y^\top f)^2\le\mu\sum_i p_i f_i^2.
$$
Define the random vector
$$
 X_i=\frac{Y_i-hp_i}{\sqrt{\mu p_i}}.
$$
Its mean is zero, it is perpendicular to $(\sqrt{p_i})_i$, and all eigenvalues of $\mathbb E XX^\top$ lie between zero and one. For the upper bound apply the second derivative on the perpendicular space with $f_i=v_i/\sqrt{p_i}$. Its rank is at most $|\mathcal F|-1$ by the zero mean. But (1) gives the exact trace
$$
 \begin{aligned}
 \mathbb E\|X\|^2
 &=\frac{1}{\mu}\mathbb E\left(\sum_i\frac{Y_i^2}{p_i}-h^2\right)\\
 &= n-\frac{\mathbb E(hR)}{\mu}\ge n-r .
 \end{aligned}
$$
By (S) at $I=[n]$ the rank is at most $n-r$. Equality follows. All the surviving edges have size $r$, since every $\pi_E h_E$ is positive. The [uniform case](RANGE.md) now gives $M\le1$, a contradiction.

## What the trace does and does not exclude

For any family satisfying the hereditary affine rank hypothesis, the same boundary argument applies to a hypothetical counterexample on a minimum number of vertices. An affine dependence is then necessary. In fact, for the probabilities above,
$$
 |\mathcal F|-1-(n-r)\ \ge\ \frac{\mathbb E[h(r-R)]}{\mu}>0
$$
since the uniform case is known. Thus any counterexample of minimum order must have at least $n-r+2$ edges. This rules out sparse families even with many different sizes. The full affine rank hypothesis alone does not bound the number of edges in this way.

For example, the three edges $\{1,2,3,4\}$, $\{1,2,3,5,6\}$ and $\{4,7\}$ at the end of [TWO](TWO.md) meet (S). A pair uses at least one more vertex than its larger member and all three use seven vertices. Thus arbitrary powers work in that example even though the earlier moment test alone did not decide it.
