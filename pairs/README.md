# Two replaceable labels and a coefficient above three

**Partial result · elcontemplador · 27 December 2026 · [Erdős #1186](https://erdosproblemaday.com/problem/1186)**

In a two-colouring of $[n]$, let $A(n;k)$ be the minimum possible number of monochromatic $k$-term arithmetic progressions with positive difference and put $\delta_k=\liminf_n A(n;k)/n^2$. With $m\ge k\ge3$ and $J=\lfloor(m-1)/(k-1)\rfloor$, uniformly as $J\to\infty$ we obtain
$$
 \delta_k\ge (K-o(1))\frac{A(m;k)}{2(m-1)(m-k+1)\log J},
 \qquad K>3.00139.
$$
See [the block argument and credits](../weights/README.md) for the placement, prime-density calculation and earlier bounds. The logarithmic loss remains and the asymptotic order is open. The change here is to the weights for sets in which **exactly one pair** of labels has sum at most one.

This note uses [the rank condition](../rank/RANK.md#label-criterion), [the power inequality](../weights/POWERS.md) and [rounding for a single change](../weights/ROUND.md). The last section gives the exact certificate. With Python 3.10 or later run `python -I -B check.py` in this directory.

## 1. The setting and the new rule

Consider a finite family of distinct sets, called edges. Each vertex has a mass in $(0,1]$. Every edge has the same total mass $s_*$ and the union of all edges has mass at most $1+s_*$. We may assume the genericity cut on labels within each edge from [the block argument](../weights/README.md). Explicitly, if the largest edge has at most $h\ge2$ vertices and the union at most $N_*$ vertices, we assume that no nonzero integer relation on any one edge has all coefficients of magnitude at most $(2h)^{N_*}$. This is the full cutoff used for the minor argument. In particular all labels on an edge are distinct and there is no nontrivial relation on them with coefficients in $\{0,1,-1\}$. Moreover:

1. We can close the family under exchanging vertices of **the same mass**, including all combinations of copies. Every new edge satisfies the same cut and the number of vertices has not grown. The minor criterion gives the hereditary rank condition on the enlarged family.
2. Deleting vertices common to a subfamily from all its edges preserves its hereditary rank bound. There is also a projection for single changes. For an edge $E$ take any subfamily consisting of edges that replace just one member of $E$ by some nonempty outside set $D$. Then the family of the $D$ satisfies the rank condition. Indeed for any outside $I$ containing such sets of maximum size $r$, the original incidence vectors on $I\cup E$, including $E$, have affine dimension at most $|I|-r+1$. The single changes lie on the hyperplane with sum $|E|-1$ on $E$, which excludes $E$. Their dimension is at most $|I|-r$, also after projection to $I$. Distinct changes give distinct sets $D$, since the total on $D$ identifies the missing member.

Let $w_0$ be the previous [two-rule weight](../weights/ROUND.md). Its power terms use exponents between one and two. The new weight is at least $w_0$. Only consider increasing it on
$$
 E=C\cup\{x,y\},\qquad 1/20\le x<y,\qquad
 1/2<s=x+y<1,\qquad c>1-x\quad(c\in C).
$$
We identify vertices with their masses when no ambiguity results. The pair is unique, and $C$ may be empty. Write $B=1+s$. On the indicated pairs, the finite rectangle rule in §4 gives a value $W(x,y)$, zero where no rectangle applies. Set
$$
 w(E)=\max\{w_0(E),W(x,y)\}.
$$
On all other edges keep $w_0$. In particular any edge containing two different pairs of sum at most one has its old power weight.

The rule will obey
$$
 W(x,y)\le 1/N(x,y),\qquad
 N(x,y)=\max_{i,j\ge1:\ (i-1)x+(j-1)y\le1}ij , \tag{1}
$$
where $i,j$ are integers. This is the natural restriction from offering copies of the pair. The old power weight on an edge containing $C$ and a residual pair $x,y$ is bounded by
$$
 4xy/B^2\le 1/N(x,y).
$$
To see this, delete $C$ by normalized weighted AM–GM as in the power lemma. The best exponents on the remaining pair are one since $2y\le B$, by the [concavity calculation](../weights/INTEGRALS.md#2-optimizing-the-other-terms). Finally $ix+jy\le B$ gives $4ijxy\le B^2$.

## 2. Classification around an increased edge

If no edge gains weight, the old theorem suffices. Otherwise close under copies as above and fix an increased edge $E=C\cup\{x,y\}$. Every competitor lacks vertices of $E$ of total mass at most one. A competitor missing a member $c$ of $C$ must keep **every other vertex** of $E$. If it replaces $c$ by a singleton, the remaining mass outside $E$ and this singleton is at most $1-c<x$. Then these two edges are the whole family. Indeed the extra copy of $c$ cannot be used with the original, and no other available mass can replace even the smallest label. Their total weight is at most $2/N(x,y)\le1$.

Hence any change of $c$ replaces it by at least two vertices. Such an edge contains the pair $x,y$ and another pair of sum at most one, so uses the power rule. If a change of $c$ occurs there can be no extra copy of any label of $E$. The replacement cannot contain a copy of a retained label, and the remaining mass is less than $x$. A replacement of $c$ by a set of size at least two also cannot use a copy of $c$ itself.

For the other edges delete $C$ temporarily, leaving sets of total $s$ in mass budget $B$. The residual pairs form types $(x_i,y_i)$ with $x_i<y_i$ and $x_i+y_i=s$. Different types have disjoint labels because one mass determines its partner. A type has $m_i$ copies of $x_i$ and $n_i$ copies of $y_i$. Each of its $m_i n_i$ pairs occurs by closure. Every larger residual set meeting a type uses only one vertex of that type, since two equal labels are impossible and a pair already has total $s$. Each larger residual set has at least three pairs of sum at most one, hence its original weight is a power term.

Because $3s>B$, there are at most two pair types, and with two types there is no residual singleton. With one type there is at most one residual singleton, of mass $s$. Its original edge has weight $1/2$ because all labels there exceed $1/2$. If present, this singleton rules out any change of $c$. Indeed $c+s>1$ would force the singleton into the replacement together with the retained $x,y$ in the original edge, contradicting genericity.

## 3. Charges for single changes

With one type, or using either type as reference when $C$ is common, choose one representative of each of the two masses of that type. In larger residual sets replace any copy of a reference mass by its representative, leaving every other vertex unchanged. By closure the resulting sets are still present. Each larger residual set meeting the type now gives a single change of the reference pair, counted with the multiplicity of the retained label. Here and below a single change of a pair is understood in the original family with $C$ present. Any single changes of $C$ itself can be included for the original reference edge. We will apply the projection in §1 to these changes, always counting each distinct outside set once after removing the multiplicity. Indeed an outside set has total equal to the mass of the missing vertex. It uses no copies of reference labels. Within a class the same exponents can be used for each copy.

For a pair change let $a$ be the retained mass and $m$ its multiplicity. Its outside set $D$ has at least two vertices. Delete $C$ by AM–GM. For a probability vector $q$ on outside vertices, let $P_D(q)$ denote the power term on $D$ with the retained exponents from this change. Compare the full term with the one using probability $\lambda$ on the retained label and $(1-\lambda)q_j$ on $j\in D$. For
$$
 \lambda\ge a/B,\qquad R_D=\max_{j\in D}\frac{x_j}{B(1-\lambda)q_j}\le1,
$$
the multiplicity times the original term is at most
$$
 \frac{ma}{B\lambda} R_D^2 P_D(q). \tag{2}
$$
Here $x_j$ is the mass of outside vertex $j$. The first ratio uses exponent at least one, the other ratios have total exponent at least two, and removing the label of probability $\lambda$ uses weighted AM–GM again. Common normalization in the projected family gives $\sum_D P_D(q)\le1$.

Two useful consequences follow. If the total available mass is at most $g\le1$, take $q$ proportional to mass and $\lambda=\max(1/3,a/B)$. Then $B(1-\lambda)\ge1$, and (2) costs at most $g^2 U(a,m)P_D(q)$, where
$$
 U(a,m)=
 \begin{cases}
  27ma/(4B^3)&3a\le B,\\
  m/(B-a)^2&3a\ge B.
 \end{cases} \tag{3}
$$
Alternatively fix a total charge $0<T\le1$ and require $q_j\ge x_j P(a,m,T)$ for each outside vertex that can occur in such a change, where
$$
 P(a,m,T)=
 \begin{cases}
  1/(B-ma/T)&3ma\le BT,\\
  \sqrt{27ma/(4B^3 T)}&3ma\ge BT,\ 3a\le B,\\
  \sqrt{m/T}/(B-a)&3a\ge B .
 \end{cases} \tag{4}
$$
Then (2) costs at most $T P_D(q)$. In the first range use $\lambda=ma/(BT)$ and in the others the choice from (3). To check this, write $R_D\le 1/(B(1-\lambda)P(a,m,T))$. In the first range the right side is one and $ma/(B\lambda)=T$. In the last two it is $\sqrt{BT\lambda/(ma)}\le1$. The formulas agree on the boundaries. The price is nondecreasing in $a,m$ and nonincreasing in $B,T$.

A change of $c\in C$ can instead be bounded by first removing all of $E\setminus\{c\}$. Its term is at most the outside term on masses $x_j/(1+c)$. Hence it suffices to assign each possible outside vertex probability at least $x_j/((2-x)\sqrt T)$, since $c>1-x$.

## 4. One type and construction of the rectangle weights

Write $m,n$ for multiplicities of $x,y$. All copies of the reference pair have the increased weight $W$. The remaining mass budget outside $C$ and these two classes is
$$
 g=1-(m-1)x-(n-1)y.
$$
We reserve $mnW$ from the unit budget. There are three cases for other edges containing $C$ and avoiding both classes after deletion of $C$.

* If a residual singleton occurs, reserve a further $1/2$ and reduce $g$ by $s$ for the single changes. A singleton cannot be in a larger residual set, and another set avoiding both classes would require $3s$ altogether.
* Otherwise, if any residual set avoids the two classes, let $r\ge3$ be the least such size. Their total weight is at most $(g/B)^r$ by removing $C$, normalizing the available masses and using the power lemma. Reserve this amount. At least $e$ of the outside mass is on labels above $x$, where $e=0$ if $rx\ge s$ and $e=s-(r-1)x$ otherwise. Indeed a size-$r$ set of mass $s>rx$ must have a label above $x$. At most $r-1$ of its labels are at most $x$.
* Otherwise no further reservation is needed. Use $e=0$ here and in the singleton case.

For the remaining single changes use (4) with $T$ the budget after reservations. Write $g'$ for the outside mass bound after the possible singleton deduction. If $g'<x$ there is no possible change and only nonnegative budget is needed. Otherwise require $T>0$. Put
$$
 u=P(x,m,T),\qquad v=P(y,n,T).
$$
Set $u=0$ when $g'<y$, and $v=0$ when $g'-e<x$. Indeed a change retaining $y$ must replace $x$ using only labels of mass at most $x$. If changes of $C$ are possible, increase $u$ to at least $1/((2-x)\sqrt T)$. It suffices to do this with $m=n=1$ and no singleton. A sufficient condition is
$$
 (g'-e)\max(u,v)+eu\le1. \tag{5}
$$
This allocates the larger price on labels at most $x$, and price $u$ on the others. Any unallocated probability can be added anywhere. As a result all single changes together use at most $T$.

**Finite rule.** In [check.py](check.py) use mesh $D=1000$. Take open rectangles with lower ends $a/D,b/D$ and side $1/D$, where $a\ge D/20,\ b>a,\ a+b\ge D/2,\ a+b+2\le D$. Outside the rectangles use no increase. On a rectangle use a common weight $W$. The initial candidate is $1/N$ at the lower corner rounded down in units $10^{-9}$, so (1) holds throughout. The function $\texttt{choose}$ tries it and then, if needed, up to five smaller candidates. Only candidates passing $\texttt{safe}$ are used. A zero return gives no increase.

Here is why the checks cover the whole rectangle.

* Use the lower endpoints for the budget consumption by extra copies and for $s$. This bounds $g$ from above, and $B$ and any singleton deduction from below. Loop through every pair of positive multiplicities possible at this lower corner. Exclude a case only if its minimum required mass is unavailable even with these bounds.
* When $g\ge s$ in these bounds, check the singleton case, then $r=3,4,\ldots$ through the first row with lower bound zero for $e$. Use the lower endpoint of $y$ and the upper endpoint of $x$ in the condition $y>(r-1)x$ and in $y-(r-2)x$. This lower bounds $e$. The last row dominates all larger $r$ and the case with no avoiding set because $g/B<1$. If $g<s$ only the case with no avoiding set is needed.
* Use the upper endpoints in the prices (4) and the extra price for changes of $C$. Use lower endpoints to test when a change is impossible. Equation (5) increases with $g',u,v$ and decreases with $e$. Reservations are rounded up and available budgets down. Prices are rounded up by integer division or integer square root. In particular $\lceil\sqrt{p/q}\rceil=1+\lfloor\sqrt{\lfloor(p-1)/q\rfloor}\rfloor$ for positive integers.

Thus if there is just one type its full weight is admissible. Verification of (5) is built into the definition, so any discarded rectangle merely reduces the gain.

## 5. Two types

Write the two types as $x_1<x_2<y_2<y_1$ with $x_i+y_i=s$. Put
$$
 d_i=(m_i-1)x_i+(n_i-1)y_i,\qquad
 z=1-s-d_1-d_2,\qquad
 k_i=\max(U(x_i,m_i),U(y_i,n_i)).
$$
Here $z\ge0$ bounds the mass left over after the two groups. We have $x_2\ge1/20$ as some weight increased. Let $p_i=m_i n_i/N(x_i,y_i)$. When $x_1<1/20$ use $p_1=4m_1 n_1 x_1 y_1/B^2$ instead, since that type cannot have increased weight. In both cases $p_i$ bounds the contribution from all copies of the type.

Every larger residual set meets some group because $z<s$. First handle those that miss group 2. They meet group 1 and the rest uses only the leftover mass $z$. Their total is at most $k_1 z^2$ by (3) and projection at a type 1 edge. All remaining larger residual sets meet group 2. They cannot use any of the $n_1$ copies of $y_1$ since even $x_2+y_1>s$.

**If every edge contains $C$**, use (3) and projection at type 2 for the remaining sets. The total including the pairs is bounded by
$$
 p_1+p_2+k_1z^2+k_2(1-d_2-n_1y_1)^2. \tag{6}
$$

**If some edge misses a member of $C$**, its missing mass $c$ has a replacement of size at least two and total $c$. Recall that the increased reference pair has no extra copies in this case. All vertices in the other type with mass at least $x$ have to occur in this replacement, since outside the reference edge and the replacement the remaining mass is at most $1-c<x$. But the replacement cannot include both masses of the other type because that would give a relation with the retained $x,y$ on one edge. Thus the original reference pair is type 2, the unique vertex of mass $y_1$ occurs in every such replacement, and no copy of $x_1$ does. In particular
$$
 m_2=n_2=n_1=1,\qquad m_1x_1<x_2.
$$
Use the single-change projection at type 2 simultaneously for changes of $C$ and the remaining larger residual sets. Give the vertex of mass $y_1$ probability $3y_1/4$ and share the remaining probability in proportion to the remaining masses in the outside pool. Thus the mass to probability ratio on this remainder is at most
$$
 r=\frac{1-y_1}{1-3y_1/4}\le1.
$$
Type 2 pair changes use only the remainder and cost at most $k_2r^2$ times their respective projected terms by (2). For a change of $c$ put $h=2-x_2,\ v=4/(3h)$. Here $h>3/2$ and $v<8/9$. The ratio for the required vertex of mass $y_1$, after deleting the retained labels, is at most $v$ because $1+c>h$. Its exponent is at most two. At least one other vertex is needed, with ratio at most $r/h<1$. Thus in place of (6) use
$$
 p_1+p_2+k_1 z^2+\max\left(k_2r^2,\max(v,v^2)\frac rh\right). \tag{7}
$$

**Exact verification of (6) and (7).** [two.py](two.py) checks that each expression is at most one by rational bisection. The variables are $s,x_1,x_2$. Both $n_i\le2$ because $y_i>1/4$ and $d_i\le1-s<1/2$. For each $x_i\ge1/20$ it suffices to take $m_i\le11$ by the same budget. Below that threshold, use a fourth variable $e=(m_1-1)x_1\in[0,1/2]$ in place of the multiplicity. Indeed $m_1x_1=x_1+e$ is all that is needed in $p_1$ and $U(x_1,m_1)$. The code denotes this case by $m=0$.

On each closed box intersect the coordinate bounds with $x_1\le x_2\le s/2$. Bound $d_i$ below, hence $z$ above. In (6) use the lower bound on $y_1$. In (7) the function $r$ decreases with $y_1$, and $h$ decreases with $x_2$. For $N$ use feasible extra copies at the upper mass endpoints and also $(m_i+1)(n_i+1)$ since $m_i x_i+n_i y_i=s+d_i\le1$. For (3), the first branch increases with the numerator mass and decreases with $B$. If the upper mass bound for $y_i$ permits the second branch, $n_i/(1+x_i)^2$ is an upper bound throughout, since $27y_i(B-y_i)^2\le4B^3$ on the first branch and $B-y_i=1+x_i$ on both. If the resulting upper estimate exceeds one, bisect the box. A depth limit causes failure. The two checks visit 2,334 and 1,560 boxes, respectively.

## 6. Integral gain

Keep the cutoffs, genericity and order of limits in the [previous proof](../weights/README.md). For fixed mesh add to the tolerance cuts the finitely many coordinate boundaries of the rectangles and the pair sum $1/2$. All new exceptional sets have measure zero in the limit. The previous cut at pair sum one also controls the heavy labels. Continuity of the maximum handles equality with the old weight.

For fixed $x<y$ in a rectangle, all additional labels lie in $(1-x,1]$. Their total factor after summing over all counts is
$$
 \sum_{j\ge0}\frac{\log(1/(1-x))^j}{j!}=\frac1{1-x}.
$$
Ordering the two smallest labels absorbs the choices of these positions in the symmetric product measure. The gain series converges, as $x,y\ge1/20$. Since the old weight is at most $4xy/B^2$ after dropping all larger labels, the gain in the series before multiplication by $\zeta(2)e^{-\gamma}$ is at least the sum over rectangles of the positive part of the integral
$$
 \iint\left(\frac{W}{xy(1-x)}-\frac4{(1-x)(1+x+y)^2}\right)dx\,dy.
$$
Both terms before subtraction are separately convex in each variable, as is also seen by taking logarithms. Use the midpoint for a lower bound on the first and the average at the four corners for an upper bound on the second. Multiply by the cell area and round outwards in units of $10^{-17}$. This verifies a gain of at least
$$
 \frac{4278509242099534}{10^{17}}
$$
from 154,206 positive contributions out of 162,050 rectangles. [check.py](check.py) uses the [previous checker](../weights/check.py) for the base and the two standard constants. It adds the new contribution to the full rational lower bound on the base, before truncating. Together these give $K\ge3001393898774/10^{12}$.

## Reproduction and cross-check

From the repository root run

~~~sh
python -I -B pairs/check.py
python -I -B pairs/audit.py
~~~

Both commands use only the standard library. The second takes the proposed weights from the first and independently checks admissibility. It computes the probability bound directly from (2), checks the no-reservation case separately, and uses fractions at midpoints and corners. It tests 1,562,900 multiplicity choices on the 154,375 rectangles with positive proposed weight. There are 3,214,508 rows including the different reservations. The largest rounded left side of (5) is $999999988520/10^{12}$ for lower corner $(158,399)/1000$, $m=n=1$ and $r=3$. For two types it uses rational trisection and different interval bounds, without importing [two.py](two.py).

Optionally add `--arb` to the second command with python-flint 0.8.0 installed. This also recomputes the base by the [alternative integral calculation](../weights/audit.py) and evaluates the combined lower sum using ball arithmetic. It gives a slightly larger value, approximately $3.00139389882809$.
