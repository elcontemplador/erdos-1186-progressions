# A rank inequality for set polynomials

**elcontemplador · 26 December 2026 · [Application to Erdős #1186](README.md)**

The proof applies to edges of different sizes. It uses derivatives through order three, with no case enumeration. The main hypothesis concerns the ordinary affine dimension of incidence vectors over the reals.

Let $\mathcal F$ be a nonempty finite family of distinct nonempty subsets of $[n]$. Suppose that whenever $I\subseteq[n]$ contains at least one edge, the incidence vectors of the edges contained in $I$ have affine dimension at most $|I|-r_I$, where $r_I$ is the largest size of such an edge. Then, on the probability simplex,
$$
 P(p)=\sum_{S\in\mathcal F}|S|^{|S|}\prod_{i\in S}p_i\le1. \tag{1}
$$
In fact the maximum is one and any maximizer of minimum support is uniform on a single edge.

## Proof

Choose a maximizer of minimum support. The maximum is positive (indeed at least one by putting uniform mass on an edge). Discard zero coordinates and all edges that use them. Reuse $n,\mathcal F$ for the remaining objects and let $r$ be the largest remaining edge size. Each pair of different vertices belongs to a common edge, since otherwise keeping the sum of those two probabilities fixed would give an affine function of their split. Its maximum would occur at an endpoint as well.

Choose a random edge with probability proportional to its term in $P(p)$, let $Z$ be its column incidence vector and put
$$
 d=\mathbb E Z,\quad D=\operatorname{diag}(d),\quad C=\operatorname{Cov}(Z),\quad
 R=\sum_i Z_i,\qquad \mu=\mathbb E R .
$$
For any vector $f$ with $\sum_i p_i f_i=0$ we can vary $p_i$ to $p_i(1+t f_i)$ for small $t$ of either sign. Dividing by $P(p)$ yields the polynomial
$$
 g_f(t)=\mathbb E\prod_{i:Z_i=1}(1+t f_i)
$$
with a local maximum at zero. Its first derivative gives $d=\mu p$, so $D$ is positive definite. The second derivative gives
$$
 0\ge g_f''(0)=\mathbb E[(Z^\top f)^2]-\sum_i d_i f_i^2=f^\top(C-D)f
 \qquad(d^\top f=0).
$$

Set $M=D^{-1/2}CD^{-1/2}$ and $u=D^{1/2}\mathbf 1/\sqrt\mu$. The positive semidefinite matrix $M$ has rank at most $n-r$, by the affine span assumption. Its compression to $u^\perp$ has all eigenvalues at most one by the preceding inequality, and rank at most $n-r$. As $Z_i$ is zero or one, $\operatorname{tr} M=n-\mu$, while $u^\top M u=\operatorname{Var}(R)/\mu$. Hence
$$
 n-\frac{\mathbb E[R^2]}{\mu}
 =\operatorname{tr}M-u^\top Mu
 \le n-r .
$$
Since $1\le R\le r$, equality holds and $R=r$ almost surely. Thus $M u=0$. All its nonzero eigenvalues are one by equality in the trace and rank bounds. Consequently
$$
 CD^{-1}C=C. \tag{2}
$$

Fix $i$ and use $f=D^{-1}C e_i$, with $e_i$ the $i$th coordinate vector. Since $C\mathbf 1=0$ we have $d^\top f=0$. From (2), $Cf=C e_i$, so $Z^\top f=Z_i-d_i$ almost surely, by zero variance of the difference and equality of means. Also $g_f''(0)=0$ and $f^\top Df=d_i(1-d_i)$. A local maximum now requires $g_f'''(0)=0$. Expanding it,
$$
 0=\mathbb E[(Z^\top f)^3]
   -3\sum_j f_j^2\,\mathbb E[(Z^\top f)Z_j]
   +2\sum_j d_j f_j^3.
$$
Here $\mathbb E[(Z^\top f)Z_j]=C_{ij}=d_j f_j$, so
$$
 \sum_j d_j f_j^3=d_i(1-d_i)(1-2d_i).
$$
Subtract the $j=i$ terms using $f_i=1-d_i$ in the second and third moments. This gives
$$
 \sum_{j\ne i}d_j f_j^2=d_i^2(1-d_i),\quad
 \sum_{j\ne i}d_j f_j^3=-d_i^3(1-d_i),\quad
 \sum_{j\ne i}d_j f_j^2(f_j+d_i)=0 .
$$
For $j\ne i$, $f_j+d_i=\mathbb E[Z_i Z_j]/d_j>0$ by the pair property. Thus $f_j=0$ for every $j\ne i$, forcing $d_i=1$. This holds for every $i$, so the only remaining edge is the whole support. On it $p_i=d_i/\mu=1/n$ and $P(p)=1$.

## Equality

One can describe all maximizers. Discard zero coordinates first. There are $r$ classes, each having total probability $1/r$, and the remaining edges are exactly all transversals, meaning all ways to choose one vertex from every class. The converse follows by multiplying out.

Indeed the preceding proof through the last zero sum works for any maximizer. Without minimality we still have $f_j+d_i\ge0$. Thus $C_{ij}=0$ for every distinct pair in a common edge, and $C_{ij}=-d_i d_j$ for every pair not sharing an edge. In the first case (2) gives $0=\sum_\ell C_{i\ell}C_{\ell j}/d_\ell$. Every term here is nonnegative, so every third vertex shares an edge with at least one of $i,j$. It follows that being equal or not sharing an edge is an equivalence relation. Since $C\mathbf 1=0$, the sum of the $d_i$ in each class is one. There are $r$ classes and each edge meets each class once. Omitting any transversal would decrease the value strictly below one on this positive support.

## Label criterion

Suppose vertices have positive real labels $x_i$, every edge sums to the same $s>0$ and the labels within each edge are linearly independent over the rationals. The hypothesis holds. For each $I$ choose a largest edge $S$ in it. The rational span of all differences of incidence vectors of edges inside $I$ annihilates the label vector. Its intersection with the coordinate space on $S$ is zero, giving the dimension bound, since ranks of rational matrices over the rationals and reals coincide.

If the vertex count is at most $N$ and the largest edge size is at most $h$, it suffices to exclude nonzero integer relations inside each edge with all coefficients of absolute value at most $(2h)^N$. Indeed choose one edge as reference inside $I$ and take the difference rows against it. If deleting the columns of $S$ lowers the rank, choose $a$ rows and $a$ columns of a nonsingular minor in the restricted matrix of rank $a$, and another row independent of those rows before deletion. Eliminate on these $a$ columns by determinants. The resulting row is nonzero, vanishes off $S$, and each entry is a signed minor of order $a+1$. The row norms are at most $\sqrt{2h}$, so Hadamard gives the asserted bound. This includes $a=0$.

One may alternatively use a bound depending only on $h$ in (1). At a minimum-support maximum of value at least one discard the other vertices and their incident edges first. Every remaining partial derivative is $\mu P\ge1$. The labels on the support are distinct when $h\ge2$ by the pair property and the exclusion of a two-term relation. For each fixed size $r$ the label of the missing vertex of any $(r-1)$-set is determined, so the sum over all partial derivatives from size $r$ is at most $r^r/(r-1)!$ by expanding $(\sum_i p_i)^{r-1}$. Thus $n\le\sum_{r=1}^h r^r/(r-1)!$ at that maximum. The minor estimate need only hold there.

In particular fix an integer $h\ge2$ and put
$$
 N_h=\left\lceil\sum_{r=1}^h\frac{r^r}{(r-1)!}\right\rceil,\qquad
 B_h=(2h)^{N_h}.
$$
If the largest edge size is at most $h$ and the equal-sum positive labels within each edge admit no nonzero integer relation of coefficient magnitudes at most $B_h$, inequality (1) follows. This is a fixed finite cutoff before passing to any distributional limit. The minor estimate applies on the reduced support and all subsets of it.
