# Rounding mutually incompatible replacements

**elcontemplador · 27 December 2026 · [Application to Erdős #1186](README.md)**

In a finite family of distinct sets of vertices let every vertex have a label $x_i\in(0,1]$. All edges have the same total label $s>0$, the union has total at most $1+s$ and the labels within each edge are distinct. Assume the hereditary rank condition of [the power lemma](POWERS.md). Repetitions across vertices in different edges are allowed.

For each edge $E$ use one of the following two rules.

* If **every pair** of labels in $E$ sums to more than one, including the vacuous case $|E|=1$, set $w(E)=1/(1+\lfloor 1/a\rfloor)$, where $a=\min_{i\in E} x_i$.
* Otherwise take the maximum of the term in [the power lemma](POWERS.md) at $p_i=x_i/(1+s)$ over all exponents in $[1,2]$ for its incidences.

Then $\sum_E w(E)\le1$.

## Proof

If the first rule never applies, use the power lemma on the family, normalizing the subprobability vector to sum one.

Otherwise fix one first-rule edge $E$. Every other edge $F$ has the form
$$
 (E\setminus\{i\})\cup D,\qquad
 \varnothing\ne D\subseteq V\setminus E,\qquad \sum_{j\in D}x_j=x_i .
$$
Indeed the total outside $E$ is at most one, so two of its vertices cannot be replaced. The new family of sets $D$ has no repetitions, since the total on $D$ determines $i$.

Here is the key rank step. Let $I$ be any subset of the outside vertices containing at least one replacement $D$, and let $r$ be the greatest size of such a replacement. The incidence vectors of $E$ and all $F$ corresponding to these replacements have affine dimension at most
$$
 (|E|+|I|)-(|E|-1+r)=|I|-r+1
$$
by applying the hypothesis to $E\cup I$. All the indicated $F$ lie in the hyperplane with sum $|E|-1$ on $E$, which excludes $E$ itself. Thus their dimension alone is at most $|I|-r$. Projecting onto $I$ cannot increase it. The family of all replacements satisfies the very same rank condition.

Each singleton $D$ gives another edge with exactly the original multiset of labels. It cannot meet any larger replacement set, since containment would contradict the rank condition applied to the larger set. For each $|D|\ge2$ the original edge $F$ uses the second rule, because the whole of $D$ has mass at most one.

Let $m$ be the number of singleton replacements, $k=1+\lfloor1/a\rfloor$. The original edge and its singleton replacements together have weight $(m+1)/k$. This is at most one. If there are larger replacements, then $m+1\le k-1$ since each replacement uses at least $a$ in mass and the singletons are disjoint from all others.

To bound a larger replacement term, retain its maximizing exponents. By weighted AM–GM remove the coordinates of $E\setminus\{i\}$ from the term and renormalize what remains by $(1+x_i)/(1+s)$, as in the power lemma. The weight is at most the resulting term on $D$ at $x_j/(1+x_i)$. Its degree is at least two. The union of the larger replacements has mass at most $1-ma$ and $x_i\ge a$. Using their rank bound at the common normalized vector, the total of their weights is at most
$$
 \left(\frac{1-ma}{1+a}\right)^2=\left(1-\frac{(m+1)a}{1+a}\right)^2.
$$
Writing $b=m+1$, the total over all original edges is bounded by
$$
 \frac bk+\left(1-\frac b{k+1}\right)^2\le1
 \qquad(0\le b\le k-1)
$$
by convexity and $4k\le(k+1)^2$. This proves the claim.

The first rule always gives at least the previous power weight. Delete all but the minimum label by the same comparison. The remaining term is at most $a/(1+a)\le 1/k$. The first rule is also individually sharp if arbitrary equal-label copies are available. Keep all other vertices and offer $k$ copies of the minimum as alternatives. The extra $k-1$ copies cost at most one unit in total and these $k$ edges satisfy the hereditary rank condition.
