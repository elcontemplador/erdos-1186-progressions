# An incidence-rank inequality with exponents varying on each edge

**elcontemplador · 27 December 2026 · [Application to Erdős #1186](README.md)**

Let $\mathcal F$ be a finite nonempty family of distinct nonempty subsets of a finite set. For every $I$ containing an edge, assume that the incidence vectors of the edges inside $I$ have affine dimension at most $|I|-r_I$, where $r_I$ is the largest size of an edge inside $I$.

For each incidence $i\in E$ choose any real exponent $a_{i,E}\in[1,2]$. Write $h_E=\sum_{i\in E}a_{i,E}$. Then on the probability simplex
$$
 \sum_{E\in\mathcal F}\prod_{i\in E}
 \left(\frac{h_E p_i}{a_{i,E}}\right)^{a_{i,E}}\le1. \tag{1}
$$
The exponents for one vertex may differ between edges. The expression is at least one at some point since a single term can attain one.

## Proof

Fix the exponents and take a maximizer. Keep its positive coordinates and all edges contained in them, writing $n$ for the new number of coordinates and $r$ for the largest remaining edge size. There is at least one such edge, and every remaining vertex lies on an edge, since otherwise redistributing its mass strictly increases the expression.

Choose $E$ with probability proportional to its term. Let $Z_i=[i\in E]$, $Y_i=a_{i,E}Z_i$ with value zero off $E$, $R=\sum_i Z_i$, $U=Y-Z$. Define
$$
 d_i=\mathbb E Z_i,\qquad
 u_i=\mathbb E U_i,\qquad
 D=\operatorname{diag}(d_i+u_i),\qquad \mu=\mathbb E h_E.
$$
We have $0\le u_i\le d_i$. For each $f$ with $p^\top f=0$ the ratio of the expression at $p_i(1+t f_i)$ to its maximum is $\mathbb E\prod_{i\in E}(1+t f_i)^{a_{i,E}}$. The first and second derivatives at zero give
$$
 D\mathbf 1=\mu p,\qquad
 \mathbb E(Y^\top f)^2\le f^\top D f.
$$

Let $V$ be the linear span of the possible vectors $Z$ intersected with $\mathbf 1^\perp$. Its dimension is at most $n-r$ by the affine-dimension assumption, since taking the linear span adds at most one dimension and intersecting with this hyperplane loses one. Let $P$ denote orthogonal projection onto $D^{-1/2}V$, a subspace orthogonal to $D^{1/2}\mathbf 1$. Applying the second derivative in the directions $D^{-1/2}v$ for an orthonormal basis $v$ of this subspace gives
$$
 \mathbb E\|P D^{-1/2}Y\|^2\le n-r.
$$
Set
$$
 L=\mathbb E R^2,\qquad b=\mathbb E[RZ]/L,\qquad B=Z-Rb.
$$
Then $\sum b_i=1$ and every $B$ lies in $V$. By expanding the squared distance to $D^{-1/2}B$ we obtain
$$
 n-r\ \ge\ \mathbb E\left[2Y^\top D^{-1}B-B^\top D^{-1}B\right]
 =\sum_i\frac{d_i+2u_i+Lb_i^2-2b_i\mathbb E[RY_i]}{d_i+u_i}. \tag{2}
$$

Put $m_i=\mathbb E[R\mid i\in E]=Lb_i/d_i$. The numerator of the $i$th summand in (2), less $(1-rb_i)(d_i+u_i)$, is at least
$$
 u_i(1-r b_i)+b_i d_i(r-m_i)
 =u_i(1-b_i m_i)+b_i(r-m_i)(d_i-u_i)\ge0. \tag{3}
$$
Indeed $\mathbb E[RU_i]\le r u_i$ and $L\ge d_i m_i^2$ by conditional Jensen, strictly if $d_i<1$. Summing $1-rb_i$ gives exactly $n-r$. All inequalities are equalities.

In particular $u_i>0$ implies $d_i=1$. At any coordinate with $d_i<1$, equality in (3) then forces $m_i=r$. The rank hypothesis rules out strict containment of one edge by another, by taking $I$ to be the larger edge. If there are at least two surviving edges, each therefore contains a noncommon vertex, so all have size $r$.

## Reduction and equality

A single surviving edge gives (1) by weighted AM–GM, with equality just for $p_i=a_{i,E}/h_E$ on that edge. Otherwise let $C$ consist of the vertices of all surviving edges in common and put $q=1-\sum_{i\in C}p_i$. The exponent at each incidence outside $C$ is one. Delete $C$ from every edge. The rank hypothesis persists, as one sees by adjoining $C$ to each tested vertex set. With $t=r-|C|>0$, the ratio of the original term to $t^t\prod_{i\in E\setminus C}(p_i/q)$ is
$$
 \left(\frac{h_E q}{t}\right)^t
 \prod_{i\in C}\left(\frac{h_E p_i}{a_{i,E}}\right)^{a_{i,E}}\le1
$$
by weighted AM–GM. Thus the [unweighted rank lemma](../rank/RANK.md) proves (1).

This also describes all equality cases on the positive support. In the case of several edges we need $h_E=t/q$ and $a_{i,E}=p_i t/q$ on $C$. The reduced edges must be all transversals of $t$ classes of mass $q/t$ each, by the equality statement of the unweighted lemma. Conversely these conditions suffice.

For use in [the application](README.md), the same AM–GM comparison allows us to remove any proper subset $C$ of a single edge at any simplex point, keeping the other exponents unchanged. Replace $t$ in the ratio by the sum of those retained exponents. The same bound holds on a subprobability vector by leaving the unused mass in $q$.
