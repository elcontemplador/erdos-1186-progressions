# Packing windows by step and position

**Research draft · elcontemplador · [Erdős #1186](https://erdosproblemaday.com/problem/1186)**

Write $A(n;5)$ for the minimum number of monochromatic five-term progressions of positive step in a binary colouring of $[n]$. Use the normalization
$$
 \delta_5=\liminf_{n\to\infty}\frac{A(n;5)}{n^2}.
$$

**Conditional on the finite tests below**, the certificate gives
$$
 \delta_5\ge\frac{101173486604}{10^{15}}>\frac1{9900}.
$$
The second verifier independently obtains $101031571653/10^{15}$, also above $1/9900$, from a finite lower sum. A separate [finite estimate](EFFECTIVE.md) gives $A(n;5)>n^2/9900$ for every $n\ge10^{13}$. The problem of determining the order as the number of terms grows remains open.

The chain decomposition and periodic method build on [David Rosa's residue packing](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/residue_packing.md) and [our 186-site calculation](../FIVE.md). Here a position-dependent rule can also vary the starts of different windows on the same chain. The credit for a monochromatic progression can depend on its internal step.

## 1. Local inputs

A window is a binary word of width $w$. Let $T$ count its monochromatic five-term progressions with internal steps from 1 through 45, and $B$ those of step 44. The costs below guarantee $T+bB/2\ge c$ in each window.

| Code | $w$ | $c$ | $b$ | Reason |
|---|---:|---:|---:|---|
| 186 | 186 | 8 | 0 | [Earlier proof for steps up to 45](../FIVE.md) |
| 187 | 187 | 9 | 0 | [FINITE](FINITE.md) |
| 188 | 188 | 10 | 0 | [FINITE](FINITE.md) |
| 190 | 190 | 11 | 0 | [FINITE §6](FINITE.md#6-the-188-site-list-and-its-extensions) |
| 192 | 192 | 12 | 0 | [FINITE §6](FINITE.md#6-the-188-site-list-and-its-extensions) |
| 194 | 194 | 14 | 0 | [WEIGHTED](WEIGHTED.md) |
| 188B | 188 | 12 | 2 | [FINITE §6](FINITE.md#6-the-188-site-list-and-its-extensions) |
| 192B | 192 | 15 | 1 | [WEIGHTED](WEIGHTED.md) |

At internal step $j$ the load of a hit in a window of unit weight is $1+(b/2)[j=44]$. Multiplying the local inequality by a nonnegative weight scales both its guaranteed credit $c$ and each load. We exhibit weights for which the total load of every possible hit in the original colouring is at most one.

## 2. Chains

Let $p$ range over primes up to 45. A positive integer with no prime divisor above 45 is smooth here. A positive integer is rough here if no prime up to 45 divides it. The integer 1 is both. Each positive step splits uniquely as $dv$, where $d$ is rough and $v$ smooth. Put
$$
 P=\prod_{p\le45}(1-1/p).
$$
For each rough $d$ split $[n]$ into chains, one per residue modulo $d$, indexed from zero along each chain. A progression of step $dv$ is in exactly one such chain at this $d$. We use windows with stride $u$ along the chain, with $u$ smooth. A hit of internal step $j\le45$ has step $duj$ in $[n]$, so the unique rough factor is indeed $d$. The only possible clashes arise within the same chain at the same $v=uj$.

For fixed $L\ge2$ the limiting number of chains of length $L$, divided by $n^2$, is
$$
  P\,a_L,\qquad a_L=\frac1{(L-1)L(L+1)}.
$$
For one $d$ the count of length at least $L$ is $(n-(L-1)d)_+-(n-Ld)_+$. Sum over the permitted residue classes of $d$ modulo the product of the primes. Dividing by $n^2$ and integrating in $d/n$ gives $P/(2L(L-1))$. Subtract the corresponding value at $L+1$. We can bound the liminf by any finite sum of contributions and take the supremum of these lower bounds, since the weights are nonnegative.

## 3. Certificate format

[plan.txt](plan.txt) partitions integer chain lengths $L\ge186$ into consecutive bands $x\le L<y$. A zero upper endpoint means infinity. Shorter chains receive no windows. Each header starts with P for positions or R for a periodic selection. All following rows up to the next header belong to that band. Each starts with the stride $u$ and the code from §1 and ends with a positive integer numerator $a\le W=10^8$. The same row is used on every chain in that band.

### Positions · P

A row $(u,\mathrm{code},z,a)$ puts one window at each of $u$ consecutive starts $z,\ldots,z+u-1$, each of weight $a/W$. The condition $0\le z\le x-uw$ guarantees a fit. The row earns $uac/W$ per chain.

Fix $v=uj$. A test of step $v$ beginning at site $t$ occurs precisely once for
$$
 z\le t<z+u(w-4j).
$$
Indeed, dividing $t-z$ by $u$ gives its internal start as quotient and the window offset as remainder. The quotient must be in $[0,w-4j)$. Thus the load of this row in units of $1/(2W)$ is $a(2+b[j=44])$ on one interval. For each $v$ sweep all starts and ends together and bound the sum by $2W$. The mass of a finite band without $P$ is $1/(2x(x-1))-1/(2y(y-1))$.

### Periodic selection · R

A row $(u,\mathrm{code},m,e,a)$ has period $r=w-4$ with $m,e\ge1$, $me\le r$. In each residue class along the chain modulo $u$, use windows starting at subchain indices
$$
  ie+hr,\qquad 0\le i<m,\quad h\ge0,
$$
whenever the whole window fits. The weight is $a/(Wm)$. A test at step $v=uj$ belongs to a unique residue modulo $u$ for this row. The candidate starts form at most $w-4j$ consecutive indices. Selected starts are separated by at least $e$, including across periods, and there are at most $m$ in any period. Hence the row contributes at most
$$
  \frac{a(2+b[j=44])}{2Wm}
   \min\left(m,\left\lceil\frac{w-4j}{e}\right\rceil\right).
$$
For each $v$ add these bounds over the rows with a permitted $j=v/u$ and require the sum to be at most one.

## 4. Two evaluations

[packing.py](packing.py) uses the telescoping sum
$$
  F(D,t)=\sum_{2\le L<t}a_L(L-D)_+
   =\frac{(t-D-1)_+(t-D)_+}{2Dt(t-1)},\qquad F(D,\infty)=\frac1{2D}.
$$
This follows by taking differences in $t$. Write $J(D)=F(D,y)-F(D,x)$ in a given band. For a selected subchain index put $D=u(w-1+ie+hr)$. The number of starts at that index across all residues is $\min(u,(L-D)_+)$. Its contribution to the count weighted by $a_L$ is $J(D)-J(D+u)$. If $m=r$ this telescopes to $J(u(w-1))$ over all indices. Only these full periods occur in the infinite band. For the other rows stop once $D+1\ge y$.

All comparisons of loads use integers. For the gain multiply each $J$ by $10^{27}$ and take the floor, using the floor plus one when subtracting an upper bound. Negative lower estimates can be replaced by zero. Round down again after scaling each periodic row by $ac/m$. The position sums are rounded down per band at the same scale. Multiply the total by $P/(10^{27}W)$.

[audit_pack.py](audit_pack.py) instead counts overlaps on a circle of residues, and uses a heap for the position intervals. It takes only finite lengths. Partition each periodic band into smaller intervals starting at $L$ with width $\max(1,\lfloor L/256\rfloor)$ clipped at the right boundary. Stop the last band at $4096x$. At every interval count only the starts fitting its shortest chain. Indeed, the usable starts are an initial segment of the integers of length $(L-u(w-1))_+$. In each complete period of $ru$ positions there are $mu$ selected starts. The remainder is a succession of groups of width $eu$ with the first $u$ positions selected, stopping after $m$ groups. This lower estimate uses the band mass formula above, scaled by $10^{40}$ and rounded down.

The plan has 155 position bands, 173 periodic bands and 84,707 rows. Linear programming helped choose the rows. The two checkers take only the displayed finite inequalities and the integer plan as mathematical inputs. [controls_pack.py](controls_pack.py) enumerates examples and tests rejection of incorrect loads.
