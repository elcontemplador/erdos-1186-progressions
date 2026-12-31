# Nineteen monochromatic five-term progressions on 198 sites

**Erdős #1186 · Finite computer-assisted result · elcontemplador · 31 December 2026**

[Spanish summary](RESUMEN.md) · [Earlier list at 196](../extra/SEVENTEEN.md) · [Research record](../../RESEARCH.md)

For a binary word $w$ write $H_d(w)$ for the number of starts of monochromatic five-term arithmetic progressions with positive step $d$. Count overlapping progressions separately. Write $H(w)=\sum_d H_d(w)$ and $A(n;5)=\min_{|w|=n}H(w)$.

**Finite result.** The previous classification at length 196 and the additional exhaustive computation here give

$$
A(198;5)=19.
$$

This fills the last gap in the [table through 198](../extra/RESUMEN.md). The general question [Erdős #1186](https://erdosproblemaday.com/problem/1186) about the order of the limiting constants remains open. This extension has internal AI review only. It falls outside the earlier external reviews.

## 1. An example and the boundary reduction

Here is a word with 19 hits. Its three consecutive lines form one word.

~~~text
000010001100101110100011110111101101000101110100100001001011101000
111101111011010001011100001000010000111010001011011110111100010111
000010000100001110100010110111101111000101110100001001101010011100
~~~

The steps $4,17,18,19,21,35,39$ each occur once and step 44 occurs twelve times. Running the following from this directory lists all 19 progressions, with positions starting at one.

~~~sh
python -I -B ../extra/examples.py 198
~~~

For the lower bound assume $H(w)\le18$. Every consecutive 196-site subword has at least 17 hits by the [earlier computation](../extra/SEVENTEEN.md). For this use, its classification through **step 45** at cost at most 17 is sufficient. Any word with at most 17 hits overall passes that cutoff. Recounting all steps on the 42,290 readings leaves exactly 282 with 17 hits and none with fewer. Readings are normalized by colour, keeping both directions.

For every such minimizer, distribute two new letters between the two ends in three ways and try every colouring of the new sites. The 3,384 extensions have the following full counts, with multiplicity.

| Hits | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Extensions | 716 | 624 | 660 | 606 | 402 | 224 | 104 | 18 | 16 | 14 |

The 716 extensions with 19 hits give 632 distinct words up to colour and 316 up to colour and reflection. This counts only the extensions of the stated minimizers. [boundary.py](boundary.py) reads the old terminal data directly, counts by comparing each position to the centre, and checks all 316 representatives again by pairs of endpoints. The earlier [quick17.py](../extra/quick17.py) works across words by intersections of colour sets.

Consequently all three length-196 windows of $w$ must have exactly 18 hits. Each window must contain every hit of $w$. Thus **no hit meets the first two or the last two sites**. Only this implication from the prior classification is needed.

## 2. Reducing the search to one parity

Number the 198 sites from zero. Separate the two parity classes, each of length 99. Denote the smaller and larger numbers of hits wholly in these classes by $q$ and $r$, and the number of odd-step hits by $M$. The even steps split exactly between the two classes. Therefore

$$
 q\le 9,\qquad q+r+M\le18,\qquad 2q+M\le18.
$$

We enumerate the cheaper class, called the fixed word. Its steps range from 1 to 24 within the class. Its hits must avoid both endpoints of that class by §1. We can ignore the analogous endpoint requirement on the free class and the mixed progressions. This only enlarges the search.

For a hit of centre $j$ in the fixed class, assign the nonnegative price

$$
 24+\max(-24,\min(24,98-2j)).
$$

Two reflected prices add to 48. One reading therefore has total price at most $24q$. Choose this reading and normalize its first bit to zero by colour exchange. Ties are retained. The prefix tests are $q_{\rm so\,far}\le9$ and price at most 216. At the last site the price must also be at most 24 times the actual hit count. All prefix charges are nonnegative.

The generator appends the newest bit at the low end. The completion stage reads from bit zero, reversing the fixed word. Trying **both** placements of that word covers both possible original parity classes, since reflection of the full word exchanges the classes. The other class is assigned without any colour or reflection restriction.

## 3. What the generator computes

[lanes.c](lanes.c) processes up to eight prefixes at once. For a new index $i$ and class step $h$ with $4h\le i$, a hit is closed exactly when the four old bits at offsets $h-1,2h-1,3h-1,4h-1$ all equal the new bit. Steps are grouped in eights. Each byte tests one step. The multishift selects the required bit into the high bit of the byte by starting seven places earlier, with rotation modulo 64 within a lane. The last group uses the window beginning at bit 32 for the third offset and the window beginning at bit 64 for the fourth. All referenced bits are within the saved prefix. A live mask removes inactive steps. Tests for zero and one are separate.

A forbidden hit is charged 255. Three price bytes add with unsigned saturation in each slot. Ordinary prices add to at most $3\cdot48=144$ there, and any veto already exceeds the entire allowance. The sum of the eight bytes is at most 2,040. A prefix stores 64 low word bits, up to 35 further word bits, a 16-bit price balance at bit 40 of the high limb and an 8-bit hit balance at bit 56. Shifting the word retains only its low 104 positions before restoring the counters. The vector subtraction tests bits 55 and 63 for underflow. A borrow from a negative price can alter the hit balance only on an already rejected branch. At most 24 new hits are charged in one step.

The arrays hold twice 1,024 entries plus eight padding entries. Each active source block has at most 1,024 elements and at most twice as many children. The recursive split takes its first 1,024 children to deeper planes before moving the remainder to the front of the current plane. Inactive lanes never emit a child. A short output buffer forces another enumeration using the required size.

The leading zero leaves $2^{19}$ heads of length 20. The affine map $u\mapsto324173u+82357\bmod 2^{19}$ is a permutation since its multiplier is odd. Group the heads into 16,384 batches of 32. Through depth 76 there can be at most $32\cdot2^{76-20}=2^{61}$ visits at any single depth in one batch. The recorded count at depth 76 must be strictly below $2^{41}$. At most 23 further doublings keep every depth count and the fixed output count below $2^{64}$. All totals across batches are summed in Python integers.

## 4. Completing the second class

[pair.c](pair.c) grows one interval of the free class, starting at its middle and switching sides every four steps until one side ends. For each placement it recomputes $q$ from the fixed bits and starts with balances $18-q$ and $18-2q$. A hit within the free class costs one unit of the first balance. A mixed hit costs one of each. Each hit is charged on adding its last free site, exactly once.

Within a parity, a hit closed at the new end uses offsets $h,2h,3h,4h$ from it. For a mixed step $d=2g+1\le49$, the fixed sites are read at distances $d$ or $3d$ in the full interval. In the fixed half-word on either side these have indices $g$ and $3g+1$. The last of the latter is 73. The old free sites are at offsets $d$ or $d,2d$ in their own class. The code uses two limbs when these selections cross bit 63. For instance the last three fixed indices for distance $3d$ are 67, 70 and 73. The last two old free indices at distance $3h$ from the new end, counted from zero in the old interval, are 68 and 71.

The pruning also uses unfinished mixed progressions. For each unassigned site and each colour, a bit records whether that choice finishes a mixed hit whose other four sites have been assigned that colour. When the current site is assigned, a new obligation can be created as follows.

| Free sites in the progression | Relative role of the new site | Remaining free site |
|---|---|---|
| Two | One of the two | At distance $d$ in the free class |
| Three | Middle, with one endpoint already present | The opposite endpoint at distance $d$ |
| Three | Endpoint, with middle already present | The far endpoint at distance $2d$ |

In the last row the first $k$ old free sites include the middle but omit the far end, so $d\le k<2d$. The distance index beyond the old interval is $2d-1-k\le48$. The two-site case crossing the old interval has $k<d$. The intermediate far mask is 128 bits. The two exterior masks use disjoint sites and exchange roles at a change of side. The mask for the active end shifts by one as that end grows.

A site marked in both colours forces at least one future mixed hit. Different such sites force distinct hits, since each witnessing progression has just one unassigned site. Multiple marks of the same colour at a site may merge. The number of conflicts is a lower bound against **both** remaining balances. None of these debts is charged as an actual hit before it closes. These rules are the interval method of the [earlier search](../verify/PROOF.md) with full steps through 49.

Completion visit counters are diagnostics. They never enter a pruning test. Terminal buffers use a separate capacity check, with an explicit failure signal and a larger retry. The driver requires two placements per fixed word and reads every reported output back using literal five-term tests.

## 5. Execution record

The 16,384 batches cover all 524,288 normalized heads. The largest fixed output for one head was 6,893,984. The maximum batch count at depth 76 was 794,671,896. Across all batches the counts at depths 20 through 25, in order, were 366,821, 668,678, 1,290,244, 2,477,538, 4,743,460 and 8,658,848.

| Fixed hits $q$ | Saved fixed words |
|---:|---:|
| 0 | 36,436 |
| 1 | 108,010 |
| 2 | 550,081 |
| 3 | 1,902,172 |
| 4 | 7,155,345 |
| 5 | 23,856,308 |
| 6 | 82,268,681 |
| 7 | 280,159,660 |
| 8 | 1,025,243,984 |
| 9 | 4,109,347,723 |
| **Total** | **5,530,628,400** |

| Stage | Count |
|---|---:|
| Fixed-class nodes from depth 20 | 95,355,137,865,917 |
| Placements tested | 11,061,256,800 |
| Free-class visits reported | 8,974,855,509,049 |
| Terminal completions | **0** |

[Compressed transcript](records.jsonl.xz) · SHA-256 of the uncompressed canonical lines including one LF per line

~~~text
0e3b0b536160585251faaf2b46996f7cdd8d20335834b83eac86c6037bb9cc26
~~~

No completion met the two budgets. A word with at most 18 hits would have had a representative among the fixed words and a completion in one of the tested placements. This contradiction proves the finite lower bound, subject to the exhaustive computations here and at 196.

**Further consequence.** Every word on 236 sites has at least **20 hits with steps at most 49**. Otherwise each consecutive 198-site window already requires 19 such hits. All must lie in the intersection of those windows, positions 38 through 197. In particular every hit with step at most 45 avoids the first and last 38 sites. The independent [concentration test](../extra/HORIZON.md) then forces at least 20 even-step hits with step at most 45, a contradiction. This consequence additionally uses the 236-site computation. The earlier step-45 estimates and the packing constants have not been changed.

## 6. Reproduction and limits of the checks

Work in this directory with 64-bit Python 3.11 or later. These inexpensive checks use the standard library only.

~~~sh
python -I -B ../extra/quick17.py
python -I -B boundary.py
python -I -B heads.py
python -I -B records.py
python -I -B controls.py
~~~

[heads.py](heads.py) recomputes counts up to depth 25 using one bit per normalized 25-bit word. There are $2^{24}$ such words. All their hits have price 48 and only the left endpoint can be forbidden, so at most four hits are allowed. The program tests the bitsets against 8,316 individual prefixes and extensions. The reader checks all six counts in every batch.

[records.py](records.py) checks the ordered compressed transcript, counter bounds, placement totals, empty-output digests and prefix counts. Each line is a compact JSON array of the batch number, 32 sizes, generation counters, completion counters and two SHA-256 digests. Machine-dependent build stamps and times are excluded. [controls.py](controls.py) rejects 16 deliberately altered records. The checks cannot detect every possible implementation error or certify that no valid branch was skipped.

For an independent rerun, first reproduce the [196-site classification](../extra/SEVENTEEN.md). For the new computation use a little-endian 64-bit target with unsigned 128-bit integers, a recent GCC or Clang and AVX-512F/BW, VBMI and VBMI2 for the vector implementation. Build only on a compatible machine. On Linux, for example,

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared lanes.c -o lanes.so
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared slow.c -o slow.so
python -I -B check.py ./lanes.so ./slow.so --full
python -I -B basis.py ./lanes.so
python -I -B controls.py --vector ./lanes.so
python -I -B survey.py ./lanes.so fresh-run --jobs 8
python -I -B survey.py ./lanes.so fresh-run --check --jobs 8
python -I -B records.py --from-run fresh-run
~~~

The two survey commands should print **Completed 16384 0 16384** and an empty answer list. Use a fresh directory for a new build. Interrupted runs can reuse completed files with the same build. The optional switches --start and --end specify an inclusive start and an exclusive end. The independent check of the permutation applies to the whole partition. To write another transcript use --from-run with --write followed by a fresh path.

The production run used Zig 0.14.1 as the C compiler. Its source files for generation, completion and the driver agree byte for byte with this version. The Python wrapper now locates the older helpers relative to this directory. The private run used a sibling checkout. A new build has its own fingerprints. Compare normalized records across machines.

[check.py](check.py) compares literal and vector generation on 386 cases including 219,637 accepted length-99 words. It also examines 512,512 small extensions, 640 traces covering 46,460 stages and 1,310,700 small completions. [basis.py](basis.py) probes every five-term progression meeting the free class, both placements and both colours. It damages each of the other four sites in turn and tests the closing counts and pending bits. Together with the constant words this gives 72,524 traces. The optional replay in [controls.py](controls.py) regenerates batch 147, compares it with the archive and rejects six modified run files.

[dense.c](dense.c) provides a scalar generator. Compile it in place of the vector generator for a slower alternative, using a separate output directory. Both use the same completion routine. Scalar enumeration order and fixed-word digests can differ. The exact vector replay commands above compare digests in vector order. The small literal generator [slow.c](slow.c) has a visit ceiling for tests and is unsuitable for an exhaustive run.
