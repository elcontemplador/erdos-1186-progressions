# Finite minima for five-term progressions

**elcontemplador · 27 December 2026 · Research draft for [Erdős 1186](https://erdosproblemaday.com/problem/1186)**

Index a word of length $n$ by $0,\ldots,n-1$. A hit is a pair $(i,h)$ with $1\le h\le45$, $0\le i<n-4h$ and
$s_i=s_{i+h}=\cdots=s_{i+4h}$. Write $T(s)$ for this count and $A(n;5)$ for the minimum count in a binary word using **all** positive steps.

**Proposition.** At widths $187,188,189,190,191,192$ the respective minima of $T$ are $9,10,10,11,11,12$. The same minima hold with all steps allowed. At 188 one also has $T+B\ge12$ where $B$ counts the hits at step 44. Sections 1–4 give the first two minima and §§5–6 extend the calculation.

This extends the [calculation at 186](../FIVE.md), which gives eight and starts from [David Rosa's work on overlapping windows](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/joint.md). These are finite statements for five terms. They do not determine the order of the coefficient for growing progression lengths.

## 1. Upper bounds

Concatenate these four lines.

~~~text
0110001001000011101000101101111011110001011101001000010
0001110100011110111101101000101110000100001001011101000
1011011110110100010111000010000100001110100011110111101
10100010111100010001100100
~~~

For lengths 186 to 191 use the prefix of this word. For 192 prepend a one. The direct loop in [witness.py](witness.py) counts 8, 9, 10, 10, 11, 11, 12 hits, respectively, and checks that no step above 45 gives a monochromatic progression. In particular the prefix of length 187 has hits
$$
 (6,9),~(116,15),~(76,27),~(2,37),~
 (3,44),~(5,44),~(7,44),~(9,44),~(10,44).
$$
One more letter introduces just $(11,44)$.

## 2. Reduction by parity

Suppose $T\le g$. Each progression with even step lies inside one parity class, where it has step at most 22. Conversely every such internal hit gives a hit. For a chosen parity $f$ let $q$ be its internal count, $r$ that of the other class and $M$ the number of hits with odd step. Then $T=q+r+M$. We will choose $q+\epsilon\le r$ with $\epsilon$ equal to zero or one, depending on ties. In particular
$$
    q+r+M\le g,\qquad 2q+\epsilon+M\le g.                  \tag{1}
$$
The search for completions tests (1). We may get extra outputs with $q+\epsilon>r$, which preserves the lower-bound argument.

For 187 positions let the shorter class, the odd positions, win ties. For 188 reflection interchanges the parities. It is enough to search the following three cases.

| Length | Fixed parity $f$ | Fixed size | $g$ | $\epsilon$ | Largest $q$ |
|---:|---:|---:|---:|---:|---:|
| 187 | 1 | 93 | 8 | 0 | 4 |
| 187 | 0 | 94 | 8 | 1 | 3 |
| 188 | 0 | 94 | 9 | 0 | 4 |

For the third row the larger search in §5 uses $g=11$ instead. It can also certify the smaller exclusion by counting every returned word. There is no invocation of a lower bound at a shorter length in (1).

## 3. Exhausting the fixed class

Both methods of [replay.py](replay.py) first visit the necessary binary words on 93 sites. Every contiguous subword of an admissible fixed class meets the same internal cap, since removing positions from either end cannot create hits. In particular we do not count internal step 23 since it would give step 46 in the full problem.

* **Prefix.** [first.c](first.c) starts with each of the $2^{13}$ possible 14-bit prefixes having a prescribed first colour. From a prefix of length $b$ append either colour and charge precisely the progressions ending there, with steps $h\le\min(22,\lfloor b/4\rfloor)$. With the latest old bit at offset zero, all four tests use offsets $h-1,2h-1,3h-1,4h-1$. If the remaining budget is zero, a forbidden colour can be skipped and a forced step taken directly. The resulting 93 bits are stored with the latest at the low end. The fixed sites in the completion are read from low bit to high. This reverses all generated orders bijectively and sets the *last* bit to zero. A 94th site if needed is inserted at the low end.
* **Middle.** [central.c](central.c) starts from every 13-bit centre with middle colour zero, taking just one reflection by comparing the two halves from the inside out. There are $(2^{12}+2^6)/2=2080$ centres. Keep this convention until the first unequal pair, then allow either order of every later pair. At odd length $b$ add sites at both ends. Test each end separately against the old interval. The only other possible hit uses both new endpoints. Its step must be $(b+1)/4$, integral and at most 22. The middle bit is zero, so both new bits and the two old bits at this distance from their respective new ends must be zero. At a leaf take both orientations if distinct. Extend at the high end for 94 sites.

With colours identified but orientations distinguished, the counts in the three searches are as follows. The last row is used at lengths 187 and 188 except that the strict row stops at three.

| Sites | $q=0$ | $1$ | $2$ | $3$ | $4$ |
|---:|---:|---:|---:|---:|---:|
| 93 | 43,046 | 371,604 | 2,262,558 | 11,802,898 | 57,748,059 |
| 94 | 40,022 | 332,866 | 1,999,280 | 10,253,160 | 48,579,233 |

The joint replay normalizes by colour at the last fixed site and compares all 72,228,165 records on 93 sites, including their counts. The two searches run independently. The optional comparison uses temporary files. The cache for resuming a local run is separate.

## 4. Completing the other class

Write $F_i$ for the fixed sites and $R_j$ for free sites. They have full positions $2i+f$ and $2j+1-f$, respectively. For $h=2g'+1$ put $p=g'+f$ and $u=g'+1-f$. The two forms of a mixed test, when all displayed sites exist, are
$$
 (F_i,R_{i+p},F_{i+h},R_{i+p+h},F_{i+2h}),\qquad
 (R_i,F_{i+u},R_{i+h},F_{i+u+h},R_{i+2h}).
$$
If the fixed colours disagree discard the test. Otherwise the two or three free sites must all take their common colour for a hit. The tests on two free sites have distinct pairs, since the free pair determines the step and starting site.

Maintain a contiguous assigned interval. Charge each mixed test and each internal free test exactly when its last free site is assigned. A last site in a three-site test must be at an end of the triple. The remaining two are at free distances $h,2h$ on the side already assigned. The two inequalities in (1) can only get tighter. For early pruning reserve a mixed hit for each as yet unassigned site where either choice already completes at least one mixed test. Such tests have just one free site left and are distinct for different sites. When the reserved site is assigned, remove the reservation and charge the actual count. Ignoring reservations at any stage is also safe.

[other5.c](../other5.c) uses an interval growing alternately at either end. It makes a graph on the free sites for the two-site tests, and reserves using these tests. The competing method [line.c](line.c) starts at free index $\lfloor |R|/3\rfloor$, advances to the right end, then adds the missing sites in decreasing order. During the increasing part it can reserve on both kinds of mixed tests. For example, when $R_j$ closes a pair from the right, the fixed indices are $j-p,j-p-h,j-p+h$. When it closes the pair from the left they are $j-p,j-p+h,j-p+2h$. The code uses virtual fixed indices shifted by $f$, for which these are $j-g',j-3g'-1,j+g'+1$ and $j-g',j+g'+1,j+3g'+2$. The respective triples use the first two or the last two of these virtual indices. Both orders impose the actual interval limits. See also the [earlier mask description](../FIVE.md#4-details-for-replay).

With internal cap four, both methods find zero completions in each of the three rows in §2. Here are visit counts in the free-class recursions, counting the root of each fixed word.

| Length and parity | Alternating ends | Suffix first |
|---|---:|---:|
| 187 odd | 33,369,282,393 | 84,967,287,012 |
| 187 even | 11,673,289,021 | 33,279,184,909 |
| 188 even | 66,695,507,440 | 188,187,396,579 |

Together with §1 these exclusions give the two minima at 187 and 188. The weighted statement at 188 and the later minima use §§5–6.

## 5. More sites

For the longer calculation use 188 sites with $g=11$, $\epsilon=0$ and $q\le5$. Keep the completions. A longer word meeting this budget has a prefix of length 188 meeting it. By reflection that prefix or its reverse has $q\le r$, and we recover both orientations before appending any new sites. If the two internal counts are equal, compare the two orientations after setting the initial bit to zero and propagate only from the lexicographically smaller representative. Emit its reverse as well if distinct after normalization. Each append operation only has to check tests ending at the new site. Both letters are tried if affordable.

The independent routine [extend.py](extend.py) recounts each input and implements this extension. All longer claims require the complete list.

## 6. The 188-site list and its extensions

In §5 the fixed-site totals in §3 acquire an extra column, $278{,}569{,}900$ at 93 and $223{,}679{,}870$ at 94. The resulting 93-site total is $350{,}798{,}065$. The middle search uses $175{,}399{,}098$ leaves before reversing nonsymmetric words. The completion counts at budget eleven are as follows, **before** filtering on $q\le r$.

| $q$ | Alternating visits | Suffix visits | Outputs |
|---:|---:|---:|---:|
| 0 | 8,188,917,192 | 27,041,772,730 | 192 |
| 1 | 33,870,461,292 | 102,942,947,870 | 12,099 |
| 2 | 76,681,443,096 | 225,663,239,911 | 83,999 |
| 3 | 105,188,047,118 | 318,866,271,376 | 296,868 |
| 4 | 95,195,004,133 | 287,823,718,075 | 810,370 |
| 5 | 66,270,936,463 | 153,910,100,874 | 1,421,076 |

The output is a list of $2{,}624{,}604$ words with the last fixed bit (site 186) set to zero. The two completion searches were compared entry by entry. As a secondary check, the SHA-256 digest of the concatenation of the lexicographically sorted ASCII words, with no separators, is

~~~text
9b2b00303969e19806b2e7be19265f3ef917eb0fdcad840e27a03660a8773d37
~~~

For each returned word we count again. In the integer whose binary representation is the word, put $D=w\mathbin{\mathrm{xor}}(w\gg h)$. A hit corresponds to a zero bit in the union of $D,D\gg h,D\gg2h,D\gg3h$, restricted to the lowest $n-4h$ positions. This gives both $T$ and the number $B$ of hits at step 44. Counting internal even-site hits the same way on the even subword gives $q$. Subtracting $q$ from the number of hits at even steps gives $r$.

With both orientations restored as in §5, counting up to exchange of the two colours gives the following full list of sizes. Every count below ten is zero.

| Width | $T=10$ | $T=11$ |
|---:|---:|---:|
| 188 | 354,237 | 3,694,664 |
| 189 | 128 | 771,676 |
| 190 | 0 | 9,106 |
| 191 | 0 | 20 |
| 192 | 0 | 0 |

The same direct calculation in [extend.py](extend.py) tests $T+B\ge12$ on each word at length 188 in this table. It holds automatically for $T\ge12$. For each width the first nonzero column, or its absence at 192, gives the lower bound matching §1. The proof at 193 uses [a further search](WEIGHTED.md).
