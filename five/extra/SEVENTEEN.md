# The 196-site list at cost 17 and the full minimum at 197

**Computer-assisted proof · elcontemplador · 29 December 2026**

This is a way to generate every word of length 196 with at most 17 monochromatic five-term progressions of steps through 45. Write $T$ for their number and $B$ for the number of these at step 44. For a given fixed parity the two cases are disjoint. The searches may return extra candidates. No disjointness of outputs is assumed.

## Why these two searches suffice

Let $q\le r$ be the two numbers of hits of **even** step, split by parity of the first site. Fix the cheaper parity, with $q$ hits, and let $M$ be the number of hits of odd step. Then
$$
 q\le8,\qquad 2q+M\le q+r+M=T\le17.
$$
The fixed word has length 98 and the internal step limit is 22.

**End case.** Suppose some fixed hit uses one of the first two or last two sites of this class. Remove four consecutive sites from that end of the **whole** word. On the remaining 192 sites let $q'$ refer to the same fixed class. It need no longer be the cheaper class. Since $q'\le q-1$ and $M'\le M$,
$$
 q'\le7,\qquad 2q'+M'\le15,\qquad T'\le16.
$$
This explains the asymmetric budget. It is important to allow total 16 and to test both placements. [sixteen.c](sixteen.c) uses precisely the same fixed classes of length 96 as [fifteen.py](fifteen.py). The completion procedure has goal 16 and strictness one. On each root, [extend.c](extend.c) tries every split of four new sites between the two ends and all colours, up to total 17. Adding sites on the right before those on the left suffices because every prefix of this extension has no more hits than the final word. Reversal and colour exchange preserve the counts.

**Rim case.** All fixed hits avoid the two sites at either end of the fixed class. Use the same fixed words as in [outer.py](outer.py). Remove one fixed and one free site at each end of the whole word. The 192-site interior still has $q$ fixed hits. It satisfies both $T'\le17$ and $2q+M'\le17$. On each reported interior put back the two known bits at the ends of the fixed class and try all four choices for the free bits. Count the resulting hits directly. This ignores possible restrictions on the free class in the search for the interior, which can only add candidates.

In both cases the cuts on the fixed word use the reflection rule in [the other finite check](../verify/PROOF.md). Normalizing the first colour of a fixed class never constrains colours in the other class. A representative of the original word, up to reversal and colour exchange, is therefore returned. The extension and scoring step must include **both** readings before taking further extensions in just one direction.

## Repetition

Use the builds of the fixed-word program and the extension program in this directory. Compile [sixteen.c](sixteen.c) separately. It includes the earlier searches and has no precomputed tables. For example, on a compatible little-endian 64-bit target with GCC or Clang and unsigned 128-bit integers use

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared sixteen.c -o end.so
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared rim.c -o rim.so
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared extend.c -o extend.so
python -I -B check_196.py ./end.so ./rim.so
python -I -B width196.py end ./end.so end-run --extension ./extend.so --jobs 8
python -I -B width196.py rim ./rim.so rim-run --jobs 8
python -I -B guard.py border --rim rim-run
python -I -B tally196.py end-run rim-run
~~~

Use separate new output directories. Both enumerations can be split with inclusive start and exclusive end from 0 through 8192. The commands regenerate their own fixed inputs. For the end case one may reuse the 4096 ordinary fixed batches from [blocks.py](../verify/blocks.py) via the option `--fixed`. The supplementary layer is always regenerated. At each end batch a separate byte-array loop checks the source indices, fixed words, total and mixed costs of the 192-site outputs. It extracts the cost-at-most-15 outputs and records their digest in order. With the same span and the full result of the cost-15 search in a separate directory, supplying `--lower` with that directory checks this digest against those earlier outputs.

For the rim case an optional local cache can avoid regenerating the same fixed parity arrays twice. Supply `--rim-run` with the summary directory of [outer.py](outer.py) and `--seeds` with files named by the same four-digit batch numbers followed by .bin. Each contains the concatenated fixed buffers of the batch in the original head order. This option checks the input digest against the earlier summary. Only use caches produced by your own searches. The from-scratch commands above require neither one.

The implementation stores the distinct words within each batch as increasing 25-byte unsigned big-endian integers in their reported orientation. Each bit string has 196 positions, including any leading zeroes. For the parallel integer-safety check, generate the directory `border` as in [the cost-16 search](SIXTEEN.md#running-the-checks). [guard.py](guard.py) checks the count at depth 76 and the identity of the batch input sizes and digests for the two budgets. [tally196.py](tally196.py) reads every result from both cases, checks batch identities, counts and file digests, restores both readings up to colour, then counts all steps from the full bit strings. It extends on the right at fixed truncated cost 17. Each new site is charged exactly as in the main search. Use `--save` with a new directory to write the ordered lists there. The optional switches for reading locally generated data are for reproduction of the comparison. A stored list alone cannot certify completeness.

## What follows from the outputs

In the end case there are 3,914,561,846 fixed-word placements and 26,675,170 interior outputs. At $T=12,13,14,15,16$ respectively the counts are 124, 28,672, 2,221,158, 7,863,374 and 16,561,842. The through-15 outputs agree in each batch, including order and digest, with the [earlier run](README.md). There were 179,463 full extensions, leaving 105,996 records after removing repetitions within each batch.

In the rim case all 8,192 fixed batches agree with the through-16 run in size and digest. The same 3,356,153,796 placements now led to 5,706,943,872,686 completion visits and 2,232,111 interiors. Trying the four lifts of each gave **no** additional reading at cost through 17. The table therefore covers both cases. Both orientations are included below and only the two colours are identified.

| Width | $T$ | Full count $A$ | Number |
|---:|---:|---:|---:|
| 196 | 16 | 20 | 342 |
| 196 | 17 | 17 | 282 |
| 196 | 17 | 18 | 1,070 |
| 196 | 17 | 19 | 34,738 |
| 196 | 17 | 20 | 854 |
| 196 | 17 | 21 | 3,904 |
| 196 | 17 | 22 | 1,100 |
| 197 | 17 | 21 | 228 |
| 198 | $\le17$ | any | 0 |

All 42,290 readings at length 196 give 84,580 possible right extensions. Counting each extension yields the 228 readings at length 197 with $T\le17$. **All 228 have $T=17$ and $A=21$.** Any 197-site word with at most 17 progressions in total would occur here. This leaves 18 as a lower bound. It is attained by this word.

~~~text
00001000110010111010001111011110110100010111010010000100101110100011110111101101000101110000100001000011101000101101111011110001011100001000010000111010001011011110111100010111010000100110101001110
~~~

Its first 196 sites have 17 hits. The positive steps there are 4, 17, 18, 19, 21, 35, 39 each once and 44 ten times. The last site adds exactly one at step 44. There is also a second example in [near.py](near.py). Trying both possible next letters on all 228 words leaves no reading at cost through 17 on 198 sites. Adding a zero to the displayed word adds just one hit of step 44. Hence $18\le A(198;5)\le19$.

A further necessary condition for equality at 18 follows from the 282 readings with $T=A=17$ at 196. For each of these, try all four choices of two extra bits in each of the three possible splits between the ends. Each of the 3,384 extensions has at least 19 hits. Thus a 198-site word with $A=18$ must have $A=18$ in each of its 196-site windows. All hits must be confined to sites 2 through 195 on zero-based indices, and all their steps must be at most 45 by $T\ge18$. The later [full-step search](../width198/README.md) uses this restriction to exclude equality at 18.

A [separate obstruction](PROFILE.md) follows from the cost-15 search alone. Every example with 18 hits in total at 198 would require at least 16 hits through step 45 in **every** consecutive 192-site window.

### Additional inequalities

Write $H_j$ for the count at step $j$ and $B=H_{44}$. At width 196, $B\ge10$ when $T=16$ and $B\ge7$ when $T=17$. The lists give the following checks, used in the [long-interval argument](../sharp/README.md).
$$
\begin{aligned}
 T+H_{46}/2&\ge17,& T+B/5&\ge18,\\
 T+(B+2H_j)/7&\ge18,& T+H_j+H_k&\ge18
\end{aligned}
$$
for $j\in\{27,46\}$ and $k\in\{4,17,35\}$. The check is finite because the inequalities hold immediately if $T\ge18$. At 197 sites the 228 readings all have $B\ge11$, $H_{27}=H_{46}=H_{47}=2$. Consequently $T+B/11$, $T+H_{27}/2$ and $T+H_{46}/2$ are all at least 18 on every 197-site word. At 198 sites $T\ge18$.

### Stored records and independent readback

[receipts.py](receipts.py) reads the [end](end17.jsonl.xz), [border](border16.jsonl.xz) and [rim](rim17.jsonl.xz) transcripts. Each line contains a JSON array with the fields named in `FIELDS`, followed in the end and rim cases by the hexadecimal terminal records. Repeated constants, host-specific build digests and timings are omitted. The end transcript is checked against the earlier [through-15 transcript](through15.jsonl.xz). The rim fixed-input sizes and digests are checked against the border transcript. Both comparisons require the high-budget interior counts to dominate the respective smaller-budget counts at each fixed cost and placement. Empty outputs, digest syntax and consistency before and after deduplication are checked. [test17.py](test17.py) rejects 30 changes to record checks and four to prefix checks. It also compares 1,536 prefix tests with literal five-colour comparisons. To compare fresh runs at the default spans with the archived records, use the directories from the full reproduction.

~~~sh
python -I -B receipts.py end end-run
python -I -B receipts.py rim rim-run
python -I -B test17.py
python -I -B quick17.py
~~~

[quick17.py](quick17.py) needs only 64-bit Python 3.11 or later and its standard library. It reads the stored transcripts and forms the set of both readings with leading colour zero. Each bit in a column represents one word. It intersects the five colour sets for every possible start and step, including steps above 45, and repeats this on all candidate children. The list at cost 16 agrees with the separate extension in [quick16.py](quick16.py). The SHA-256 labels for the sorted 196- and 197-site lists of ASCII digits without separators are

~~~text
7b896bde235cea3db4203450b6ecfac2746770e085dc7477b4b1976761a9473e
98f0a3c70b67831279e64c305717a106084113555b6d3f63f60e0b55094dd794
~~~

The two budget searches share kernels and some input generation. Agreement on the overlap helps catch errors, but an omission common to both could survive this check. The inexpensive transcript and terminal checks do not prove the exhaustiveness of the two branches.
