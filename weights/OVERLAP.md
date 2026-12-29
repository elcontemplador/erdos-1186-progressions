# An overlap condition for the power inequality

**Research note · elcontemplador · 29 December 2026**

Use the hypotheses on the family in [RANGE](RANGE.md), with the same $p_i$ and exponents $a_{i,E}\ge 1$. For each vertex $i$ in the union let $k_i$ be the smallest size of an incident edge and put $u_{i,E}=a_{i,E}-1$. Write $v_+=\max(v,0)$.

**Theorem.** The conclusion
$$
 \sum_E\prod_{i\in E}
 \left(\frac{h_Ep_i}{a_{i,E}}\right)^{a_{i,E}}\le 1,
 \qquad h_E=\sum_{i\in E}a_{i,E},
$$
holds if for every two edges $F,H$ with $s=|F|<|H|=t$ and $\delta=t-s$ we have
$$
 \delta\sum_{i\in F\cap H}u_{i,H}
  +\sum_{i\in H\setminus F}(\delta-k_i)_+\,u_{i,H}\le\delta s . \tag{A}
$$
This criterion is separate from the condition in RANGE. In particular the following choices are valid.

* If the smallest size of any edge is $k$, one may distribute a total excess of $k$ freely among the incidences on **each** edge. On edges of minimum size the total excess is unrestricted.
* When sizes are $k$ and $k+1$, one needs only a bound of $k$ on the excess on each intersection, on the larger edge side. In particular every exponent on a $(k+1)$-edge may go up to $2+1/(k-1)$ for $k\ge2$, because the intersection has size at most $k-1$.
* For a uniform family there is no condition.

The constant one is attained. No edge contains another, by applying the rank hypothesis on the larger edge. Thus, for any fixed exponents, take the normalized exponents on one edge and zero elsewhere.

## Proof

Fix the prescribed upper endpoints $a_{i,E}$ and maximize the sum jointly over $p$ and over exponents $b_{i,E}\in[1,a_{i,E}]$. This compact maximum is positive. Discard zero coordinates and edges meeting them. The surviving coordinates are all used, since otherwise redistributing the unused mass would increase every surviving term. Reuse $n$ and write $r$ for the largest remaining edge size. Condition (A) persists for exponents $b$, since decreasing the excesses or deleting edges cannot increase its left hand side for any remaining pair.

For this proof let $h_E$ be the sum of the **maximizing** exponents $b_{i,E}$ and set $U_E=h_E-|E|$. On a surviving edge, when $b_{i,E}>1$ we can decrease it. The partial derivative of the logarithm of its term with respect to the exponent is $\log(h_Ep_i/b_{i,E})$. It follows that
$$
 b_{i,E}>1\implies b_{i,E}\le h_Ep_i. \tag{1}
$$

Choose a random edge with probability proportional to its term. Put
$$
 Z_i=[i\in E],\quad Y_i=Z_i b_{i,E},\quad
 R=|E|,\quad m=\mathbb E R,\quad \mu=\mathbb E h_E,\quad
 d_i=\mathbb E Z_i,\quad D_i=\mathbb E Y_i,\quad D=\operatorname{diag}(D_i),
$$
with $Y_i=0$ off the edge. For all $p^\top f=0$, the first and second variations in $p_i(1+z f_i)$ give
$$
 D_i=\mu p_i,\qquad \mathbb E (Y^\top f)^2\le f^\top D f .
$$
If $d_i<1$, the mean of $Y_i-h_Ep_i$ is zero and the variable is strictly negative on absent edges. It must be strictly positive on some incident edge. By (1) the exponent there is one, giving
$$
 d_i<1\implies 1/p_i>k_i . \tag{2}
$$

Use the centred vector
$$
 B=Z-d-p(R-m)=(I-p\mathbf1^\top)(Z-d).
$$
It lies in $\mathbf1^\perp$ and spans a space of dimension at most $n-r$ by the affine rank bound. With $P$ the orthogonal projection onto the span of $D^{-1/2}B$, the second variation applied to $f=D^{-1/2}v$ for each vector $v$ of an orthonormal basis of this span gives
$$
 n-r\ge\mathbb E\|P D^{-1/2}Y\|^2
  \ge \sum_i \frac{\mathbb E(2Y_iB_i-B_i^2)}{D_i}.
$$
The second inequality follows from the nonnegative expected squared distance between $P D^{-1/2}Y$ and $D^{-1/2}B$. Expanding on the right gives
$$
 n-m + \sum_i (1-d_i)\frac{D_i-d_i}{D_i}
       +\frac{\operatorname{Var}R-2\operatorname{Cov}(R,h_E)}{\mu} .
$$
Indeed the $Z_i-d_i$ terms use $Y_iZ_i=Y_i$. The two cross terms with $R-m$ give $2\operatorname{Var}R-2\operatorname{Cov}(R,h_E)$ after multiplication by $\mu$, and the square contributes $-\operatorname{Var}R$.

Subtract $n-r$ and multiply by $\mu$. This gives
$$
 0\ge \mu(r-m)+\operatorname{Var}R-2\operatorname{Cov}(R,h_E)
     +\sum_i \frac{(1-d_i)(D_i-d_i)}{p_i}. \tag{3}
$$
Take two independent edges and name them $F,H$ in nondecreasing order of size $s,t$, breaking ties by order of sampling. Now use $u_{i,E}=b_{i,E}-1$. The right side of (3) is half the expectation of
$$
 (r-t)(h_F+h_H)
 + (t-s)(s+2U_F-U_H)
 +\sum_{i\in F\setminus H}\frac{u_{i,F}}{p_i}
 +\sum_{i\in H\setminus F}\frac{u_{i,H}}{p_i}. \tag{4}
$$
For the first three moments this follows by expanding $(r-s)h_H+(r-t)h_F+(t-s)^2-2(t-s)(h_H-h_F)$. The last two sums come from selecting one edge containing $i$ and one missing it.

For $s=t$ expression (4) is nonnegative. For $s<t$ the negative term $-(t-s)U_H$ is covered by $(t-s)s$ and the last sum by (A) and (2). Hence every pair must give equality. Identical edges of size below $r$ would give strict inequality. All surviving edges therefore have size $r$. The conclusion now follows from the uniform case of [RANGE](RANGE.md), applied to this family and its maximizing exponents. This bounds the joint maximum and proves the assertion for the originally prescribed exponents.
