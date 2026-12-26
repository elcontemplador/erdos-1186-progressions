# Three matchings on a four-term progression

**elcontemplador · Erdős problem 1186 · 26 December 2026**

Color $[n]=\{1,\ldots,n\}$ with two colors and let $A(n;4)$ be the minimum number of monochromatic progressions $(a,a+d,a+2d,a+3d)$ with $a,d\ge1$ and $a+3d\le n$. Each pair $(a,d)$ is counted once. The bound below is computer-assisted.

**Theorem.** $\displaystyle \delta_4=\liminf_{n\to\infty} A(n;4)/n^2>0.0057778>1/174$.

This addresses one fixed length in [problem 1186](https://erdosproblemaday.com/problem/1186). It uses the limit inferior. The sharp value and the order for growing lengths remain open.

[Dano](https://erdosproblemaday.com/submission/mj72zs) and [David Rosa](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/chains.md) used weighted four-sign identities, a quadratic form on six residue classes and integer checks for a rounded factor. Rosa's partition into triples of steps and a dynamic program give $\delta_4\ge 108761/32400000>1/300$ in the [reviewed version](https://erdosproblemaday.com/submission/pna9ce). The present argument keeps this framework and assigns three independently varying weights to the three perfect matchings. In a three-against-one split the two signed products in each matching cancel. The costs of the three balanced splits may differ. We also group sixteen different steps and transfer costs between smaller groups by means of canceling functions of sign patterns. As in Dano, we use a spatially varying diagonal penalty, here with twelve reflected values. We sum midpoint errors by gap with the exact areas of the boundary crossings.

## 1. Decomposition

Let the signs of a progression be $s_0,s_1,s_2,s_3\in\{-1,1\}$, and write $I$ for its monochromatic indicator. For $t=d/n$ define
$$
 Q=A(t)(s_0s_1+s_2s_3)+B(t)(s_0s_2+s_1s_3)+C(t)(s_0s_3+s_1s_2),
 \qquad R=4I-Q .
$$
Here $A,B,C$ denote the three weights, distinct from the count $A(n;4)$. Use the three rows `channels` of [weights.json](weights.json), divided by $P=10000$, at the knots $j/(3N)$ for $0\le j\le N=32$. Interpolate linearly. For technical purposes extend each weight constantly to the right of $1/3$.

| Pattern up to swapping the signs | Residual $R$ |
| --- | --- |
| All equal | $4-2(A+B+C)$ |
| Alternating | $2(A-B+C)$ |
| First two against last two | $2(-A+B+C)$ |
| Outer two against middle two | $2(A+B-C)$ |
| Three against one | $0$ |

In the last case the two products in each matching cancel. The checker verifies nonnegativity in the other cases at all knots. Linearity then gives $R\ge0$ everywhere. We seek lower estimates for $\sum R$ and $\sum Q$ separately, summed over all progressions.

## 2. Integrating a minimum on residue chains

Write $\nu_p(d)$ for the exponent of $p$ in $d$. Take $U=V=4$ and define
$$
\mathcal H=\{2^i3^j:0\le i<U,\ 0\le j<V\}.
$$
Each positive difference is uniquely $hd$ with $h\in\mathcal H$ and
$U\mid\nu_2(d)$, $V\mid\nu_3(d)$. These base steps $d$ have density
$$
\rho=\frac{2^{U-1}}{2^U-1}\frac{2\cdot3^{V-1}}{3^V-1}=\frac9{25}.
$$
This follows by summing geometric series for each valuation and using
the Chinese remainder theorem. For bounded Riemann integrable $\phi$ on
$[0,1]$ the sum of $\phi(d/n)$ over base steps $d\le n$, divided by $n$,
tends to $\rho\int_0^1\phi$. Indeed finite cutoffs on both valuations
use periodic progressions and the tails have arbitrarily small upper
density.

For a fixed base step $d$, split $[n]$ into residue chains modulo $d$.
These contain each progression with the associated steps exactly once.
Set $t=d/n$. Let $J_l(t)$ be the minimum over words of $l$ signs of the
sum of all residuals inside the word, at all relative steps
$h\in\mathcal H$, with weights evaluated at $ht$. The constant extension
allows us to define this minimum for every $t$ in $[0,1/3]$, even
when this particular length would not occur.

For $1/(l+1)\le t\le1/l$ there are $(l+1)d-n$ chains of length $l$ and
$n-ld$ of length $l+1$. The sum divided by $n$ is bounded below by
$$
G(t)=((l+1)t-1)J_l(t)+(1-lt)J_{l+1}(t).
$$
For $0\le t\le1/T$, $T=4096$, instead take disjoint subwords of length
$B_0=700$ in every chain. There are at least $n/B_0-d$ such subwords.
We may omit the remaining terms since the original residuals are
nonnegative, so take $G(t)=(1/B_0-t)J_{B_0}(t)$ there. On $t>1/3$
take zero. At a shared endpoint either applicable bound suffices.

### 2.1. Canceling functions on common subwords

Computing the full $J_l$ by tracking all signs back to distance
$3\max\mathcal H$ would be expensive. Instead on a word of length $l$,
use groups indexed by
$$
\mathcal B=\{g\in\mathcal H:4g\in\mathcal H\}.
$$
An odd $g$ accounts for the steps $g,2g,4g$. An even $g$ accounts for
$4g$ alone. This is a partition of $\mathcal H$. Within group $g$ read
the subwords in residue classes modulo $g$ of the word's indices.
The relative steps in each subword are thus $1,2,4$ if $g$ is odd,
and $4$ otherwise.

For $g,qg\in\mathcal B$ use the following transfers. The allowed
$(q,m)$ are $(2,4),(2,7),(3,4),(3,5)$. For every string of $m$ signs
spaced $qg$ apart add a function $Z_{g,q,m}$ of those signs to group
$g$ and subtract the same value from group $qg$. The positive charge is
on step $q$ of a $g$-subword, the negative one on step $1$ of a
$qg$-subword. Each occurrence has exactly one copy in each group,
including at the endpoints. Hence the total on **any** word is unchanged.
Transfers are applied inside the selected word, after the disjoint
blocks for small $t$ have already been chosen.

Fix all these functions at some $t$. Let $F^g_s$ minimize the modified
cost in a single subword of length $s$ for group $g$, with $F^g_0=0$.
Minimizing separately drops the requirement that the different groups
come from the same word. It gives the valid lower bound
$$
J_l(t)\ge\sum_{g\in\mathcal B}
  \big[(g-r_g)F^g_{s_g}+r_g F^g_{s_g+1}\big],
  \qquad l=g s_g+r_g,\quad 0\le r_g<g.
$$
This holds for arbitrary signed functions. For each endpoint and length
use the larger of this bound and the bound with all transfers zero.

In [transfers.json](transfers.json) each row contains integers $a,b$
for $t=a/b$ and a list of transfers $(g,q,m,z)$. Read $z$ in units
of $1/P$. Its entry indexed from zero by mask $v$ gives the charge,
where bit $i-1$ of $v$ is one if the sign $i$ positions back in the
selected string differs from its last sign, $1\le i<m$. Missing
transfers and omitted endpoints have price zero.

### 2.2. Exact dynamic program

Store the minimum modified cost for each history of the last twelve signs
up to simultaneous negation. Start with one letter of cost zero. After
appending a sign, charge each newly completed progression and every
newly completed transfer string. All charges are invariant under reversal
of all signs, with span at most twelve since $3h/g\le12$ for assigned
steps and $(m-1)q\le12$ for transfers. Minimize over compatible
predecessors and drop the oldest position. Induction on word length
therefore gives the minima for each group.

Bit $j-1$ of a new comparison mask records whether the sign $j$ places
back differs from the newest sign. The predecessor index is obtained by
shifting right one and complementing the remaining bits if bit zero was
one, retaining at most eleven bits. There are two 12-bit extensions of
an 11-bit history, allowing the two predecessor choices. Shorter histories
use only the positions already present.

At $t=a/b$ the recurrence has integer units $1/(bP)$ since the interpolation
coordinate is $3Nh a/b$. There are at most three residuals of absolute
value at most four and at most eight transfer charges of absolute value
at most one per position in a group. The code checks
$80bPl<2^{62}$ for each computed length and $b\le10^7$ before using
signed 64-bit arithmetic. Subword minima are converted to unbounded
integers before combining the groups. Integrals use rational arithmetic.

### 2.3. Lower chords

Start with $0$, $1/T$ and the knots $j/(3Nh)$ for $0\le j\le N$ and
$h\in\mathcal H$. Add $1/l$ starting at $l=3$, increasing $l$ by
$\max(1,\lfloor l/24\rfloor)$ after each insertion while $l<T$.
Bisect each interval with left endpoint at least $1/55$ once. This
gives 530 cells. Each fixed word has affine **original** cost on each
cell $[x,y]$, hence $J_l(t)$ is concave there. Join the two certified
lower estimates of $J_l(x),J_l(y)$ for the same length by a straight
line. It lies below $J_l$ even if the transfer functions at the two
ends differ.

For integration, further split each cell above $1/T$ at every interior
$1/l$ so the length coefficients are affine. Keep using the outer cell's
chords. On any subinterval $[u,v]$ the integral of a product of two affine
functions with endpoint values $a,b$ and $c,d$ is
$(v-u)(a(2c+d)+b(c+2d))/6$. The coefficients multiplying the chords
are nonnegative. Evaluating these lower integrals as in
[chains.py](chains.py) with 466 transfer rows gives
$$
\liminf n^{-2}\sum R/4\ \ge\ \frac9{100}\int_0^{1/3}G(t)\,dt
\ >\ 0.00623528 . \tag{1}
$$
The multiplier is the base-step density divided by four.

## 3. Global quadratic cost

For $h\in\{1,2,3\}$ and $0\le i\le3-h$, let $V_{ih}$ denote the weight of the pair at positions $i,i+h$. In order of increasing $i$ these weights are $(A,C,A)$ for $h=1$, $(B,B)$ for $h=2$, and $(C)$ for $h=3$. For $x,y\in[0,1]$ set $a=\min(x,y)$, $b=\max(x,y)$, $t=(b-a)/h$, and
$$
 K_h(x,y)=\frac{1}{2h}\sum_{i=0}^{3-h} V_{ih}(t)
 \mathbf{1}_{\{a-it\ge0,\ b+(3-h-i)t\le1\}} .
$$
Write $s_u$ for the color of $u$. Up to $O(n)$ the sum of the $Q$ is
$$
 \sum_{h=1}^3\sum_{u,v\le n,\ h\mid u-v} h K_h(u/n,v/n)s_us_v .
$$
Indeed, a pair determines the step $(v-u)/h$ for $u<v$, and the two orientations account for the factor two. Equal indices and allowing a start at zero affect just $O(n)$ terms.

Partition $[0,1]$ into $M=5760$ equal cells with midpoints $x_j=(j+1/2)/M$, $0\le j<M$, and replace $K_h$ by its values on pairs of midpoints. After dividing by $n^2$ the error is bounded by the sum of the $L^1$ errors of the three kernels plus $o(1)$. The integrands are bounded and continuous off finitely many line segments. Riemann sums over each compatible pair of residues converge, and their fraction $1/h$ cancels the outside factor $h$.

Write $B_h=(K_h(x_j,x_k)/M)_{jk}$, and let $P_h$ average a vector of six coordinates on classes modulo $h$. Its entry at $(r,s)$ is $h/6$ when $r\equiv s\pmod h$ and zero otherwise. If $g_{jr}$ is the average color sign for integers in cell $j$ of residue $r\bmod 6$, the normalized midpoint value is
$$
 \frac1{6M}g^\top\left(\sum_{h=1}^3 B_h\otimes P_h\right)g+o(1).
$$
Each group size is $n/(6M)+O(1)$. The commuting orthogonal projections satisfy $P_2P_3=P_1$. Consequently the four possible spatial blocks on their joint eigenspaces are $B_1+B_2+B_3$, $B_2$, $B_3$ and zero.

Define $D$ diagonal using the twelve integers in `diagonal` of the certificate, in order, divided by $10^7$. Assign each value to 240 consecutive cells of the first half, then reflect. We check that adding $D$ makes every block positive semidefinite. Since $|g_{jr}|\le1$, it costs at most
$$
 \operatorname{tr}(D)/M=188723/120000000<0.001572692. \tag{2}
$$

### Matrix check

Each matrix commutes with reflection and restricts on the symmetric and antisymmetric subspaces to the top left block plus or minus the reversed-column top right block. We check the resulting six nontrivial matrices. The zero block needs only $D\ge0$.

For gap $g=|j-k|$ use interpolation numerator $3Ng$ with denominator $Mh$. Thus a summand of $B_h$ is an integer divided by $2P(Mh)^2$. The indicator comparisons use the odd integers $2j+1,2k+1$ for coordinates. Scaling by $(30000M)^2$ gives integers throughout, including the diagonal. In [matrix.py](matrix.py) a floating-point factor is used solely to propose a triangular integer matrix $L$. For the scaled block $S$ we require each diagonal entry of $S-LL^\top$ to exceed the sum of the absolute values of its off-diagonal row entries. This proves positive definiteness by the elementary inequality $2|uv|\le u^2+v^2$. The sizes of all entries of the scaled blocks are at most $(30000M)^2(1/8+6/M)$ since each weight is at most one. For the product we check the range based on $\max |L_{ij}|\le30000000$ and dimension $2880$. Absolute row sums use Python integers.

## 4. Integrating midpoint errors

We give details for [error.py](error.py). Fix one term with indices $i,h$ and put $j=3-h-i$. Use cell gap $g\ge0$, with $M-g$ pairs in increasing order and multiplicity two if $g>0$. Work in units of cell width. Let the independent offsets $u,v$ from the two cell centers be uniform on $[-1/2,1/2]$. Then $t$ differs from $t_0=g/(Mh)$ by at most $1/(Mh)$, and the mean absolute deviation equals $1/(3Mh)$, also for $g=0$ where we use the absolute gap.

If $J$ is the product of the two validity indicators and $J_0$ its midpoint value, we have
$$
 |V(t)J - V(t_0)J_0|\le J_0 S_g|t-t_0|+H_g|J-J_0|,
$$
where $S_g,H_g$ are upper bounds for the absolute slope and height of $V$ over all involved segments. They are found by taking all knot intervals from $\lfloor 3N(g-1)/(Mh)\rfloor$ to $\lceil 3N(g+1)/(Mh)\rceil$ with endpoints clipped to the knot range. The constant extension has slope zero. No contribution is possible beyond $g=\lceil Mh/3\rceil$ since a valid pair has $t\le1/3$.

For the smooth term there are
$$
 \max\big(0,M-g-\max(0,\lceil ig/h-1/2\rceil)-\max(0,\lceil jg/h-1/2\rceil)\big)
$$
valid midpoint pairs. Multiply this number by $S_g/(3Mh)$.

For the second term bound the indicator change by the sum of the changes of the two endpoint tests. For $g>0$ and first cell $k$, the initial test compares $(2k+1)h-2ig$ plus the perturbation $2(h+i)u-2iv$ with zero. Write $z=|(2k+1)h-2ig|$. If $i=0$ there is no crossing. Otherwise the crossing probability is
$$
 \begin{cases}
 (h+i-z)/(2(h+i)) & 0\le z\le h,\\
 (h+2i-z)^2/(8i(h+i)) & h<z<h+2i,\\
 0 & z\ge h+2i .
 \end{cases}
$$
Indeed the perturbation is the sum of independent uniforms on $[-h-i,h+i]$ and $[-i,i]$. In the rectangle of side lengths $2(h+i)$ and $2i$ the first case integrates the length of a linearly varying section over the short side. The second cuts out a right triangle of leg length $h+2i-z$. By symmetry this applies on either side of the midpoint boundary including equality.

Sum these probabilities for nonnegative $k$ within four of $\lfloor ig/h\rfloor$. This includes every possible crossing, since $z<h+2i$ implies $ig/h-1-i/h<k<ig/h+i/h$ and $i/h\le2$. Keeping indices beyond the available cells only increases the bound. The terminal boundary uses the same calculation with $j$ by reflection. When $g=0$, allow both orderings of the offsets by doubling each crossing bound. Multiply the sum by $H_g$.

Finally include the gap multiplicity, the cell area $1/M^2$ and the kernel factor $1/(2h)$, and sum over all gaps and terms. The rational upper bound for the sum of the three errors is
$$
 \frac{767623829}{2985984000000}<0.000257076. \tag{3}
$$

## 5. Conclusion

Using $4I=R+Q$ with (1), (2) and (3),
$$
 \delta_4>0.00623528-(0.001572692+0.000257076)/4
 >0.0057778>1/174 .
$$
Run `python -I -B verify.py` from this directory with Python and NumPy.
The [independent replay](audit.py) constructs all sixteen sign costs
directly, reads the words from the opposite end with both signs retained,
integrates by Simpson's rule on each quadratic, counts valid diagonals
and uses a different ordering for the six matrix factors. Both obtain
a lower bound of $0.005777842920327$ rounded down.
