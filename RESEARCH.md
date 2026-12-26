# Research record

**26 December 2026 · Open question, partial bounds**

## Scope and prior work

The [community data](https://github.com/teorth/erdosproblems/blob/main/data/problems.yaml)
list problem 1186 as open. We cross-checked the [positive-step counting
convention and liminf](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/1186.lean)
against [Erdős Problem a Day](https://erdosproblemaday.com/problem/1186).
The formal target concerns the order of $\delta_k$ as $k\to\infty$.
It does not assume that $A(n;k)/n^2$ converges.

[David Rosa's interval argument](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md)
uses periodic weights for a restricted range of host steps. Its Theorem 1
gives the comparison factor and Theorem 2 shows that the order of the
multiplier of $A(m;k)$ cannot improve within the general host packing
framework. His [upper bound for growing lengths](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/bound.md)
concerns a different direction. The comparison in this repository is
specific to his stated lower bound. We make no priority claim against
unreviewed or unindexed work.

## Derivation and failed approaches

1. **Placement.** Dividing the weight of each host by a uniform bound
   on its possible starting indices loses the contribution near the
   ends of residue chains. Consecutive disjoint blocks give the factor
   $\zeta(2)$ relative to that placement. They also leave short tails.
2. **Step weights.** Distinct sets of prime factors with nearly equal
   total logarithmic mass form an antichain when each mass exceeds the
   width. Exponential clocks give disjoint prefix events. This already
   yields a coefficient above $2.15$.
3. **An overcount.** Assigning a whole failed order to each success
   that could produce it is invalid. With masses $x,y,z$ and $y=x+z$,
   the order $x,y,z$ can come from either $y,x,z$ with a successful
   singleton or $x,z,y$ with a successful pair. The audit includes
   instances with unequal masses and a small tolerance in the relation.
4. **Constant shares.** Giving the shorter source three quarters and
   the longer one a quarter allowed a weaker inequality. Letting the
   shares depend on the third mass makes the two last-pair orders
   compensate one another. Only the case of an outsider near the
   smaller of the two masses still needs a separate loss estimate.
5. **Certification.** A decimal approximation of the integral was
   useful for exploration. The main checker uses Taylor inequalities,
   chords in one variable and cell centroids in two variables. The
   second checker uses a different representation of the last-pair
   integrand, monotonicity and a finer grid. The controls include
   altered claims large enough to break the unit budget.

## Four-term progressions

The fixed-length calculation begins with [Dano's work](https://erdosproblemaday.com/submission/mj72zs)
and the [dyadic argument of David Rosa](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/chains.md).
We retain the quadratic form on six residue classes. One obstacle
with a common price is that all balanced splits are charged in the
same way. The three perfect matchings separate these costs while
preserving cancellation on odd splits. An initial bound using only
relative steps $1,2,4$ passed $1/220$. Adding $3,6,12$ and common
pattern prices passed $1/200$. The [sixteen-step argument](four/FOUR.md)
passes $1/174$. Coarse floating estimates were used to select candidates.
The numerical proof is recomputed from integer witnesses.

During review the checkers' last threshold was found to be weaker than
the number in the text, even though the printed values supported the
claim. Both checkers now explicitly test the theorem, the two rational
costs and the lower bound rounded down to fifteen decimals. The
[controls](four/controls.py) compare the two recurrences with complete
enumeration on words of fourteen signs and the transfer cancellation
with direct sums through length 700. They also reject 38 selected
malformations of the data or proposed factors.

## What remains

Improving the coefficient further cannot remove the logarithmic loss in
this method. One direction is to use information about the *distribution*
of hits inside a host, such as which steps must occur simultaneously,
instead of a single unweighted lower bound. Another is to study fixed
lengths by keeping correlations between overlapping chains. None of the
finite checks settles the order as $k$ grows.
