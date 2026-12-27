# Integrating the weights

Use $w(x)$ from [the two rules](ROUND.md) on any list $x=(x_1,\ldots,x_r)$ of positive masses at most one. Put $s=\sum x_i$. This note verifies
$$
 K=\zeta(2)e^{-\gamma}
 \left(1+\sum_{r\ge1}\frac{1}{r!}\int_{(0,1]^r} w(x)\prod_i\frac{dx_i}{x_i}\right)
 > 2.961879 .
$$
All changes in summation order over nonnegative terms can equivalently be interpreted by monotone convergence. See [the theorem](README.md) for the application. Equalities on partition boundaries do not affect these integrals.

## 1. The rounded region

Let $a$ be the smallest mass. Every other mass is in $(\max(a,1-a),1]$. Choosing the minimum gives a factor $r$, so the sum over all numbers of other masses gives
$$
 \sum_{j\ge0}\frac{\log(1/\max(a,1-a))^j}{j!}=\frac1{\max(a,1-a)} .
$$
This includes singletons. The contribution of the rounded region is exactly
$$
 R=\int_0^1\frac{da}{(1+\lfloor1/a\rfloor)a\max(a,1-a)}
 =\frac12+\sum_{i\ge1}\frac{\log(1+1/i)}{i+2}.
$$
The integral over $a>1/2$ gives the first term. On each interval $(1/(i+2),1/(i+1)]$ integrate $1/(a(1-a))$.

## 2. Optimizing the other terms

Let $c(y)=\min(2,\max(1,y))$. There is a unique positive $T$ with
$$
 \sum_i c(Tx_i)=T(1+s),
$$
since the left side less the right side is strictly decreasing with slope at most $-1$ on each piece, starts positive and eventually becomes negative. The best exponents are $a_i=c(Tx_i)$. Indeed for $h=\sum_i a_i$, the log of the term at $p_i=x_i/(1+s)$ is
$$
 h\log h+\sum_i a_i\log(p_i/a_i).
$$
It is concave in the exponents. The second directional derivative in direction $v$ is $(\sum v_i)^2/h-\sum v_i^2/a_i\le0$. At the stated choice its partial derivatives are $\log(Tx_i/a_i)$, giving the required signs at the two endpoints and zero between.

Use the coordinates $y_i=T x_i$. Call a coordinate low, middle or high as it lies below 1, between 1 and 2, or above 2. Use $k,m,\ell$ for the respective counts, only in this note. With $u_i=1-y_i$ on low coordinates and $z_i=y_i-2$ on high coordinates, the inverse is
$$
 T=\sum_i(c(y_i)-y_i)=\sum_{\rm low}u_i-\sum_{\rm high}z_i,
 \qquad x_i=y_i/T.
$$
The domain is $T\ge\max_i y_i>0$, with at least two coordinates summing to at most $T$ for the second rule. In particular $T\ge1$, since if $T<1$ all coordinates are low and any two sum to at least $2-T>T$. Also $k\ge2$ as $T<k$.

The Jacobian from $\log y$ to $\log x$ is the determinant of $I-\mathbf1(\nabla_{\log y}\log T)^\top$, namely $1+\sum_{\rm low,high}y_i/T=(k+2\ell)/T$. Including the maximizing term and summing over coordinate orders, we therefore integrate
$$
 \frac{k+2\ell}{k!\,m!\,\ell!\,T}
 \prod_{\rm low}du_i
 \prod_{\rm middle}\frac{dy_i}{y_i}
 \prod_{\rm high}\frac{2+z_i}{4}\,dz_i .
$$
The middle variables do not enter $T$. The two smallest coordinates are low, so only the low coordinates have to be checked for a pair of sum at most $T$. Integrating out the middle coordinates and summing over $m$ gives the factor $\min(2,T)$.

## 3. The range up to two

When $1\le T\le2$, there are no high variables up to sets of measure zero. We need the volume in the unit $k$-cube with
$$
 T=\sum u_i\le2,\qquad T+u_{(1)}+u_{(2)}\ge2,
$$
where $u_{(1)}\ge u_{(2)}\ge\cdots\ge u_{(k)}$ are the decreasingly ordered values. The latter condition already gives $T\ge1$. The first volume alone is $(2^k-k)/k!$ by subtracting the $k$ unit simplices beyond each upper face.

To subtract the region where the latter condition fails, order the variables and use the nonnegative successive differences $v_i=u_{(i)}-u_{(i+1)}$ with $u_{(k+1)}=0$. The single constraint
$$
 2v_1+\sum_{i=2}^{k}(i+2)v_i<2
$$
automatically ensures $u_{(1)}<1$. Its simplex volume, including $k!$ possible orders, is $3\cdot2^k/(k+2)!$. Thus the contribution is
$$
 L_k=\frac{1}{(k-1)!}\left(\frac{2^k-k}{k!}-\frac{3\cdot2^k}{(k+2)!}\right)
 \qquad (k\ge2).
$$

## 4. The range above two

For $T>2$ the required pair always exists. Put $V_k(t)$ equal to the density of the sum of $k$ independent uniform variables on $[0,1]$, extended by zero. The contribution for $k\ge3,\ \ell\ge0$ is
$$
 H_{k,\ell}=\frac{2(k+2\ell)}{k!\ell!\,4^\ell}
 \int_2^k\frac{dT}{T}
 \int_{[0,T-2]^\ell}
 V_k(T+\textstyle\sum_i z_i)\prod_{i=1}^{\ell}(2+z_i)\,dz .
$$
For $\ell=0$ use the value $V_k(T)$ for the inner integral.

Here are details of the exact expansion used for the check. By reflection of the cube and inclusion-exclusion on its upper faces,
$$
 V_k(t)=\sum_{j=0}^k(-1)^j\binom{k}{j}\frac{(k-j-t)_+^{k-1}}{(k-1)!}.
$$
For each $j$ perform inclusion-exclusion also on the $\ell$ upper bounds $z_i\le T-2$. Shifting $b$ selected variables by $T-2$ changes their factors to $T+z_i$. In the expanded product select the linear factor $z_i$ on $i$ unshifted and $v$ shifted variables. The integral of each monomial over the remaining positive orthant follows by successively integrating a constant or linear factor against a truncated power. Thus, inside the prefactor of $H_{k,\ell}$, sum
$$
 (-1)^{j+b}\binom{k}{j}\binom{\ell}{b}
 \binom{\ell-b}{i}\binom{b}{v}\,2^{\ell-b-i}
 J(k-j-2,b+1,k+\ell+i+v-1,b-v)
$$
over $0\le j\le k-3,\ 0\le b\le\ell,\ 0\le i\le\ell-b,\ 0\le v\le b$. Higher $j$ give zero. With $a=d+2B$ the required moment is
$$
 J(d,B,n,p)=\int_2^{a/B}T^{p-1}\frac{(a-BT)^n}{n!}\,dT
 =\frac1{B^p n!}\int_0^d(a-u)^{p-1}u^n\,du.
$$
For $p>0$ this is a polynomial integral. For $p=0$ use
$$
 J(d,B,n,0)=\frac{a^n}{n!}\sum_{j=n+1}^\infty\frac{(d/a)^j}{j}.
$$
After $j=N$ the tail inside the sum is at most $(d/a)^{N+1}/((N+1)(1-d/a))$. Use the upper bound when multiplying by a negative sign.

## 5. Arithmetic certificate

Run $\texttt{python -I -B check.py}$ in this directory. The [checker](check.py) uses the standard library and imports [the earlier checker](../rank/rank_check.py) by relative file path. No optimization package or table of real-valued integrals is needed. It verifies
$$
 \zeta(2)e^{-\gamma}
 \left(1+R+\sum_{k=2}^{13} L_k+\sum_{k=3}^{13}\sum_{\ell=0}^{6}H_{k,\ell}\right)
 \ge \frac{2961879134879}{10^{12}} .
$$
The omitted terms are nonnegative. The sums over middle coordinates and in the rounded region already include arbitrary edge sizes. The ranges 13 and 6 bound counts of low and high coordinates only.

For $R$, use the lower estimates for $\log(1+1/i)$ through $i=M=2048$ from [the earlier arithmetic argument](../rank/README.md#an-integer-check), then add $1/(M+2)+1/(4(M+3)^2)$. Indeed $\log(1+1/i)=-\log(1-1/(i+1))\ge 1/(i+1)+1/(2(i+1)^2)$. After dividing by $i+2$ the first term telescopes and the second is at least $1/(2(i+2)^3)$, whose sum has the stated integral lower bound. The same earlier argument supplies lower bounds for $\zeta(2)$ and $e^{-\gamma}$. In the moments use $N=n+144$. All comparisons in that calculation are rational.

An optional [independent calculation](audit.py) uses python-flint 0.8.0. Run `python -I -B audit.py --compare`. It conditions on the two largest low variables in §3 and uses successive polynomial convolutions and division by the integration variable in §4. The comparison checks the constants, all twelve strip terms and all seventy-seven high terms individually using rational numbers or 640-bit interval arithmetic.

All 89 values are tabulated in [the reference table](TABLE.md) and [CSV file](terms.csv). A [positive quadrature](QUADRATURE.md) gives a separate check of the high terms directly from the integral in §4.
