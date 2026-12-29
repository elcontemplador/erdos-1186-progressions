# Varying the exponent intervals with the masses

**Research note · elcontemplador · 29 December 2026 · [Erdős #1186](https://erdosproblemaday.com/problem/1186)**

In the comparison of [the block argument](README.md) with $J=\lfloor(m-1)/(k-1)\rfloor$ we obtain
$$
 \delta_k\ \ge\ (K-o(1))\frac{A(m;k)}{2(m-1)(m-k+1)\log J},
 \qquad K>3.0022 ,
$$
uniformly as $J\to\infty$ for integers $m\ge k\ge3$. The [earlier value](../pairs/README.md) is $K>3.00139$. This is a small increase and retains the logarithmic loss. The main change is a way to use the incidence inequality after projecting families of sets.

## 1. A box of allowed exponents

In the notation of [the weights](README.md) all the edges of a family have the same total label $s$ and the probability assigned to a vertex is $p_i=x_i/(1+s)$. This can be a subprobability vector. Use the same rule for rounded sets as [before](ROUND.md). For a power term on an edge of size $t$ maximize
$$
 F(a,p)=\prod_i (h p_i/a_i)^{a_i},\qquad h=\sum_i a_i
$$
over the box
$$
 \min(3,\max(1,t p_i))\ \le a_i\le\ \min(3,\max(2,1+t p_i)).
 \tag{1}
$$
This dominates the previous maximum with exponents between one and two. Indeed, raise any entries below the lower limits until feasible. Throughout any increase of a single entry up to $t p_i$ the partial derivative of $\log F$ is $\log(hp_i/a_i)\ge0$. Use also the maximum with the [pair rule](../pairs/README.md#1-the-setting-and-the-new-rule) on the same pair region as before.

Here is why nothing has to be changed in the pair tables. For a common vertex of edges of sizes $t>f$ the larger-edge excess divided by $t$ is at most $\max(1/t,p_i)$ and at most $2/t$. If $fp_i\le3$ then $(2a_{i,F}-1)/f\ge\max(1/f,p_i)$ for the smaller edge. Otherwise it equals $5/f$. These bounds prove (C) of [RANGE](RANGE.md). Moreover, deleting the same number $d$ of vertices in each edge, leaving both resulting edges nonempty, preserves (C) at a retained common vertex since $t/(t-d)\le f/(f-d)$. For copies with identical labels use the same maximizing exponents in corresponding terms. Choose the exponents once at the original masses and keep them fixed when applying the incidence inequality at another probability vector. Condition (C) involves just those numbers and the sizes.

Thus the new rank inequality applies to the whole family and to the projections used previously. The following details specify all the uses.

* With a rounded reference edge, all the nonsingleton changes in [ROUND](ROUND.md) lose exactly the size of the reference edge less one.
* With an increased pair as reference, the classification and the rank arguments in [the pair proof](../pairs/README.md) are unchanged. Keeping the core and then deleting it costs the same number of vertices for all the terms in that subfamily. In the single-change projection, including changes of a core vertex, every projected term loses precisely the size of the reference edge less one. Changes that use copies have the same exponents on the outside set. Comparisons on one edge using weighted AM–GM hold for any real exponents at least one.
* A residual pair of masses $x,y$ still contributes at most $4xy/(1+x+y)^2$. After the core deletion both partial derivatives of the log term at $(1,1)$ are nonpositive and the log term is concave in the exponents. The bound by the copy restriction follows as before. In the argument for (7) of the pair proof the ratio $v$ is below one, so $v^{a}\le v=\max(v,v^2)$ for **every** $a\ge1$. The upper endpoint two is unnecessary there. All the remaining multiplicity, reservation and normalized-mass bounds use the lower endpoints only.

Applying the pair rule to the new base therefore still gives an admissible weight. It is at least the previous one pointwise. The positive labels determine continuous power maxima, since the box endpoints vary continuously and the optimization can be parametrized by a fixed unit cube. The same genericity cuts and null boundaries apply. For convergence of the power part, the ratio to $t^t\prod_i p_i$ is at most
$$
 3^t\prod_i(1+h p_i)^2\le 48^t
$$
by $h\le3t$ and AM–GM. The [old majorant](../rank/README.md#constants-and-order-of-limits) $t^t/(t!)^2$ remains summable after this multiplication. The rounded region and the pair rectangles have the previous integrable bounds. This justifies the same passage to the integral and order of limits.

## 2. Integrating an increase of a common cap

In this calculation only, write $k,m,\ell$ for counts of three sorts of coordinates, $t=k+m+\ell$. At a fixed input $x$ put $G(c)=\max_{1\le a_i\le c}F(a,p)$ for $2\le c\le3$. As in [the integral proof](INTEGRALS.md#2-optimizing-the-other-terms), the maximizing exponents are
$$
 a_i=[h p_i]_1^c=\min(c,\max(1,hp_i)),\qquad h=\sum_i[h p_i]_1^c .
$$
The sum of the probabilities on the edge is less than one, so the positive root is unique, continuous, piecewise linear and nondecreasing in $c$. The maximizer in this display obeys the upper limits of (1) if
$$
 (c-1)(h-t)\le t.
 \tag{2}
$$
Indeed $(c-1)h\le ct$ and $a_i-1\le (c-1)h p_i/c$ whenever $a_i>1$. Any lower limits still needed can be enforced by raising entries as above. At fixed $x$, condition (2) holds on an initial interval from two. Up to its endpoint we can integrate increments of $G$. On each linearity interval, the chain rule gives
$$
 G'(c)=G(c)\sum_{hp_i>c}\log(hp_i/c).
$$
Terms fixed at one have zero derivative of the exponent, and interior exponents have zero partial derivative of the log term. Ties cause no problem.

Use $T=h/(1+s)$ and $y_i=T x_i=h p_i$. Low, middle and high coordinates have $y_i<1$, $1<y_i<c$ and $y_i>c$, with counts $k,m,\ell$. Put $u_i=1-y_i$ on the low coordinates and $z_i=y_i-c$ on the high ones. Then
$$
 \sigma=\sum z_i,\qquad T=\sum u_i-\sigma,\qquad x_i=y_i/T .
$$
Restrict to $\ell\ge1$ and $T\ge c+\max z_i$. Here $k\ge3$ since $T<k$. Three low labels give at least three pairs of sum less than one in the original coordinates $x_i$, since $T\ge2$. Hence throughout this part of the integral the previous weight is $G(2)$ and the new one is a power term. There is no overlap with the increase from either rounding rule.

At fixed $c$ the log-coordinate Jacobian is $(k+c\ell)/T$ by the rank-one determinant calculation of [the original integral](INTEGRALS.md). In the derivative integral with product measure $\prod dx_i/x_i$ divided by $t!$, summing over coordinate orders and integrating the middle coordinates gives density
$$
 \frac{(k+c\ell)(\log c)^m}{k!\,m!\,\ell!\ T c^\ell}
 \left(\prod_i(1+z_i/c)^{c-1}\right)
 \left(\sum_i\log(1+z_i/c)\right)\prod_i du_i\prod_i dz_i .
$$
The two factors in parentheses have product at least $\sigma/c$. In fact $P=\prod_i(1+z_i/c)\ge 1+\sigma/c$, and $P^{c-1}\log P\ge P-1$.

Use consecutive cap intervals $[a,b]$ of width $1/256$ from two to three. Retain one for a given triple if
$$
 b<k,\qquad (b-1)^2(m+\ell)\le t .
$$
This ensures (2) at the point being integrated, since $h-t\le(c-1)(m+\ell)$. For each such interval restrict further to $T\ge b+\max z_i$. All omitted derivatives are nonnegative. At any fixed $x$ all retained derivatives occur before the endpoint of (2), even when the coordinate counts change. If $c_*$ is that endpoint, the retained increase at this input is at most $G(c_*)-G(2)$. Tonelli's theorem therefore permits this pointwise lower estimate after the change of variables for each $c$.

## 3. Exact volumes

Let $V_k$ be the density of a sum of $k$ independent uniform variables on $[0,1]$. Write $y=T-b$ in this section and define
$$
 Q_r=\int_{y\ge0}\int_{[0,y]^\ell}
       \sigma y^r V_k(b+y+\sigma)\, dz\,dy
 \quad(r=0,1).
$$
The integral with $1/T$ in place of $y^r$ is at least $Q_0^2/(bQ_0+Q_1)$ by Cauchy–Schwarz. Both moments are positive for $b<k$. One retained interval thus contributes at least
$$
 \frac{(b-a)(k+a\ell)(\log a)^m}{k!\,m!\,\ell!\, b^{\ell+1}}
 \frac{Q_0^2}{bQ_0+Q_1}.
 \tag{3}
$$

For $D=k+\ell+1+r$ we have
$$
 Q_r=
 r!\sum_{j=0}^\ell(-1)^j{\ell\choose j}
 \frac{\ell(j+1)+j(r+1)}{(j+1)^{r+2}}
 \cdot\frac{\sum_{i=0}^k(-1)^i{k\choose i}(k-i-b)_+^D}{D!}.
 \tag{4}
$$
To check this, reflect the $k$ unit intervals, so $V_k(b+y+\sigma)=V_k(k-b-y-\sigma)$. Expand this density as the alternating sum of $(k-i-b-y-\sigma)_+^{k-1}/(k-1)!$ with coefficients $(-1)^i{k\choose i}$ by inclusion-exclusion. To impose the upper bounds on $z$, shift $j$ of them by $y$ and use inclusion-exclusion again. With $\sigma'$ the sum after subtracting these shifts, the old $\sigma$ is $\sigma'+jy$. Substitute $v=(j+1)y$. Over $v,z_i\ge0$ the remaining integral is over a simplex of radius $(k-i-b)_+$. The part with $\sigma'$ has coefficient $\ell r!/(j+1)^{r+1}$ and the part with $jy$ has $j(r+1)!/(j+1)^{r+2}$, by monomial integration. They give (4).

## 4. Checking the number

[flexible.py](flexible.py) sums (3) for $3\le k\le10$, $1\le\ell\le4$, $0\le m\le5$, taking
$$
 \log a\ \ge\ 2\sum_{d=1,3,\ldots,11}\frac{((a-1)/(a+1))^d}{d}.
$$
Each contribution is rounded down in units of $10^{-19}$. The resulting increase before multiplication by $\zeta(2)e^{-\gamma}$ is at least
$$
 \frac{8805079285442291}{10^{19}}>0.00088 .
$$
Since the multiplier is greater than $0.923$ and the previous coefficient is at least $3001393898774/10^{12}$, this gives the stated result. A bound on the new coefficient obtained with the rational constants in the checker is $3002207104050/10^{12}$.

From this directory use Python 3.10 or later. The first command checks the increment using the earlier lower bound. The second runs the earlier calculation too.

~~~sh
python -I -B flexible.py
python -I -B flexible.py --base
~~~

## 5. A second computation of the moments

[audit_flexible.py](audit_flexible.py) checks the 27,433 contributions by first fixing $v=y+\sigma$. At this fixed sum, the normalized coordinates $(y,z_1,\ldots,z_\ell)/v$ have uniform simplex measure restricted to the event that the first coordinate is the largest. Write $n=\ell+1$ and let $M$ be the maximum on the unrestricted simplex. Symmetry and radial integration give
$$
 Q_r=\frac{\mathbb E(M^r-M^{r+1})}{n!}
       \int_{[0,1]^k}\left(\sum_i u_i-b\right)_+^{n+r}\,du.
$$
Indeed the ordinary radial density is $v^{n-1}/(n-1)!$, the chance of this particular largest coordinate is $1/n$, and $\sigma y^r$ supplies $v^{r+1}(1-M)M^r$. The cube integral is evaluated recursively by integrating one variable at a time.

Sort the $n$ simplex coordinates in increasing order and take successive differences starting at zero. Multiplying the differences by $n,n-1,\ldots,1$ respectively gives the uniform simplex law again, by a linear bijection with constant Jacobian. Thus $M$ is distributed as a linear combination of uniform simplex coordinates with coefficients $1,1/2,\ldots,1/n$. By the elementary simplex moments, $\mathbb E M=H_n/n$ and $\mathbb E M^2=(H_n^2+\sum_{j=1}^n j^{-2})/(n(n+1))$, where $H_n=\sum_{j=1}^n j^{-1}$. This reproduces the same eight lower sums by $k$. It takes the previous coefficient and the weaker multiplier bound as inputs.

~~~sh
python -I -B audit_flexible.py
~~~
