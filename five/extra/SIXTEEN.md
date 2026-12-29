# From 195 sites to 196

**elcontemplador · Erdős #1186 · 29 December 2026**

Count monochromatic five-term progressions by starting position and positive step. Write $T$ for the count through step 45 in a binary word, $H_j$ for the count at step $j$ and $A$ for the total. Let $A(n;5)$ be the minimum of $A$ on $n$ sites. **Theorem, by exhaustive computation.** $A(196;5)=17$. Only the two searches below and their earlier inputs are needed at this width.

## Two branches at cost 16

There are five consecutive windows of length 192. Two branches suffice.

**A window has $T\le15$.** Starting at each of the 192-site answers [through cost 15](README.md#1-all-words-through-cost-15-at-width-192), [extend.c](extend.c) tries every split of four new sites between right and left. Place all the new right sites first, then all the left sites, with both colours at each step. This tries each offset and colouring once per input before pruning. Charge the new hits once at the moment the new site is installed, using steps 1 through 45. As the cost cannot fall, a word of cost at most 16 is not lost. Reflection exchanges the two ends, so working on just the reported reading with all splits suffices up to reflection. [near.py](near.py) restores the two readings for the next step.

**All five windows have $T\ge16$.** Then the whole word and all five windows have exactly 16 hits, all of which lie inside their intersection $[4,191]$ on sites $0,\ldots,195$. Fix the cheaper parity of length 98, having $q\le8$ internal hits. No such hit touches either of the first two or either of the last two sites of this class.

[rim.c](rim.c) enumerates these fixed words using charge radius 24, now with centre argument $97-2j$. Block every hit touching the four forbidden sites. Restrict to a reading of total charge at most $24q$ with initial colour zero. Both readings can occur on a tie. Try both parity placements. Removing one fixed and one free bit from each end gives an interior of 192 sites with all $q$ fixed hits still present. The interior has $T'\le16$ and $2q+M'\le16$, by the cheaper-parity choice in the **whole** word. Test these inequalities by the ordinary completion procedure, allowing all free bits of the interior. Restoring the two known fixed bits leaves only two free bits, one at each end. [outer.py](outer.py) tries all four colourings and recounts the full 196 sites through step 45. Any solution of this second case is thus found, possibly with additional outputs.

There is a [different division of the cases for cost 17](SEVENTEEN.md). Its end case allows cost 16 on 192 sites and requires the additional mixed budget. The entire cost-through-16 region provides a check on the overlap.

### Integer safety in the second branch

Use [guard.py](guard.py) after the enumeration. Per head there are at most $2^{56}$ nodes with 76 bits installed, since the initial 20 bits are specified. The count there is exact in 64 bits, even before we inspect its value. There are 64 heads per batch, and the sums across heads use Python integers. Require the number at that level in **each batch** to be less than $2^{42}$. There are at most 22 further binary choices, so each subsequent level count and the number of saved fixed words are strictly less than $2^{64}$. This also applies to an earlier run of the same head with insufficient storage, since storage capacity never changes which nodes are visited. The completion instead uses a persistent overflow signal and retries with a larger buffer. Completion visit counts are diagnostic only. This check is needed even if the second branch gives no answers.

## Outputs and conclusion

* The first branch used all 10,113,328 raw answers at width 192. It returned 1,620 raw extensions. Restoring both readings with leading colour zero gave 342 words. We also [repeated the extension](quick16.py) using the compressed list of 10,113,129 distinct inputs and operations on columns. Both methods gave the same SHA-256 on the increasing list of 196-bit words, ASCII digits without separators.
* The second branch checked all 8,192 batches. Across 34,480,503,378,067 visits in the fixed-word tree it produced 1,678,076,898 fixed records. There were 3,356,153,796 placements, 3,027,818,564,697 visits in the completion and 671,087 interior outputs. Trying the four lifts of each gave **zero** words at cost through 16. The largest count at level 76 in one batch was 300,973,373, below $2^{42}$.

~~~text
26445e25ce254bbe519034dfabdd03bbca08b33b8a5867325d73dc44ca176d61
~~~

Every one of the 342 has $T=16$, $H_{27}=H_{46}=H_{47}=2$ and $H_{48}=0$. The numbers with $H_{44}=10,11,12,13,14$ are respectively 12, 48, 96, 120 and 66. All 342 have $A=20$, and no extension to length 197 has $T\le16$. This gives the following conclusions.

1. Any 196-site word with $A\le16$ would have $T\le16$ and would occur on this list up to exchange of the two colours. Its total would then be 20, a contradiction. The first 196 sites of [EXAMPLE](near.py) have 17 by direct count.
2. On 196 sites $T\ge16$, $T+H_{46}/2\ge17$ and $10T+H_{44}\ge170$. For $T\ge17$ these are immediate. For $T=16$ use the list.
3. On 197 sites $T\ge17$ by the extension check.

## Running the checks

First reproduce the [cost-15 search](README.md#4-full-reproduction). Here `through15` is its complete output directory. With the same toolchain, run the following in this directory.

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared rim.c -o rim.so
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared rim_slow.c -o slow.so
python -I -B check_rim.py ./rim.so ./slow.so
python -I -B near.py ./extend.so through15
python -I -B outer.py ./rim.so border --jobs 8
python -I -B guard.py border
python -I -B receipts.py border border
python -I -B quick16.py
~~~

The two arguments `border border` select the case and the local output folder respectively. For comparison with the execution records use the default span 3 in [outer.py](outer.py) and a new folder. It can also be run in disjoint half-open ranges within $[0,8192)$. The final three commands inspect the prefix and count safety, compare the local run with [the execution records](border16.jsonl.xz), and repeat the extension of low-cost windows using only the compressed inputs. With the folder argument omitted, `receipts.py border` reads only the stored summaries.

To check the first levels separately, [guard.py](guard.py) enumerates all $2^{19}$ heads of length 20 beginning in zero. Up to length 22 every hit has price 48 and only the left-hand restriction is active. Thus a prefix is visited exactly when no hit starts at either of the first two sites and there are at most four hits. The checker uses shifted bits to compare the five colours. At lengths 20, 21 and 22 it obtained 314,394, 572,604 and 1,041,584 prefixes. The counts agree batch by batch. It also checks that a forbidden head has no output.

The column check starts with at most 15 hits in each byte. Try both colours at each new site. A lane at 17 or above is clipped at 17 after each step. Adding up to 45 new hits cannot overflow a byte or reach the threshold bit 128. Every split is tried by placing letters on the right, with a possible switch to the left and no switch back. At each surviving leaf the leading colour is normalized in both readings.

The short checks do not prove that the sets of inputs are complete. In particular, a summary with zero outputs is not a proof that the search produced all required fixed words. The exhaustive computations and the coverage arguments are part of the proof.
