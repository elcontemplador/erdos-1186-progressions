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
uses periodic weights for a restricted range of host steps. His
[general consequence in the endpoint note](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md)
already multiplies his Theorem 1 coefficient by $\zeta(2)$, giving
approximately $2.013$. This is our baseline. Theorem 2 in his
interval argument shows that the order of the
multiplier of $A(m;k)$ cannot improve within the general host packing
framework. His [upper bound for growing lengths](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/bound.md)
concerns a different direction. The comparison in this repository is
specific to his stated lower bound. We make no priority claim against
unreviewed or unindexed work.

## Derivation and failed approaches

1. **Placement.** Dividing the weight of each host by a uniform bound
   on its possible starting indices loses the contribution near the
   ends of residue chains. Consecutive disjoint blocks give the factor
   $\zeta(2)$ relative to that placement. Rosa had already obtained
   this asymptotic gain for general lengths. Our disjoint blocks
   leave short tails.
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

## Review and corrections, 26 December 2026

[Erdős Problem a Day, h1m1fz](https://erdosproblemaday.com/submission/h1m1fz) marked the
[submitted general bound](https://github.com/elcontemplador/erdos-1186-progressions/blob/6fc0528c57e7c6625c745f75be7d2c4f3eb4f068/PACKING.md)
**VERIFIED**. Two AI reviewers read the argument independently,
ran both calculations and tested the inequalities with their own
code. The four-term proof and the control script were outside this
verdict. The problem is open.

The original submission compared with Theorem 1 of Rosa's first
note. We missed the separate general consequence in his endpoint
note, although it was already available at the same commit.
We thank the reviewers for pointing this out. Both the text and
the rational checker now compare with the latter result. The
contribution of the new weights is a factor above $1.217$, about
$22\%$. The block-placement gain belongs to Rosa.

We also clarified three details in Section 3. In case 1 we now use
the actual direction of each swap to identify the only possible
other source. In the average over outside elements we charge the
loss $p\eta$ explicitly. In case 3 the inequality $u\le1/2$ and
the arithmetic-geometric mean inequality remove an unnecessary
loss of $4\eta$. The theorem and the certified lower bounds for
$K$ are unchanged.

## Five-term progressions

The search in [Rosa's joint note](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/joint.md)
left one main case at length 186, with three internal hits on
the less expensive parity class. We included all smaller cases
in a new search and used its step-44 results as positive controls.
At step cutoff 45 no word has seven or fewer hits. An extension
already given by Rosa attains eight including the last step 46.

The straight left-to-right completion was very slow. Installing
a suffix before the reversed prefix and reserving future binary
conflicts made the second enumeration tractable. Early development
runs outgrew five storage buffers. Those batches were repeated
with enlarged buffers. We also corrected an error in the class comparison helper before
the complete comparison. Separate AI audits challenged both the proof and its
implementation. We then replayed the two [distributable programs](five/README.md)
from scratch in a clean directory, with no intermediate files.
The middle-out and prefix searches took 2,053 and 4,014 seconds,
respectively, with six worker threads. They agreed byte for byte
on 14,480,106 fixed classes and matched all 240 controls.

[Rosa's packing](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/residue_packing.md)
gave $\delta_5>0.0000457145$. The placement rule in [our proof](five/FIVE.md)
uses periodic, separated starts. We used numerical linear optimization
to propose profiles, retaining rational weights only. A 145-band
calculation first gave $0.000053908$. The 261-band certificate supplied
here proves $0.000055680$ by both an endpoint formula and a direct
sum over lengths. Thirteen defective certificates failed both checks.
This investigation is separate from the external verdict h1m1fz.

## Complementary pairs and a polynomial bound

After the external review we tried to avoid case analysis of the
last three exponential clocks. The [first route](labels/PAIRS.md)
uses equal sums in the limit. Pair partners split into disjoint
groups and a larger edge can use only one vertex per group.
Induction on set size gives a new coefficient above $2.5627$.

The [second route](labels/FOUR_LABELS.md) uses at most four primes.
A minimum-support maximizer of the polynomial would have to cover
every pair of its vertices. Summing derivatives eliminates all
support sizes from twelve on. A first attempt using the ordering
of labels alone left spurious covers even on five vertices.
We added the consequences of linear independence within a chosen
edge. There are finitely many forbidden small-coefficient relations,
and the limiting measure lost by cutting them out is zero.

The first draft used elimination modulo a large prime. Rank modulo
two alone suffices when combined with the ordering and cancellation
tests. The published search has no visit cap and raises an error on
the first surviving cover. A separately implemented audit uses
integer arithmetic on the increments of the labels. It finds 889
candidate covers before the last rank test and eliminates all of them.
The coefficient after rational rounding is at least $2.7277948941$.
These follow-ups have been checked internally, separately from
the external review of the earlier argument.

## 26 December 2026 · A rank bound without enumeration

[The set polynomial inequality](rank/RANK.md) uses the covariance of a
random edge at a maximum of the polynomial. An affine dimension bound
and the trace of a compression force uniform edge size on the support.
A third derivative then forces vertices that occur together to have
zero covariance. Minimal support gives a single edge. The general
equality case consists of complete multipartite families on the support.

[The application](rank/README.md) has a larger finite cutoff for
integer relations than the earlier four-label search. For each fixed
upper bound on the number of primes it is set before taking the
mass cutoff to zero. This yields $K>2.866035$ with sets of size at most
sixteen, and a convergent series for the limit. The numerical checker
uses signed logarithmic sums, rounding both ways before applying their
coefficients. The argument does not eliminate the logarithmic loss.
This is a separate internal follow-up to the externally checked result.

## 27 December 2026 · Independent exponents and integer rounding

The [new argument](weights/README.md) reaches $K>2.961879$.
A projection of the incidence vectors supplies a test subspace for the
second derivative even when each occurrence of a prime gets its own
exponent in $[1,2]$. In a separate step, the available mass outside a
candidate edge rules out changing two of its labels when each pair sums
to more than one. The affine dimension drops by one upon passing to
the replacements. This permits an integer rounding on edges of any
size. The mass floor remains fixed during the removal of the small
neighbourhoods of integer relations. Combining these cutoffs into a
single parameter can exclude all multi-label terms.

The [arithmetic check](weights/check.py) uses a geometric series for
the last moments. The [independent check](weights/audit.py) uses
polynomial division and ball arithmetic. They agree on the twelve
exact strip volumes and the interval calculation confirms each of
the seventy-seven one-sided high-term estimates. The older peer
verdict on the clock weights does not extend to this calculation.

A natural strengthening would use integer weights even when two
labels can change together. For example, on an edge of masses $x_i$
one cannot exceed the reciprocal of the largest product of positive
integers $m_i$ with $\sum_i(m_i-1)x_i\le1$, since all choices of
one copy per label are mutually competing. Whether this upper limit
can always be used simultaneously is unresolved here.

## 27 December 2026 · A single pair can change together

The [pair argument](pairs/README.md) gives $K>3.00139$. The direct
integer upper limit above need not pass the relaxed sufficient
conditions on a whole rectangle. We therefore test several candidate
weights from above and allow no increase when none works. A second
pair type needs separate treatment. Dropping the linear branch of (3)
in favour of the global bound $n/(1+x)^2$ gives estimates too loose
for (7) in part of the domain. Keeping that branch where applicable
resolves the issue.

Two adversarial reviews checked the classification, mass budget,
projection and integral. Both checked the proposed weights independently,
including the case with no disjoint set. The [alternative checker](pairs/audit.py)
uses different rational enclosures for the two-type argument and
trisection. The reported coefficient uses the full rational base
before rounding. This result still leaves the simultaneous optimality
of all the integer weights above open.

## Review of the pair bound, 27 December 2026

[Erdős Problem a Day](https://erdosproblemaday.com/submission/vq86mr)
recorded a partial check of 0175383. We added a [line guide](pairs/MAP.md)
to the reservations, prices, interval bounds and integral calculations.
The proof and both programs are unchanged. The first reading left the case
analysis, the base integral and the order of limits open for further reading.

## What remains

Improving the coefficient further cannot remove the logarithmic loss in
this method. One direction is to use information about the *distribution*
of hits inside a host, such as which steps must occur simultaneously,
instead of a single unweighted lower bound. Another is to study fixed
lengths by keeping correlations between overlapping chains. None of the
finite checks settles the order as $k$ grows.

## Checking the base term by quadrature

The [reference values](weights/TABLE.md) give all 12 strip and 77 high integrals. A [box-slice recurrence](weights/QUADRATURE.md) evaluates each high density with positive coefficients. Quadrature on the resulting intervals with a polynomial error bound confirms the base coefficient separately from the moment expansion. The grid for the two-label increment is unchanged.

## Completed external AI review on 27 December 2026

The second reading covered the two-label cases, the order of limits and the integral formulas. The reviewer then rebuilt the two densities by convolution with exact rational coefficients, split at the break points and integrated in closed form. The 89 values match [the submitted table](https://github.com/elcontemplador/erdos-1186-progressions/blob/b3b7e42327fed89e5e40e982dd116498dae149a6/weights/TABLE.md) at the displayed precision. With $R_*$ at $M=2048$ the base coefficient is $2.9618791349332226$ to sixteen decimal places. The [updated verdict](https://erdosproblemaday.com/submission/vq86mr) is **VERIFIED** for $K>3.00139$. The fixed-length bounds were outside this review.

## 27 December 2026 · Longer five-term windows

Two completion orders found the same 2,624,604 words at width 188 under the search budgets. Extending the cheap words gives the [finite minima through 192](five/long/FINITE.md). At 193 the minimum over all steps jumps from twelve to fourteen, although the truncated minimum increases by only one. We obtained fifteen for all steps at 194. The [extended check](five/long/WEIGHTED.md) also gives fifteen at 195 through step 45. The [full-count branch](five/long/SHIELD.md) and a [new classification](five/extra/README.md) subsequently gave sixteen for the full minimum at 195.

The useful extra information is a lower bound involving the number of hits at step 44. Uniform credit at the smallest count would lose this information. We combined local inequalities from several window sizes in [one plan](five/long/PACKING.md). Two independent arithmetic checks give $\delta_5>1/9900$ assuming the finite results. A separate [finite summation](five/long/EFFECTIVE.md) gives the length threshold $10^{13}$.

Separate internal reviews tested the two parity placements, reversals, tilted generators, local extensions, load bounds and the finite error estimate. The arithmetic was also recomputed using signed jumps and rational bounds. We narrowed the claim in FINITE §4, made the full-cost histogram for 193 visible, and strengthened checks on checkpoint identifiers and counters. See the [run record](five/long/COUNTS.md) for what was enumerated. The earlier external reviews concerned different arguments. The order as the number of terms grows is unchanged as an open question.

## 29 December 2026 · Independent incidence choices

We first removed the upper bound on the exponents within each size in a [sufficient condition across sizes](weights/RANGE.md). An alternative [intersection argument](weights/OVERLAP.md) and a [centred projection](weights/TWO.md) cover other cases. In particular two sizes, or three consecutive sizes, allow arbitrary exponents at least one. The necessary condition from the last proof does not settle three separated sizes. Its example distinguishes a limitation of that proof from a counterexample to the inequality.

The [power intervals](weights/FLEXIBLE.md) depending on the assigned masses give $K>3.0022$. The new rule uses the same exponents through the projections of the old argument. Integrating a derivative on the portion where that increase is permitted gives 27,433 rational lower estimates. Exact summation using inclusion-exclusion and a second evaluation via spacings on the simplex gave the same eight lower sums. Separate internal readers challenged the incidence statements and the numerical gain. The [external review](https://erdosproblemaday.com/submission/vq86mr) covers the earlier $K>3.00139$. The factor $\log J$ remains.

A [full-trace argument](weights/SPARSE.md) also works with any number of sizes under a hereditary edge-count bound. A useful feature is optimizing the exponents jointly, with no upper endpoint. We handle sequences going to the boundary by deleting common vertices. At an interior maximum the normalized score vector has trace $n-\mathbb E(hR)/\mathbb E h$, while its second-moment rank is at most the number of edges less one. This proof includes the example where the necessary condition in TWO alone did not suffice. A further internal reading checked the limit, trace argument and dependencies. This observation does not change the numerical coefficient.

## 29 December 2026 · A second exhaustive search for the five-term bound

The [28 December verdict](https://erdosproblemaday.com/submission/w7rsnd) was **PARTIAL**. The reviewer reproduced the arithmetic in PACKING and EFFECTIVE, and counted the examples. The missing step was a complete check of the underlying searches. The [new route](five/verify/PROOF.md) starts from 20-bit heads. It generates three lengths in one traversal and grows an interval from the middle of the free class using two budgets and pending obligations. Neither list, nor its size, nor a checkpoint from the original programs enters the generation.

We finished all 4,096 batches, compared the [two sets of words](five/verify/COUNTS.md) entry by entry with the original working files and repeated the short extensions. Both lists matched exactly. The eight hypotheses used for the packing follow by the reductions in the new argument. We also [tested the addresses](five/verify/layout.py) in the elementary progressions for all spans from one through 96, including the long step that crosses a machine word. Separate internal readers challenged the reductions and record handling. We added tests for reflection symmetry with seven fixed hits, the exact list sizes and digests, and the role of diagnostic counters.

The [reproduction guide](five/verify/README.md) separates quick checks of the lists and geometry from a full run. This is a second computation by the submitting team. An external rerun or formal verification remains separate. These checks cover the inputs to the $1/9900$ bound. Extra claims on all step sizes at 194 or above require additional arguments.

## 29 December 2026 · Shortening the finite threshold

For the five-term estimate, a chain can retain the best credit yet obtained on any prefix. We tried this first with the old plan and found intervals where it still gave too little. We added three periodic choices for very long chains and allowed adjacent periodic choices to compete. A sum of the actual rough steps, instead of just a bound for their number, gives a lower envelope on the whole infinite range from four billion. An integer calculation covers the interval below that size. The [result](five/threshold/README.md) is $A(n;5)>n^2/9900$ for every $n\ge10\,000$ and $A(n;5)>n^2/12\,500$ for $n\ge186$.

The limiting coefficient also benefits from rounding to an integer after adding all credits on one chain. This gives $\delta_5>1/9820$. A separate internal reader checked both arguments and wrote [a second verifier](five/threshold/independent.py) using circular phases, a different sieve and signed differences of ramp sums. It recovered the same lower integer in the infinite range, the same 3,218 and 42 finite intervals, and the same limiting bound. The earlier external review of the arithmetic concerned the $10^{13}$ threshold.

## 29 December 2026 · All step sizes at 195

The two branches of [the first check](five/long/SHIELD.md) are complete. A [second check](five/extra/README.md) expands the length-192 search by allowing total and mixed costs up to fifteen and including fixed classes with seven hits and an internal step 22. We obtained 10,113,129 distinct stored records. After extension there are 456 colour-normalized words of length 195 with at most fifteen hits up to step 45. Every one has nineteen hits over all steps. An explicit example has sixteen, giving $A(195;5)=16$. The scripts distinguish checking the compressed records from repeating the search. No change to the hypotheses of the [earlier threshold proof](five/threshold/README.md) is needed.

## 29 December 2026 · Short windows and the starting length

We [recomputed David Rosa's minima](five/extra/EARLY.md) for lengths 178 through 185 using a separate parity search. Both the counts through step 44 and the unrestricted minima are $1,2,3,4,4,5,5,6$. His colouring at 180 with only three progressions sets a hard limit on improving the starting length for the denominator 9900. At this denominator a range starting at 181 is the earliest possible. The computation gives no claim of priority for the small minima.

## 29 December 2026 · A second exact minimum

The [calculation for 196](five/extra/SIXTEEN.md) separates words with a cheap 192-site window from the case where every hit must lie in the central 188 sites. Both branches are complete. The second branch gave no successful lift of any of the 671,087 interiors. All 342 words of truncated cost at most 16 have 20 hits over all steps. An example attains 17, giving the minimum $A(196;5)=17$. We also get at least 17 hits through step 45 on 197 sites. The alternate readback checks the initial three levels of the fixed tree in every batch. The full generation is still needed for exhaustiveness.

## 29 December 2026 · Through 17 and a uniform bound

At 196 sites a cheap 192-site window alone did not suffice to classify the next layer. We instead split according to whether a hit of the cheaper parity reaches the border. The [two budgets](five/extra/SEVENTEEN.md) in the shorter end case are 16 for total cost and 15 for twice the fixed cost plus the mixed cost. The previous classification at 196 is also recovered. The 42,290 readings at cost up to 17 leave just 228 readings at width 197. All 228 have 21 hits over all steps. An example attains 18. It cannot reach 198 sites with the same total. Nor can any colouring minimizing the total on a 196-site subinterval. This leaves 18 and 19 possible at 198.

The [concentration test](five/extra/HORIZON.md) uses forced colours to exclude fixed words which avoid the first and last 38 sites at width 236. It upgrades a lower bound of 18 at width 198 to 19 at 236, then to 20 at 312. The archived pivot checks assume that all relevant fixed words were generated.

[The new estimate](five/sharp/README.md) uses the position of a window as well as divisibility of steps. Independent programs check the rational loads, thresholds and rounding. The controls include two strides meeting only at step 46. The bound $A(n;5)>n^2/9900$ now holds from $n=181$, which is sharp for that denominator. Already without the concentration test we get $A(n;5)>n^2/8600$ from 10,000. With concentration the denominator reaches 8300 from $10^7$ and 8263 from $10^{13}$.

A single linear error term loses too much across the many scales. At the final threshold we use the exact lower envelope for the sum of rough integers together with a separate discrepancy estimate at each scale. Using the first seven primes to compute the discrepancy brings the threshold down by another factor of ten. A separate internal reader computed the last two integer sums from the lists of jumps using an independent sieve. The reviews of the earlier submissions do not cover these extensions.

An extra restriction uses only the through-15 list. [All 114 low-cost extensions](five/extra/PROFILE.md) of width 198 in that branch have exactly the same profile on their seven 192-site windows. Consecutive profiles cannot overlap with a shift of one site. This gives a necessary condition on every word of width at least 199 with at most 18 hits through step 45.

## 31 December 2026 · Width 198

The [new calculation](five/width198/README.md) closes the gap between 18 and 19. The longer search is needed because the [previous low-cost-window test](five/extra/PROFILE.md) did not handle words in which all seven 192-site windows had cost at least 16 through step 45.

The 282 full minimizers at 196 sites force a completely clean boundary for a putative 18-hit word at 198. Splitting by parity then leaves at most nine internal hits on one side. A clipped reflection price and the two completion budgets gave a finite enumeration in 16,384 parts. We checked all 524,288 normalized heads, both placements of each of the 5,530,628,400 fixed words, and found no completion. The example with 19 hits was already in [examples.py](five/extra/examples.py).

The first independent count compared the four previous sites directly. A vector generator made the full run practical. The longer-word samples use a visit-limited reference and therefore use long prefixes for the most expensive examples. The replay compares sets of leaves because the vector order differs. The final review added a direct read of the 196-site terminal records, independent bitset counts through depth 25, a probe of every potential closing progression, invalid-input checks and a fresh vector replay of a complete batch. These checks do not replace the full computation.

The [236-site concentration test](five/extra/HORIZON.md) now implies at least 20 hits at 236 using steps through 49. We have kept the earlier packing thresholds unchanged. The older submission w7rsnd concerns 188 and 192. The later computations do not supply the small independent certificate requested for those searches.

The next step for any external check is to reproduce the 196-site classification and compare a fresh 198-site enumeration to the archived batches. A separate open task is to reduce verification cost for the earlier windows. The order as the number of terms grows remains open.
