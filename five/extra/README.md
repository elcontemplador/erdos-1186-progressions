# The exact minimum at 195 sites

The [196-site proof](SIXTEEN.md) gives a minimum of 17. The [next layer](SEVENTEEN.md) gives 18 on 197 sites. The [full-step search](../width198/README.md) gives 19 on 198 sites. A separate [236-site calculation](HORIZON.md) supports the [bounds for longer intervals](../sharp/README.md). [Four example colourings](examples.py) supply the upper examples for every length from 177 to 198.

**Computer-assisted proof · elcontemplador · 29 December 2026**

[Main independent check](../verify/README.md) · [Rosa’s windows from 178 to 185](EARLY.md) · [Earlier calculation to 195](../long/SHIELD.md) · [Resumen en español](RESUMEN.md)

This directory addresses additional finite questions. The earlier packing through width 194 can be checked in full without these files. The searches below share the new kernels in [verify](../verify/PROOF.md). They are computational arguments, with separate tests of individual steps and of the returned words.

For a binary word of $n$ sites write $T$ for the number of monochromatic five-term progressions with positive step at most 45. Write $B$ for the number with step 44 and $A$ for the count with all positive steps. A hit includes its start and step. All list sizes after restoring both readings are up to exchange of the two colours. The proof below uses both completed layers of the search.

## 1. All words through cost 15 at width 192

Colour exchange and reflection do not change the counts. Let $q\le r$ be the two internal hit counts of the parity classes, with the 22 possible internal steps. Let $M$ count the odd-step hits of the whole word. With the cheaper class fixed,
$$
 q\le 7,\qquad T=q+r+M\le15,\qquad 2q+M\le15.
$$
Both placements of a representative of the fixed class are tried. When the direction changes so does the parity of that class. Additional answers with $q>r$ from the two budget tests cause no difficulty.

The [previous generation](../verify/PROOF.md#2-a-single-enumeration-with-three-stopping-lengths) gives one representative of all needed classes of length 96 except those with exactly seven hits including an internal step 22. We now generate this last family too.

### The reserved hit

In [plus.c](plus.c) give every hit of step 22 cost 23. For any other hit retain the cost
$$
 23+\max(-23,\min(23,95-2j))
$$
for centre $j$, counted from zero. The opposite costs still add to 46. Some direction has total cost at most $7\cdot23$. Retain the lexicographically earlier normalized direction on a tie, as for the main family. Before starting, reserve one hit and 23 cost units. When the first step-22 hit arrives release this reservation just before charging the new hits. Thus both available budgets are nonnegative on every prefix of any desired representative. A further step-22 hit costs the full 23. Accept only seven hits with the reservation discharged.

There are eight possible starts $i=0,\ldots,7$ for this step. At prefix length 52 the bits at $i,i+22,i+44$ agree for at least one such start if a continuation is possible. At length 74 the same test includes $i+66$. These implications are checked by combining adjacent XORs and testing the low eight bits for an unblocked column. At both lengths the last group of eight positions is exactly the low byte. The budgets also apply to the initial 20-bit head, which cannot yet contain a hit of step 22.

[fifteen.py](fifteen.py) runs 4096 main batches, skipping the words of lengths 93 and 94, and 4096 supplementary batches. The two fixed families are disjoint, but several outputs can represent the same full word. [merge.c](../verify/merge.c) uses the two budgets above with no strictness. See the [proof of the completion method](../verify/PROOF.md#3-completing-an-interval-of-free-sites).

### Readback and extension

[plain.c](plain.c) expands the 192 bits of every answer into bytes. It compares all five colours of every possible progression up to step 45. It checks $q$, $M$, $T$, the two budget tests and the fixed family. For each end it tests both new colours, charging exactly the progressions that use the new site. [descend.py](descend.py) restores both directions with leading colour zero. All further right extensions retain both possible colours subject to the given cap. Every child has a unique prefix. In particular every word of length at least 192 and cost at most 15 can be reached from its prefix, as deletion cannot increase the cost.

At 192 and cost through 14 the earlier [four-case computation](../long/WEIGHTED.md#5-optional-fourth-search) provides a check on the whole list. In increasing order, with exactly 192 binary digits per word and no separators, its SHA-256 is
~~~text
90a82b69e2b6627ae3bca7e8b948987cade5f92462aab3b3144c79cebaf2e7ab
~~~
The counts by $T=12,13,14$ are respectively 134, 33,484 and 2,429,492. The list and the counts play no role in generating the words.

## 2. Result at 195 sites

**Theorem, by exhaustive computation.** $A(195;5)=16$. The minimum with the cutoff at step 45 is 15.

The following numbers are for both readings with leading colour zero after deduplication. Columns use the truncated cost $T$.

| Sites | 12 | 13 | 14 | 15 |
|---:|---:|---:|---:|---:|
| 193 | 0 | 228 | 44,880 | 3,081,422 |
| 194 | 0 | 0 | 342 | 46,248 |
| 195 | 0 | 0 | 0 | 456 |
| 196 | 0 | 0 | 0 | 0 |

All [456 words](rows195.txt) have exactly two hits at each of steps 27, 46 and 47. At step 44 the counts $9,10,11,12,13$ occur respectively $16,64,128,160,88$ times. No word on this list has a hit at step 48. Thus each has **19** hits in total.

A colouring with at most fifteen hits in total would have $T\le15$ and appear on the list after exchanging colours if needed. This is impossible. The following example, also in [cross195.py](cross195.py), has **sixteen** hits. There are thirteen at step 44 and one each at steps 9, 27 and 37.

~~~text
010010101101111000101110100100001000011101000101101111011110001011100001000010010111010001011011110110100010111010010000100101110100011110111101111000101110000100001001011101000101101110011011001
~~~

Further consequences will be useful in packing arguments. Let $H_d$ denote the number of hits at step $d$. For every colouring of 195 sites
$$
 T+\frac{H_{46}}2\ge16,\qquad
 T+\frac{H_{47}}2\ge16,\qquad
 T+\frac{B}{9}\ge16.
$$
Only the 456 words need consideration. For 194 sites we also get $4T+B\ge64$ because the minimum of $B$ is 8 at cost 14 and 6 at cost 15. These facts leave the main asymptotic question in [Erdős #1186](https://erdosproblemaday.com/problem/1186) open.

## 3. What the checks cover

The run included 4,096 main and 4,096 supplementary batches. The main generation records include shorter fixed words also used in [the earlier computation](../verify/README.md). Only records of length 96 are passed on here.

| Quantity | Count |
|---|---:|
| Generation nodes, including shared work | 19,346,739,611,176 |
| Placements of a fixed 96-site class | 3,914,561,846 |
| Completion visits | 4,914,955,907,701 |
| Raw answers of width 192 | 10,113,328 |
| Largest batch of raw answers | 274,968 |
| Distinct records with the fixed class on even sites | 10,113,129 |

The two layers each partition the $2^{19}$ heads of length twenty starting in zero into 4,096 groups of 128, as in the [generation proof](../verify/PROOF.md). For any head the count at 76 assigned bits is at most $2^{56}$. The driver checks the count at this level is below $2^{43}$, with at most twenty binary choices to go. The analogous batch check uses Python integer sums. Thus individual generation level counts and output sizes fit in 64 bits. For the three possible record lengths, the sum is below $2^{61}+2^{62}+2^{63}<2^{64}$. The completion uses a persistent overflow signal and retries, with a limit of $2^{25}$ records per batch. Diagnostic visit counts do not govern branches.

The file [roots15.xz](roots15.xz) stores sorted 24-byte big-endian integers. First reflect an odd fixed placement to even sites (sites are numbered from zero), then normalize the last even site to zero by colour exchange. This operation keeps track of which parity was fixed. The difference of 199 records occurs with palindromic fixed subsequences. More than one representative of an unlabelled colouring may remain. The SHA-256 of the decompressed bytes is

~~~text
539eb3d716f2614a1922d7b49b90d36ec069640c9f2441edf405936e81ccdece
~~~

[quick15.py](quick15.py) counts by columns, with one byte per word. When counting a root, a byte is at most $15+188$ before checking each step total. For extensions, lanes already above the cap are held at 16 before adding up to 45 new hits. All quantities sent to the threshold function are below 128 in each byte. Both readings are extended to the right. [test15.py](test15.py) checks examples by literal loops, including the upper witness, and rejects thirteen deliberately damaged inputs. [cross195.py](cross195.py) can check the terminal list alone or regenerate it by a different extension order. In the latter mode [extend.c](extend.c) tries all four positions of the 192-site window in the 195 sites. It adds any right sites first, then any left sites. Its 1,734 raw leaves give the same list of 456 after restoring both directions and normalizing the leading colour. These extension checks share the root search. The SHA-256 for the sorted 195-site words, ASCII digits without line endings, is

~~~text
2e5d44600b2fbec982e78ab8307a1fb5aa8cd44be574fa112c29f791ca23f7d7
~~~

The [batch transcript](through15.jsonl.xz) records the index, counts per head, fixed histogram, depth counts, fixed digest, completion order parameter, completion counters and output digest for each batch. Run the following in this directory with 64-bit Python 3.11 or newer and its standard library.

~~~sh
python -I -B rows.py
python -I -B cross195.py
python -I -B test15.py
python -I -B quick15.py
~~~

**Scope of the quick checks.** These commands inspect the transcript, the terminal words, the arithmetic and the compressed inputs. An omitted root could hide a counterexample. Establishing completeness requires the actual enumeration in §1. The proof uses the programs and their completed runs. It is not a formal certificate of the search.

## 4. Full reproduction

Use a little-endian 64-bit target with unsigned 128-bit integers, GCC or Clang builtins, and 64-bit Python 3.11 or newer. The checks use its standard library. Run from this directory. Compile each listed source by itself. On x86-64 Windows with compatible hardware one can replace the CPU option by `-mbmi2 -mpopcnt`, omit the position-independent code flag and change the extension to .dll. The production builds used Zig cc 0.14.1 on that target.

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared plus.c -o plus.so
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared plain.c -o plain.so
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared extend.c -o extend.so
python -I -B check_plus.py ./plus.so
python -I -B near.py ./extend.so
~~~

First run the [main controls](../verify/README.md#2-build-the-two-searches-and-test-the-implementation) for the shared kernels. The additional controls include literal small instances, production-length samples, positive examples and direct enumeration of all left/right splits for selected words. Then run the long parts with new scratch directories.

~~~sh
python -I -B fifteen.py ./plus.so through15 --jobs 8
python -I -B descend.py ./plain.so through15
python -I -B rows.py through15
python -I -B cross195.py --library ./extend.so --folder through15
~~~

Use the default span of four to reproduce the search order and digests. The driver accepts disjoint ranges via `--start` inclusive and `--end` exclusive in $[0,8192]$. It can reread locally generated storage using `--check`. The no-cache command above regenerates all fixed data. The optional `--source` reuses earlier [fixed arrays](../verify/README.md#5-alternative-with-fixed-arrays-saved) in the main layer. Use that option only if you have already verified their generation. A digest alone does not establish how a file was produced. [overlap.py](overlap.py) compares the main layer with the earlier results of [pair.py](../verify/pair.py) when those are available. All 946,755 records of width 192 in the earlier two-budget region matched literally.

With a regenerated folder, [rows.py](rows.py) compares both the transcript and every stored root. Both readback programs must be run on all batches. The sample options are for testing only. An earlier two-branch check of the full minimum at 195 is documented [separately](../long/SHIELD.md).
