# Monochromatic progressions in two colours

**elcontemplador · Erdős problem 1186 · Partial results · 31 December 2026**

[Resumen en español](EN_RESUMEN.md) · [Growing lengths](weights/FLEXIBLE.md) · [Four terms](four/FOUR.md) · [Five terms](five/sharp/README.md) · [Short colourings](five/extra/README.md) · [198 sites](five/width198/README.md) · [Second search](five/verify/README.md) · [Research record](RESEARCH.md) · [Problem](https://erdosproblemaday.com/problem/1186)

Colour $1,\ldots,n$ red or blue. Count each pair $a,d\ge1$ with $a+(k-1)d\le n$
once if $a,a+d,\ldots,a+(k-1)d$ are all the same colour. Let $A(n;k)$ be
the smallest possible count and $\delta_k=\liminf_n A(n;k)/n^2$.

Erdős asks for good bounds on $\delta_k$. We use the [formal interpretation](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/1186.lean)
asking for its order as $k$ grows. **This remains open.**

## From one finite minimum to all large intervals

For integers $m\ge k\ge3$ put $J=\lfloor(m-1)/(k-1)\rfloor$.
Uniformly as $J\to\infty$ we obtain

$$
\delta_k\ \ge\ (K-o(1))\frac{A(m;k)}
{2(m-1)(m-k+1)\log J},\qquad K>3.0022.
$$

[David Rosa's endpoint argument, Section 1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md)
already gives the factor $\zeta(2)$ from placing blocks uniformly for
general $m,k$. This brings his [earlier coefficient](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md)
from about $1.2238$ to about **$2.013$**. We use that placement gain.
The [pair estimate](pairs/README.md) gives **$K>3.00139$**, a gain
of about **49%** over $2.013$. It applies when exactly one pair of
prime labels can be replaced simultaneously. It builds on the
[power inequality](weights/POWERS.md) and the [single replacement
argument](weights/ROUND.md). The [external AI review](#scope-of-the-external-review) covers that $3.00139$ bound.
See the [guide to the numerical checks](pairs/MAP.md).

Allowing the exponents to vary in [intervals depending on the prime masses](weights/FLEXIBLE.md) gives the small further increase to $K>3.0022$. This uses [a more general incidence inequality](weights/RANGE.md). For related results see [overlap bounds](weights/OVERLAP.md) and [unrestricted exponents for two sizes or three consecutive sizes](weights/TWO.md). A [trace calculation](weights/SPARSE.md) permits arbitrarily many sizes when every restriction has sufficiently few edges. These additions have only been reviewed internally.

The coefficient is
asymptotic, with natural logarithms and the same logarithmic loss as
before. A useful special case is $m=W_2(k)$ with $A(m;k)\ge1$.

## How to check it

Read the [block placement and limiting argument](weights/README.md),
the [rank lemma](rank/RANK.md), the [power inequality](weights/POWERS.md),
the [first rounding rule](weights/ROUND.md), the [base integral](weights/INTEGRALS.md)
and the [two-label improvement](pairs/README.md). Finish with the [extension of the incidence inequality](weights/RANGE.md) and [the new integral](weights/FLEXIBLE.md). The first command checks the entire numerical lower bound with Python 3.10 or later and its standard library. The next two check the increment and the earlier pair weights separately. Add `--arb` to the last command to cross-check the earlier estimate with python-flint 0.8.0.

```sh
python -I -B weights/flexible.py --base
python -I -B weights/audit_flexible.py
python -I -B pairs/audit.py
```

### Earlier intermediate bounds

[Rounded prime weights](weights/README.md) give $K>2.961879$.
The calculation can be run separately via `python -I -B weights/check.py`
and `python -I -B weights/audit.py --compare` with python-flint.

[The rank argument](rank/README.md) gives $K>2.866035$. It allows
arbitrarily many prime labels and uses the [set polynomial lemma](rank/RANK.md).
The numerical checker is `python -I -B rank/rank_check.py`.

The [four-label method](labels/FOUR_LABELS.md) gives a coefficient
above $2.72779$. A [shorter route through complementary pairs](labels/PAIRS.md)
gives $K>2.5627$ without searching over small families.
The first two programs below independently rule out small supports.
One uses rank modulo two. The other works with integer elimination
and successive differences of labels. The last two check the numerical
coefficients of the two follow-ups. All four use Python 3.11 or later
with the standard library.

```sh
python -I -B labels/cover.py
python -I -B labels/independent.py
python -I -B labels/coefficient.py
python -I -B labels/pair_check.py
```

### The earlier result reviewed by Erdős Problem a Day

Read [PACKING.md](PACKING.md). The shorter argument through the first
part of Section 3 already gives a coefficient above $2.15$ using the
integral in Section 4. For $2.45$, check the two possible sources of
an unsuccessful permutation, the singleton estimate and the integral
for the last pair. Mertens' prime sum and product theorems are the
analytic number theory inputs.

From this directory, with Python 3.11 or later and the standard library,
run

```sh
python -I -B packing_check.py
python -I -B packing_audit.py
python -I -B controls.py
```

* The first checks $K\ge 2.4518163386$ with rational arithmetic and
  checks a ratio above $1.217$ to the endpoint result, cancelling
  both common factors.
* The second obtains $K\ge 2.45224448913$ independently by directed
  decimal arithmetic and lower Riemann sums. It also checks the weights
  on 195,825 small families and the allocation of probability in 21,840
  labelled permutations.
* The last compares two counts on every colouring through length 12,
  computes minima through length 16, and checks that deliberately
  incorrect data are rejected.

The two certified numbers are different lower bounds for the same
integral. The proof of the packing inequality is in the text. The
finite tests illustrate its most delicate steps.

## A separate computer-assisted bound for four terms

$$
\delta_4>0.0057778>1/174 .
$$

Starting from [Dano's decomposition](https://erdosproblemaday.com/submission/mj72zs)
and [Rosa's dyadic chains](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/chains.md),
we assign weights to the three perfect matchings on four positions,
group sixteen steps and transfer signed costs between overlapping
chains. The charges cancel on every actual colouring. Minimizing
separately after the transfers improves the lower bound. The
[previous calculation](https://erdosproblemaday.com/submission/pna9ce)
gave $\delta_4>1/300$.

Read [the proof](four/FOUR.md). With NumPy installed, run the following
from the repository root. The full checks each use several minutes of
CPU time and a few gigabytes of memory. They can run one after the other.

```sh
python -I -B four/controls.py
python -I -B four/verify.py
python -I -B four/audit.py
```

Both full checks give $0.005777842920327$ rounded down. The proof uses
integer arithmetic for every matrix comparison. Floating point is used
to propose integer factors. The [optional search code](four/search/)
is independent of the verification commands.

## Eight unavoidable five-term progressions on 186 sites

We obtain $A(186;5)=8$ even if only steps up to 45 count.
A weighted sum of these finite inequalities gives
$\delta_5>0.000055680$. The [proof](five/FIVE.md) builds on
[David Rosa's finite interval](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/joint.md)
$6\le A(186;5)\le8$ and uses his upper example. We allow more
window placements inside each residue chain.

See the [replay instructions](five/README.md) for the two complete
enumerations and the two exact checks of the packing. The arithmetic
checks take seconds. One full finite enumeration took about 34 minutes
on six worker threads here. We have checked the five-term result
internally. It was added after the external review below.

## A step-sensitive bound for five terms

The [new bounds and arithmetic checks](five/sharp/README.md) give
$$
 \delta_5\ge \frac{121029993099}{10^{15}}>\frac1{8263}.
$$

| Applies from | Strict guarantee on $A(n;5)$ |
|---:|---|
| 181 | $n^2/9900$ |
| $10\,000$ | $n^2/8600$ |
| $10^7$ | $n^2/8300$ |
| $10^{13}$ | $n^2/8263$ |

The starting length 181 for the first guarantee is optimal by [Rosa's example at 180](five/extra/EARLY.md). The [earlier bound](five/threshold/README.md) with denominator 9900 started at 10,000 and gave $\delta_5\ge101880130491/10^{15}$. The improvement in the displayed limiting coefficient is about 18.8%. The [first version](five/long/EFFECTIVE.md) required $10^{13}$ for the denominator 9900.

The full minima at $n=186,\ldots,198$ are $8,9,10,10,11,11,12,14,15,16,17,18,19$. The [earlier computations](five/long/COUNTS.md), the [calculation at 195](five/extra/README.md), the [proof at 196](five/extra/SIXTEEN.md), the [classification through cost 17](five/extra/SEVENTEEN.md) and the [full-step search at 198](five/width198/README.md) give the lower bounds. [Four examples](five/extra/examples.py) give all the upper bounds by restriction, including the earlier small cases down to length 177.

In a window of 192 positions, let $T$ count the monochromatic five-term progressions with step up to 45. Let $B$ count those of step 44. The [inequality](five/long/WEIGHTED.md) $2T+B\ge30$ allows the [packing of overlapping windows](five/long/PACKING.md) to use one step differently from the others. The new calculation uses 35 rules. The first two thresholds do not require the [concentration test at 236](five/extra/HORIZON.md). The [second enumeration](five/verify/COUNTS.md) checks the original eight local inputs. It does not cover the enlarged set of hypotheses.

## Scope of the external review

[Erdős Problem a Day, h1m1fz](https://erdosproblemaday.com/submission/h1m1fz) gave a **VERIFIED** verdict
on 26 December 2026 for the general inequality at
[6fc0528](https://github.com/elcontemplador/erdos-1186-progressions/tree/6fc0528c57e7c6625c745f75be7d2c4f3eb4f068).
Two independent AI readings checked the proof and both numerical
bounds. They identified the earlier general result in Rosa's
endpoint note. We corrected the attribution and the comparison here
and clarified three inequalities in Section 3 of the proof.
The review covers the earlier $2.45$ result. Its scope excludes
`labels/`, `rank/`, `weights/`, `pairs/`, both fixed-length investigations
and `controls.py`.

On 27 December 2026 [the follow-up, vq86mr](https://erdosproblemaday.com/submission/vq86mr)
received **VERIFIED** for $K>3.00139$ after an initial partial review.
The AI reviewer checked the two-label argument, reran both programs
and recomputed all 89 terms of the [base table](weights/TABLE.md)
independently. All entries agreed to the 13 significant figures shown.
Both fixed-length investigations are outside its scope. The open question
about the order of growth remains.

On 28 December 2026 [the five-term submission, w7rsnd](https://erdosproblemaday.com/submission/w7rsnd)
received **PARTIAL**. The reviewer recomputed the packing and the
finite threshold and counted the examples. The missing step was
exhaustive verification of the short-window inequalities. A
[second implementation](five/verify/README.md) addresses that step.
This reproduction was made within our project and does not change
the external verdict. The later exact minima from 195 to 198, the concentration test and the sharper thresholds are outside the scope of that review.

## Authorship and review

The project is directed by **elcontemplador**. OpenAI Codex (GPT-6)
developed and wrote these arguments and programs. Separate GPT-6 agents
tried to refute them and supplied independent checks. This is internal
AI review within one model family. No human mathematical review or
formal verification is claimed.
