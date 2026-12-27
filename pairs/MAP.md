# Reading the two-label audit

For [the proof](README.md) at [0175383](https://github.com/elcontemplador/erdos-1186-progressions/tree/0175383c315dc9d459bbd0a8b9215c99593e632e/pairs). Line numbers refer to [pairs/audit.py](audit.py). The case split in §2 and the projection and power arguments in §§1–3 are mathematical inputs. The program checks the resulting inequalities.

After the singleton-copy exception in §2, $3s>1+s$ permits at most two pair types. For a single type use §4. With two types go straight to §5 and split according to whether the remaining labels $C$ are common.

## §4 · One type

Masses are in units of $1/D$, weights, remaining budgets and prices in units of $1/S$, with $D=1000$ and $S=10^9$.

| Lines | What to check |
|---|---|
| [156–183](audit.py#L156-L183) | $\texttt{grid}$ obtains a proposal $w$ from [choose](check.py#L72-L88). At the lower corner $(a,b)/D$ it visits all feasible $(m,n)$. The test $S-mnw\ge0$ for each is (1). |
| [184–201](audit.py#L184-L201) | Rows $(\mathrm{kind},h,T,e)$ contain an upper bound on $g'$, a lower budget and a lower bound on heavy mass. Kind 0 reserves nothing extra, 1 removes the singleton and reserves half, $r\ge3$ reserves $(g/B)^r$ rounded up. Stop at the first zero lower bound on $e$. The audit also tests kind 0 separately. |
| [138–153](audit.py#L138-L153) | $\texttt{unit}$ checks (4) directly from (2). In real units, take $\lambda=\max(x/B,\min(1/3,mx/(BT)))$. The returned price is the upward rounding of $\sqrt{\max(1,mx/(B\lambda T))}/[B(1-\lambda)]$. The two entries enforce $R_D\le1$ and $mxR_D^2/(B\lambda)\le T$. |
| [202–209](audit.py#L202-L209) | Upper endpoints give $u,v$. Lines 204–205 include changes of $C$. The integer charge $uh+(v-u)_+(h-e)=ue+\max(u,v)(h-e)$ is exactly the left side of (5) in units of $1/(SD)$ for the rounded bounds. |

The tightest row has $(a,b,m,n,r)=(158,399,1,1,3)$. In code units $w=113853852$, $(h,T,e)=(1000,621214304,240)$ and $(u,v)=(768610159,1073070461)$. Its charge is $999999988520\le10^{12}$.

## §5 · Two types

[ternary, lines 82–123](audit.py#L82-L123) covers $(m_1,n_1,m_2,n_2)$ with rational boxes in $(s,x_1,x_2,e)$. Code $m=0$ means $x_1\le1/20$ with extra mass $e=(m_1-1)x_1$, including the boundary by continuity from below. Each call to [two_bound, lines 25–70](audit.py#L25-L70) discards an infeasible box or bounds $p_1,p_2,k_1,k_2,z$ via (1) and (3). The helper $\texttt{share}$ uses both endpoints for $ux+v(s-x)$. The helper $\texttt{upper_y}$ uses $U(y,n)\le n/(1+x)^2$.

* [Lines 76–79](audit.py#L76-L79) check (6) when all edges contain $C$. The two upper bounds in the minimum use $1-d_2-n_1y_1=z+m_1x_1$.
* [Lines 71–75 and 79](audit.py#L71-L79) check (7) for changes of $C$. Here $n_1=m_2=n_2=1$, $v<1$ and $vr/h=4r/(3h^2)$.

Any inconclusive box is trisected. Hitting the depth limit fails the run. The largest accepted upper bounds are $1$ and $66067/66096$ respectively.

## §6 · Total

[Lines 210–237](audit.py#L210-L237) recompute the midpoint and four corners for each positive weight. For the [base integral](../weights/INTEGRALS.md), §§1, 3 and 4 correspond to [rounded, strip, moment and high](../weights/check.py#L12-L61). [Lines 240–250](audit.py#L240-L250) with `--arb` use [alternative formulas](../weights/audit.py#L19-L73). The [primary certificate](check.py#L117-L127) uses rational arithmetic throughout.

The [order of limits](../weights/README.md#mean-and-convergence) uses the [same block placement](../rank/README.md#constants-and-order-of-limits), with the mesh fixed and the extra cuts of §6.

For the base sum, see [all 89 terms](../weights/TABLE.md), [CSV](../weights/terms.csv) and [a positive quadrature](../weights/QUADRATURE.md) with an error bound.
