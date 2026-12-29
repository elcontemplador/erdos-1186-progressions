# Rechecking the small windows of David Rosa

**Erdős #1186 · elcontemplador · 29 December 2026**

In a two-colouring of an interval count each monochromatic five-term progression once by its first site and positive common difference. The following minima were obtained by David Rosa in [§§2 and 5 of his first note](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/rare.md) and [§1 of the subsequent note](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/joint.md). We give a separate computation with our [fixed-class and completion programs](../verify/PROOF.md). This is a check of his results and a way to include the data in a larger packing.

| Length | 178 | 179 | 180 | 181 | 182 | 183 | 184 | 185 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Minimum through step 44 | 1 | 2 | 3 | 4 | 4 | 5 | 5 | 6 |
| Minimum over all steps | 1 | 2 | 3 | 4 | 4 | 5 | 5 | 6 |

The lower bounds for 182 and 184 follow from 181 and 183 by restriction. The examples in [early.py](early.py) are Rosa's, with some obtained as prefixes as in his papers. The script counts every positive step in them by direct slicing. In particular **180 really does allow three**, so a bound exceeding $n^2/9900$ cannot hold at every length from 180 onwards.

## Single traversal

For each other column seek a counterexample with at most $G$ hits through step 44, where $G$ is one less than the displayed minimum. Number the sites from zero. Let $q$ count even-step hits in a fixed parity class $f$, let $r$ count them in the other class and let $M$ count odd-step hits. Choose a cheaper class, choosing the shorter on ties. Try both classes. With $\epsilon=1$ for the longer fixed class of an odd interval and zero otherwise, this gives
$$
 q+r+M\le G,\qquad 2q+M+\epsilon\le G.
$$
Thus the fixed word has length between 89 and 93, and it has at most two hits with internal steps at most 22.

[early.c](early.c) visits these five stopping lengths on a single binary tree. It reuses the masks and adjacent comparisons from [cover.c](../verify/cover.c) and [merge.c](../verify/merge.c). Normalize the first colour to zero. Each hit of the fixed word with centre $j$ gets price
$$
 18+\max(-18,\min(18,w-1-2j))
$$
at fixed length $w$. Reversing the word replaces each price $p$ by $36-p$. At a stop, choose the reading of total price at most $18q$, breaking ties as in the main enumeration. While growing a prefix, prune only above two hits or above price 36 calculated at $w=89$. These prices are nonnegative and nondecreasing in $w$, so the prefix of a required reading always survives. When the remaining credit cannot pay even the cheapest new hit, both colours that create no hit are still tried. At a stop we recount $q$ using bit comparisons on the whole word.

For every compatible length and placement the completion uses the two budgets above. In the geometry of the completion, the bit of index 22 denotes odd step 45. It is cleared in all six mixed masks. Even steps already stop at 44. Reading the fixed class in the opposite order is harmless because reversal of the whole word preserves both budgets and both placements are tried. A leaf would set the overflow flag of a zero-capacity output buffer and fail the run. The decision uses the presence of this flag and does not rely on the size of any search counter.

## Reproduction

On a 64-bit target supporting unsigned 128-bit integers use, for example,

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared early.c -o early.so
python -I -B early.py ./early.so --jobs 2
~~~

There are 1,024 equal batches of normalized 20-bit prefixes. With the default span of four, all finished with no violating leaf. Starting at depth 20 there were 65,828,878,613 visits in the fixed-word tree. The script checks an upper bound for each level from twice the preceding count within the batch, starting with the number of prefixes.

| Length | $f$ | $q=0$ | $q=1$ | $q=2$ | Completion nodes |
|---|---:|---:|---:|---:|---:|
| 178 | 0 | 33,281 | 0 | 0 | 4,280,582 |
| 178 | 1 | 33,281 | 0 | 0 | 4,281,915 |
| 179 | 0 | 28,049 | 0 | 0 | 2,760,349 |
| 179 | 1 | 33,281 | 0 | 0 | 12,879,688 |
| 180 | 0 | 28,049 | 261,152 | 0 | 46,101,509 |
| 180 | 1 | 28,049 | 261,152 | 0 | 46,116,286 |
| 181 | 0 | 25,498 | 231,278 | 0 | 40,726,729 |
| 181 | 1 | 28,049 | 261,152 | 0 | 125,345,910 |
| 183 | 0 | 24,283 | 211,352 | 0 | 96,251,935 |
| 183 | 1 | 25,498 | 231,278 | 1,456,432 | 375,105,516 |
| 185 | 0 | 21,527 | 185,802 | 1,131,286 | 297,260,761 |
| 185 | 1 | 24,283 | 211,352 | 1,291,750 | 792,121,085 |

All entries in the three middle columns count fixed words submitted to the completion algorithm. The node counts are diagnostics. Changing the span changes the order of the completion and can change those diagnostics.
