# Arbitrary exponents at two sizes or three consecutive sizes

**elcontemplador · 29 December 2026 · [Context](README.md) · [Uniform case](RANGE.md)**

Let $\mathcal F$ be a nonempty finite family of distinct nonempty subsets of $[n]$. Suppose that for each $I$ containing at least one edge the incidence vectors of the edges inside $I$ have real affine dimension at most $|I|-r_I$, where $r_I$ is the largest of their sizes. In particular no edge contains another, by taking $I$ to be the larger edge.

**Theorem.** If the edges of $\mathcal F$ have at most two different sizes, then for every assignment of real exponents $a_{i,E}\ge 1$ to the incidences, the following inequality holds on the probability simplex:
$$
 \sum_{E\in\mathcal F}\prod_{i\in E}
 \left(\frac{h_Ep_i}{a_{i,E}}\right)^{a_{i,E}}\le 1,
 \qquad h_E=\sum_{i\in E}a_{i,E}. \tag{1}
$$
There is no upper bound on the exponents and the choices at a vertex can differ on different edges. The constant one is attained by placing the mass on a single edge in proportion to its exponents.

The proof removes a single direction from the incidence vectors. It chooses the direction according to the frequencies of inclusion and omission of the vertices.

## A necessary condition at a maximum with unequal sizes

Fix the exponents. At a maximizer discard the zero coordinates and all edges that use them. The maximum is positive and all remaining coordinates are used, since redistributing unused mass strictly increases every surviving term. Continue to write $n$ for the number of remaining coordinates and use $r$ for the largest remaining edge size. The rank hypothesis holds after restriction. Pick a remaining edge $E$ at random with probability proportional to its summand. All such probabilities are positive. Use
$$
 Z_i=[i\in E],\quad Y_i=Z_i a_{i,E},\quad U_i=Y_i-Z_i,\quad R=|E|,
 \qquad d_i=\mathbb E Z_i,\quad u_i=\mathbb E U_i,\quad D_i=d_i+u_i,
$$
where $Y_i=0$ outside $E$. Set $D=\operatorname{diag}(D_i)$, $\mu=\mathbb E h_E$, $m=\mathbb E R$. The first two variations in the directions $p_i(1+t f_i)$ with $p^\top f=0$ give
$$
 D_i=\mu p_i,\qquad \mathbb E(Y^\top f)^2\le f^\top Df.
$$
Indeed the normalized objective has derivatives $\mathbb E Y^\top f$ and $\mathbb E[(Y^\top f)^2-\sum_i Y_i f_i^2]$ at zero.

Assume $R$ is nonconstant, put $s=r-m>0$, $V=\operatorname{Var}R>0$ and $K=V/s$. We claim that necessarily
$$
 \sum_i \min\{d_i,\,K(1-d_i)/s\}\le K. \tag{2}
$$

To see this, take any vector $z$ with $\sum_i z_i=1$ and put
$$
 B=Z-d-z(R-m).
$$
The possible $B$ span a subspace of dimension at most $n-r$, since $B=(I-z\mathbf1^\top)(Z-d)$. Each $B$ sums to zero. Project orthogonally onto the span of $D^{-1/2}B$, writing $P$ for the projection. For each member $v$ of an orthonormal basis of this span, $f=D^{-1/2}v$ satisfies $p^\top f=0$. Summing the second variations and expanding a squared distance gives
$$
 \mu(n-r)\ge \mu\mathbb E\|P D^{-1/2}Y\|^2
 \ge \sum_i\frac{\mathbb E(2Y_i B_i-B_i^2)}{p_i}.
$$
As $Y_iZ_i=Y_i$, the numerator in coordinate $i$ is
$$
 (1-d_i)(d_i+2u_i)-2z_i\operatorname{Cov}(R,U_i)-Vz_i^2.
$$
Subtract $\mu(n-r)$ from the right side, use $D_i=\mu p_i$ and put $w_i=u_i/p_i$. For **nonnegative** $z$ use also $\operatorname{Cov}(R,U_i)\le s\,u_i$ since $R\le r$ and $U_i\ge0$. This gives
$$
 0\ge \mu s+\sum_i(1-d_i)w_i-2s\sum_i z_i w_i
                -V\sum_i\frac{z_i^2}{p_i}.
$$
Set $x_i=Kz_i$, so $\sum_i x_i=K$. Distribute $\mu s$ using $\mu=d_i/p_i+w_i$. The last right side becomes
$$
 \frac{s}{K}\sum_i\frac{x_i(d_i-x_i)}{p_i}
       +\sum_i\left(1-d_i-\frac{s x_i}{K}\right)w_i. \tag{3}
$$
If the left side in (2) were greater than $K$, scale all the minima down by the same positive factor to make their sum $K$ and use the resulting values as the $x_i$. Both terms in (3) are then nonnegative and the first is strictly positive. This proves (2). The necessary condition so far holds for any number of sizes.

## Two sizes

Suppose both sizes $l<r$ survive. Write $a=\Pr(R=r)$, and let $d_i^+,d_i^-$ be the probabilities of including $i$ conditional on $R=r,R=l$ respectively. Then $0<a<1$, $s=(1-a)(r-l)$, $K=a(r-l)$. The two differences
$$
 \begin{aligned}
 d_i-a(d_i^+-d_i^-)&=d_i^-,\\
 K(1-d_i)/s-a(d_i^+-d_i^-)&=\frac{a}{1-a}(1-d_i^+)
 \end{aligned}
$$
are nonnegative. At some vertex both are positive, since a smaller edge has a point outside a larger edge. Thus
$$
 \sum_i\min\{d_i,K(1-d_i)/s\}
 >a\sum_i(d_i^+-d_i^-)=K,
$$
contradicting (2).

The surviving family must therefore be uniform. Apply the [uniform case of the incidence inequality](RANGE.md), where condition (C) is empty. This proves (1).

## Three consecutive sizes also work

More generally (1) holds if the largest and smallest sizes differ by at most two. To see the remaining case let all three sizes survive. Put $T=r-R$ and write $\alpha,\beta,\gamma$ for its positive probabilities at $0,1,2$ respectively.

For an arbitrary number of sizes condition (2) is equivalent to the existence of some $A\subseteq[n]$ with
$$
 \mathbb E|E\setminus A|\le (r-|A|)\frac{\operatorname{Var}T}{\mathbb E T^2}. \tag{4}
$$
In fact, choose the second entry of the minimum for $i\in A$. The resulting sum is $M+K(|A|-m+M)/s$ for $M=\mathbb E|E\setminus A|$. Minimize over $A$ and use $s(s+K)=\mathbb E T^2$.

Let $c=r-|A|$. Values $c<0$ are impossible in (4), and $c=0$ would require the whole support to be an edge, contradicting noncontainment. For $c\ge2$,
$$
 M\ge c-\mathbb E T>c\frac{\operatorname{Var}T}{\mathbb E T^2}
$$
since $c\mathbb E T>\mathbb E T^2$. For $c=1$, the right side is
$$
 \alpha+\frac{\beta\gamma}{\beta+4\gamma}.
$$
If $A$ is itself an edge, every largest edge misses at least one of its members and each smallest edge has a point outside it. Thus $M\ge2\alpha+\gamma$. Otherwise $M\ge\alpha+\beta$. Both bounds strictly exceed the last display. This excludes (4) and proves the assertion.

As a consequence all families with maximum size at most four allow unrestricted exponents. A singleton meets no other edge, so we apply the result to the sizes from two through four, normalizing their total available probability to one. Scaling back bounds their contribution by that available probability, since each degree is at least one. Each singleton term is at most its own probability. A part with zero available probability contributes zero.

## Limitation of the necessary condition

Take the edges $\{1,2,3,4\},\{1,2,3,5,6\},\{4,7\}$ with probabilities $9/10,1/20,1/20$ respectively. The rank hypothesis holds. For two edges it follows from noncontainment, and all three together use seven vertices with maximum size five. With $A=\{1,2,3,4\}$ the left side in (4) is $3/20$ and the right side is $11/60$. Thus (4) alone cannot exclude every distribution on three distinct sizes. This example makes no claim to arise from a maximizer.

The unrestricted result in this note does not by itself apply to all families of divisor labels in the progression problem.
