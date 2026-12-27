# A positive quadrature for the base sum

This is a second route from [the defining integrals](INTEGRALS.md#4-the-range-above-two) to the [table](TABLE.md). It uses neither the alternating expansion of $H$ nor its moment routine. Run `python -I -B quadrature.py` with Python 3.10+ and python-flint 0.8.0. The optional `--compare` loads [the earlier convolution audit](audit.py) only after the new calculation.

## A density recurrence

Write $t=T-2$. Let $F_{k,a,b}(s)$ be the density of the sum of coordinates on a box with $k$ sides of length 1 and $a+b$ sides of length $t$. Use Lebesgue measure multiplied by $\prod_{i=1}^b (2+z_i)$ on the last $b$ coordinates. Do not normalize its mass. Reflection of the $k$ unit intervals gives
$$
 H_{k,\ell}=\frac{2(k+2\ell)}{k!\ell!\,4^\ell}
 \int_0^{k-2}\frac{F_{k,0,\ell}(k-2-t)}{2+t}\,dt.
$$

Return zero outside the support. In one dimension the density inside is the specified weight. Otherwise put $p=s/(k+(a+b)t)$ and $q=1-p$. Write $F_k,F_a,F_b$ for the densities with the indicated count decreased by one. Omit terms with zero multiplicity. Then
$$
\begin{aligned}
(k+a+2b-1)F_{k,a,b}(s)
 &=k[pF_k(s)+qF_k(s-1)]\\
 &\quad+at[pF_a(s)+qF_a(s-t)]\\
 &\quad+bt[2pF_b(s)+(2+t)qF_b(s-t)]\\
 &\quad+b(2+pt)F_{k,a+1,b-1}(s).
\end{aligned}
$$
All terms have nonnegative coefficients inside the support.

To see this, fix $s$ and use the vector field with components $x_i-p d_i$, where $d_i$ is side $i$'s length. Its sum of components is zero on the slice $\sum x_i=s$. Integrate the divergence of this field times the weight over the slab $s\le\sum x_i\le s+\varepsilon$, divide by $\varepsilon$ and let $\varepsilon$ decrease to zero. The top face contributes $F_{k,a,b}(s)$ since the sum of components there is $\varepsilon$ and surface measure divided by $\sqrt{k+a+b}$ gives the density. The bottom contributes zero. The box faces give the first three lines on the right, with normal components $p d_i$ and $q d_i$. The divergence contributes $(k+a+b)F_{k,a,b}$ plus one term for each differentiated weight. Use $z_i-pt=(2+z_i)-(2+pt)$ in those terms and rearrange. The computation is away from slice knots.

## Error bound

Before division by $2+t$ the numerator is polynomial of degree at most $k+2\ell-1\le24$ between successive cuts
$$
 \{j/h:0\le j\le11,\ 1\le h\le7\}.
$$
Here is a degree argument that also handles coincidences of knots. Before substituting $s=k-2-t$, represent the density as a sum of coefficients polynomial in $t$ times $(s-i-jt)_+^r$ with $0\le i\le k,\ 0\le j\le\ell$. For $r=0$ use the positive half-line indicator. Start with one unit interval, the difference of two indicators. Adding a side of length $d=1$ or $d=t$ convolves each term against $(A+Bz)\mathbf1_{[0,d]}(z)$. Write $y=s-i-jt$. The term from the whole positive half-line is
$$
 U(y,A)=\frac{A y_+^{r+1}}{r+1}+\frac{B y_+^{r+2}}{(r+1)(r+2)}.
$$
Subtract $U(y-d,A+Bd)$. Thus the representation persists without ordering any knots. Total degree rises by at most one for a unit side, or two for a weighted side. This argument only locates the polynomial pieces. The program evaluates them by the positive recurrence above.

At any recursive call the residual sum has the form $s=i-ht$ with integer $i\le11$ and $1\le h\le7-a-b$. Equality to zero or to $k+(a+b)t$ at positive $t$ would give a cut in the displayed set. The program checks strict separation.

On any resulting interval $[u,v]$ of midpoint $c$ put $x=(c-t)/(2+c)$. The script checks $|x|\le (v-u)/(4+u+v)\le1/10$. Multiplying the integrand by $1-x^{20}$ cancels the denominator, leaving a polynomial of degree at most $24+19=43$. The 22-point Gauss–Legendre rule integrates this polynomial exactly. Both the integral and the quadrature have positive weights, so for the unmodified quadrature value $Q$ the true integral lies in
$$
 [(1-10^{-20})Q,\ Q/(1-10^{-20})].
$$
The [program](quadrature.py) encloses the nodes, weights, evaluations and this last enlargement with Arb. It uses the closed form of [§3](INTEGRALS.md#3-the-range-up-to-two) for $L_k$. The two-label gain is a separate input from [the pair calculation](../pairs/MAP.md).
