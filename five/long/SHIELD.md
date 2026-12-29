# Distinguishing fifteen hits from sixteen at width 195

**First method, completed on 29 December 2026.** A second route is the [classification through cost fifteen](../extra/README.md). The direct example gives $A(195;5)\le16$. The [truncated search](WEIGHTED.md#5-optional-fourth-search) gives the lower bound of fifteen. The two branches below exclude fifteen for the full count. The [packing argument](PACKING.md) is independent of this extra check.

Use sites $0,\ldots,194$. A hit is a monochromatic arithmetic progression with five sites, counted once with positive step. Let $T$ count just those of step at most 45 in the given word. The full count at length 195 includes steps 46, 47 and 48.

Suppose that some word has full count at most fifteen. There are four consecutive windows of length 192. We work up to colour exchange and reflection.

## 1. One window has $T\le14$

Use the full four-row computation in [WEIGHTED §5](WEIGHTED.md), retaining the roots of length 192 up to reflection and colour exchange. The starting offset of the cheap window can be assumed to be zero or one, by reflecting the whole word if necessary. Restore both orientations of each root, still up to colour.

In [frontier.py](frontier.py), add the hits of steps 46 and 47 in this root. Append two bits on the right, then one bit either on the right or on the left. At each new site charge exactly the new hits ending there, using the reversed word for a left extension. The available steps run from 1 to 48 inclusive at all three extensions. Discard a branch only if the full count exceeds fifteen. The required result is that nothing survives. Counts of intermediate visits here may include repetitions when several windows are cheap.

## 2. All four windows have $T\ge15$

The total is then exactly fifteen. Every hit has step at most 45 and occurs in **all four** windows. In particular every hit lies entirely in $[3,191]$. Split the word into the odd class of length 97 and even class of length 98. Write $q,r$ for their internal hit counts in order of increasing count, taking the odd class first on ties. The fixed class is the first of these two and has $q\le7$. Its hits all have internal step at most 22. In the odd class the two endpoints avoid all hits. In the even class the two outermost sites **at each end** avoid all hits.

Use the first 97 fixed sites in the chosen reading direction. They contain exactly $q$ hits, none touching the first or the last of the 97 sites. Charge a hit with centre $j$ in that prefix, indexed from zero, the amount
$$
24+\max(-24,\min(24,96-2j)).
$$
Reading in the opposite direction sends $j$ to $96-j$ for the odd class and to $97-j$ for the even class. In the latter case the omitted end site switches but all hits are still present. The two charges therefore sum to 48 in the odd case and to **at most** 48 in the even case, by monotonicity of clipping. One direction has total charge at most $24q\le168$. Reflection on 195 sites preserves parity. Exchange colours so that the first site in this direction is zero.

### Enumeration

[shield.c](shield.c) enumerates 97 sites from left to right with the above two nonnegative budgets. At each installation the step mask gives exactly the hits whose right endpoint was just added, as in [FINITE](FINITE.md). Any hit at the first or last site, or with step greater than 22, is assigned cost 192, greater than the initial budget. Every cost and every hit count is charged in the prefix too. At a site where no hit is affordable one still tries both colours that give zero hits. The header records the number used. The production prefixes cover all $2^{19}$ words of length twenty starting in zero. The permutation and division into 8,192 jobs of 64 prefixes affect only work distribution.

The first installed bit is at the high end of the resulting integer. [other5.c](../other5.c) uses the low end as the first site and the full word may be read in reverse. For odd fixed parity, give the completion all 97 sites and use $q\le7$, total budget 15, and mixed budget $15-2q$. For even fixed parity first append one more fixed bit at the low end, trying both colours. Include any hits caused by this append in the updated count $q'$. In this case the fixed class has strictly smaller cost, so the mixed budget is $14-2q'$. Indeed $q'+r+M\le15$ and $r\ge q'+1$ imply this bound for the number $M$ of odd-step hits. The true even class has $q'=q$. The program allows some additional fixed words since it need not enforce the endpoint rule on the appended bit.

The completion uses **all** steps up to 48. A word on 98 sites is stored in a low 64-bit limb and 34 further bits. The two parity sizes, including the free class, are handled separately. There is no assumption about the absence of long steps in the free class. The completion method and its pruning are those of [FINITE](FINITE.md), with internal steps up to 24 and odd mixed steps up to 47. For each fixed seed require that both parity placements finish without any full word at the indicated budgets. Using the mixed budget without imposing the ordering of the two internal counts at the leaves can only enlarge the search.

## 3. Controls and conclusion

Use $\texttt{weighted.py --full195}$ for both branches and their prerequisites. With $\texttt{--part 9}$ the program runs the second branch alone. See [shield.py](shield.py) for the batch driver and [witness.py](witness.py) for a full-count sixteen example. Both branches are necessary for this method.

[controls_shield.py](controls_shield.py) compares the generator to the separate array search in [direct.c](direct.c), which starts with no bit tables and explicitly tries the individual colours. Compare all fixed words on five small instances and samples at length 97, including visit counters. The independent completion constructs every progression directly from the labels of the 195 sites and greedily orders the free sites. Some budgets are enlarged deliberately to require nonempty outputs. Compare actual sets of words. Finally, test the extension order in §1 against direct comparison of all five letters along residue classes, including positive examples for both window placements.

## 4. Completed calculation

The [log of the first branch](run-log.txt) reports the extension check following the four-row enumeration. The second branch finished separately in 8,192 batches with 12,011,050,921,647 generator visits and no survivors. The maximum batch count at level 77 was 75,215,202. At this level there are at most $64\cdot2^{57}$ candidates per batch before pruning, and only twenty decisions remain. The observed count is well below $2^{44}$.

[verify195.py](verify195.py) reads the [second-branch transcript](shield.xz) from this directory. The transcript contains the prefix schedule digest, the individual counters, a bound at level 77 and the digest of each fixed batch. The first command checks the stored records. With a local build from the [instructions](README.md#build-and-test), the second command reruns a sample of batches. Substitute `--all` for `--batch 0 1` to repeat the whole second branch.

~~~sh
python3 -B -S verify195.py
python3 -B -S verify195.py --library ./long.so --batch 0 1 --jobs 2
~~~

There are two distinct implementations of the exclusion at width 195. The [other approach](../extra/README.md) directly enumerates the list with truncated cost at most fifteen, without using this transcript.
