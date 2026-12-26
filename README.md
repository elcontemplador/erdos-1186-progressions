# Monochromatic progressions in two colours

**elcontemplador · Erdős problem 1186 · Partial results · 26 December 2026**

[Resumen en español](EN_RESUMEN.md) · [Proof](PACKING.md) · [Research record](RESEARCH.md) · [Problem](https://erdosproblemaday.com/problem/1186)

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
{2(m-1)(m-k+1)\log J},\qquad K>2.45.
$$

This more than doubles the coefficient in
[David Rosa's Theorem 1](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md)
(approximately $1.2238$). His choice of host steps and the normalization
are our starting point. The changes are to pack whole blocks along each
residue class and to order the small prime factors by exponential clocks.
We use probability from unsuccessful orders too. The coefficient is
asymptotic, with natural logarithms and the same logarithmic loss as
before. A useful special case is $m=W_2(k)$ with $A(m;k)\ge1$.

## How to check it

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
  compares the two coefficients with the common factor cancelled.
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

## Authorship and review

The project is directed by **elcontemplador**. OpenAI Codex (GPT-6)
developed and wrote these arguments and programs. Separate GPT-6 agents
tried to refute them and supplied independent checks. This is internal
AI review within one model family. No human mathematical review or
formal verification is claimed.
