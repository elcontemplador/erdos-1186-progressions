# Why step 44 matters at width 192

**Research draft · elcontemplador · [Erdős #1186](https://erdosproblemaday.com/problem/1186)**

In a binary word, $T$ counts monochromatic progressions of length five with positive step at most 45. Let $B$ count those at step 44. We use both parity counts $q,r$ and the mixed count $M$ from [FINITE §2](FINITE.md#2-reduction-by-parity). The fixed parity is the one enumerated first. At width 192 each parity has 96 sites.

The three main searches of [weighted.py](weighted.py) give the following bounds

* at 192, $2T+B\ge30$,
* at 193, $T\ge13$ and at least fourteen monochromatic progressions when **all** steps count,
* at 194, $T\ge14$.

The first bound gives more credit than the uniform minimum $T\ge12$ in the [packing](PACKING.md). The [witnesses](witness.py) for the last two widths use separate words for the truncated and full counts. In particular the 193-site prefix of $\texttt{SHORT_STEPS}$ attains $T=13$ but has seventeen hits in all. Prepending and appending a one to $\texttt{BASE}$ gives fourteen with every step included. At 194 the first example, with its last bit restored, gives fourteen **truncated** hits. The full minimum at 194 needs the additional argument of §5.

## Equality at three different costs

The three binary words $\texttt{FACE}$ in [witness.py](witness.py) have
$$
 (T,B)=(12,6),\quad (13,4),\quad (14,2).
$$
A direct count suffices to check these upper witnesses. In particular any universal inequality $T+\lambda B\ge15$ at this width must use $\lambda\ge1/2$. The test below concerns sufficiency of this coefficient. This sharpness refers to the local inequality with right hand side 15. It gives no optimality claim about the global packing.

## 1. Three searches

For the first inequality only $T\le14$ needs checking. For the other two, a counterexample would have a 192-site prefix with $T\le13$. Choose $q\le r$. In the first search reflect the word if necessary to put the chosen class on even sites. The other searches use both choices of the fixed parity.

| Fixed hits $q$ | Other necessary conditions | Fixed search |
|---|---|---|
| 0 through 5 | $M\le14-2q$ | a 93-site interval and three extra sites |
| 6 | $M\le2$ | all 96 sites with reflection pruning |
| 7 | $M=0$ and $r=7$ | as above, forbidding fixed step 22 |

Larger $q$ is impossible. In the last row, failure at 192 implies $B\le1$. At least one of the two parity classes therefore has no step-22 hit. Either class has cost seven and we can fix one without such a hit. For $T\le13$ this row is never needed. Accordingly the searches need not return every word with $T=14$.

In the first row [replay.py](replay.py) uses the middle generator of [FINITE §3](FINITE.md#3-exhausting-the-fixed-class). Restore both orientations of the 93-site word when distinct and normalize the colour of the last fixed bit of the 93-site segment. Interpret this as the **last** 93 sites in the fixed class. The completion code inserts the remaining three at the low-bit end, earlier in the word. Each insertion counts only the new internal hits. All prefixes of choices outside the cap are discarded.

For each of the three rows [other5.c](../other5.c) completes the free class with the alternating-ends method of [FINITE §4](FINITE.md#4-completing-the-other-class). It uses both necessary bounds $T\le14$ and $2q+M\le14$. At output we recount $q,T,r,B$ on each word, remove the extra words where $q>r$, then test $2T+B\ge30$.

## 2. A reflection test without storing pairs of words

For the last two rows consider the centre $j$ of a fixed hit, indexed from zero. Give the hit the nonnegative integer charge
$$
 (d+e)+\max(-d,\min(d,95-2j))+e\,\mathrm{sgn}(95-2j).
$$
Use $(d,e)=(24,0)$ for six hits and $(26,4)$ for seven. Reflection sends $j$ to $95-j$. Thus the sum of the two charges is $2(d+e)$ for each hit. At least one orientation has total at most $q(d+e)$. Keep both in case of equality. For seven hits the step-22 ban is itself invariant under reflection. Charge that step $8(d+e)$ in code to enforce the ban.

[tilt.c](tilt.c) starts with every 19-bit or 20-bit prefix, respectively, whose initial bit is zero. It evaluates all internal hits in that prefix and appends one bit at a time. At each append it tests the last four offsets as in [FINITE](FINITE.md), counting only steps up to 22. When appending at $i$, a new hit of step $h$ has centre $i-2h$. Reject an append if it exceeds the remaining count or charge. When no further hit can be afforded **at that site**, only zero-hit appends are tried. At width 96 require the exact count. A hit near the right end can cost zero. Having exhausted the charge budget alone does not justify rejecting that hit.

The first bit generated is the high bit of the record. Reading records from the low bit for completion reverses this order, hence the sample checks use the reverse of the fixed subword. Every word has a representative in one of the two orientations and the procedure tries both parity placements. Complement symmetry fixes the same last fixed bit to zero in either orientation.

## 3. Appending one or two sites

From the first two searches take every accepted 192-site word of cost at most thirteen and its reflection, normalizing each to begin with zero by complement if necessary. Remove duplicates. The set covers every word of that cost up to exchange of colours. This follows from §1 and the reflection argument, regardless of ties in either test.

Append both possible bits. Whenever $T\le13$, recompute the full count including steps 46, 47 and 48 by a direct loop. Require $T=13$ and full count at least fourteen. To every such extension append either bit once more and require $T\ge14$. An extension already over budget stays over budget. These tests are exhaustive since all the old progressions persist under appending.

## 4. Scope of the computation

A fresh run takes no lists of survivors as input. Each option `--part` covers only one search. All three are needed for the weighted inequality. [controls_weighted.py](controls_weighted.py) compares the tilted generators with small exhaustive searches, tests known positive and negative thresholds at width 192 and checks the optional local checkpoints. The [packing check](packing.py) assumes these finite statements and does not establish them on its own.

## 5. Optional fourth search

The first three rows suffice for the packing. For the further questions about **all** progressions at 194 and **truncated** cost at 195, we need every 192-site word with $T\le14$. Row 8 is a label for one additional search with $q=7$. A word missed by the first three must have $q=r=7$, $M=0$ and both classes containing a step-22 hit. In row 8 take a fixed class with at least one such hit. Either class can be used if both qualify.

[The extra generator](special.c) uses 20-bit prefixes and both parity placements. Use $d=24,e=0$ as in the six-hit search. Assign zero charge to one step-22 hit and 24 to each additional one. All other charges stay as in §2. It is immaterial which of the step-22 hits gets zero. Across the two orientations the total charge is $2\cdot6\cdot24$. At least one orientation therefore costs at most 144.

The flag `need` means no step-22 hit has occurred yet, including in the prefix. While that flag is set, the next such hit costs zero. An exhausted hit count with the flag still set is a dead end. With one hit left and the flag set, if neither choice of bit gives a step-22 hit here, we can only afford zero-hit appends at this site. In the other cases use the two budgets as before. The test comparing the charge to the least nominal charge at the site is only used after the flag clears. The first hit of the distinguished step may occur even when the remaining budget is zero.

[weighted.py](weighted.py) with `--extended` runs all four rows. After rechecking the costs, identify 192-site roots under reflection and colour exchange. [frontier.py](frontier.py) restores both directions when distinct and extends at the right up to three times. If the current cost is $t$, appending bit $b$ adds precisely the steps $h\in[1,45]$ for which the old bits at distances $h,2h,3h,4h$ before the new bit are all $b$. Drop the extension if the new cost exceeds fourteen. Each retained word has a unique prefix and is checked afresh.

At width 194 test every survivor with the full count and require at least fifteen. At width 195 require no survivors, giving $T\ge15$. These are separate targets. [The direct loop](witness.py) checks examples of full count fifteen and sixteen respectively. Appending a zero to `SHORT_STEPS` also gives a word of length 195 with exactly fifteen hits up to step 45. It has nineteen hits in total. The [four-row computation](COUNTS.md#additional-four-row-calculation) gives the truncated minimum of fifteen at 195. A [further search](../extra/README.md) gives sixteen for the minimum over all steps.
