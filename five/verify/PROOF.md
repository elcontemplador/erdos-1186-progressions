# Exhaustive check of the short-window inequalities

**elcontemplador · Erdős #1186 · [Reproduction guide](README.md)**

A word of length $N$ has two colours and sites $0,\ldots,N-1$. A hit consists of five equally spaced sites of a single colour. Count the starting position and the positive step once. Write $T$ for the number of hits with steps $1,\ldots,45$ and $B$ for the number of those with step 44. Let $A$ count all hits in the word.

Here is a second computational route to **all eight inputs** of the [packing](../long/PACKING.md#1-local-inputs). It uses neither the old lists nor their sizes for pruning. The geometry of the problem and some ideas, especially parity and charging the centre, are shared with the first route. The implementations of both searches are new. This is a finite exhaustive argument with conventional compiled programs.

| Width | Required for packing | Additional check |
|---:|:---|:---|
| 186 | $T\ge8$ | |
| 187 | $T\ge9$ | |
| 188 | $T\ge10,\ T+B\ge12$ | |
| 190 | $T\ge11$ | |
| 192 | $T\ge12,\ 2T+B\ge30$ | |
| 193 | | $T\ge13,\ A\ge14$ |
| 194 | $T\ge14$ | |

The 192-site inequality on its own does not assert that every word with $T=14$ is in the supplied lists. A separate [supplementary calculation](../long/WEIGHTED.md#5-optional-fourth-search) handles the missing case for other applications.

## 1. Which class to fix

Write $F_i$ for site $2i+f$ and $R_j$ for site $2j+1-f$, with $f=0$ or $1$. Hits of even step have internal step at most 22 within a class. Let their numbers be $q$ in $F$ and $r$ in $R$. Write $M$ for the number of odd-step hits. If $T\le G$ and $q+\epsilon\le r$, then
$$
 q+r+M\le G,\qquad 2q+M+\epsilon\le G. \tag{1}
$$
Choose the class with the smaller count as fixed. For odd length choose the shorter class on ties. The two budgets (1) suffice. Keeping a leaf even when $q+\epsilon>r$ cannot lose a counterexample.

| $N$ | $G$ | $f$ | Fixed length | $\epsilon$ | allowed $q$ |
|---:|---:|:---:|---:|---:|:---|
| 186 | 7 | 0,1 | 93 | 0 | 0 to 3 |
| 187 | 8 | 1 | 93 | 0 | 0 to 4 |
| 187 | 8 | 0 | 94 | 1 | 0 to 3 |
| 188 | 11 | 0,1 | 94 | 0 | 0 to 5 |
| 192 | 14 | 0,1 | 96 | 0 | 0 to 6, or 7 without internal step 22 |

To violate $2T+B\ge30$ one must have $T\le14$. At $q=7$ (with $q\le r$) this forces $q=r=7$, $M=0$ and $B\le1$. At least one class has no hit of internal step 22, and we take it as fixed. This restriction also keeps **every** $T\le13$ word up to symmetry. The cases at 186 and 187 have to be empty.

At even length reflection interchanges the parities and reverses the order within each. Trying both placements of a representative of $F$ up to reflection therefore covers all words up to reflection. For 187 reflection preserves both parities, so the same reasoning works separately for each row. Exchange of colours throughout is always harmless.

## 2. A single enumeration with three stopping lengths

[cover.c](cover.c) reads the fixed word left to right with first bit zero. Give a hit with centre $j$ in length $L$ charge
$$
 c_L(j)=23+\max(-23,\min(23,L-1-2j)).
$$
The charges of a hit in the two readings sum to 46. Take the reading of total charge at most $23q$. On equality choose the lexicographically smaller reading after setting the initial colour to zero in each. This selects exactly one word in each orbit, including orbits fixed by a reflection or a reflected complement.

During descent we use **only** the charges $c_{96}$, even for the short words. Reject more than seven hits, seven hits including an internal step 22, or charge above 161. All these conditions persist on appending. For a required word of length $L<96$ the charge in this descent is at most
$$
 23q+(96-L)q \le
 \begin{cases}
  104 & (L=93,\ q\le4),\\
  125 & (L=94,\ q\le5),
 \end{cases}
$$
since clipping is 1-Lipschitz. Thus every prefix of the chosen representative survives to its own stopping length. The routine records it there, using its own $c_L$ test, without requiring an extension to 96. At 96 it uses the running charge.

Every 20-bit head starting in zero occurs once. For $0\le j<4096$, $0\le i<128$ the integer head is
$$
 (324173(128j+i)+82357)\bmod 2^{19}.
$$
The multiplier is odd. The prefix is itself tested for all completed hits and charges. After that, a new letter adds exactly the hits whose last site is the new site. With the latest old bit at offset zero, bit $h-1$ of each of four masks comes from offsets $h-1,2h-1,3h-1,4h-1$. Only $4h\le n$ is active when $n$ old sites are present. AND of the masks tests colour one and NOR tests colour zero. Gathering bits in increasing order implements these offsets. The third mask starts at offset 2, the fourth uses two limbs.

When no further hit is affordable, try exactly the colours that create **zero hits**. This shortcut is used only if the hit cap is reached or the remaining charge is strictly less than the cheapest possible single charge at this position. If both colours are free, the call visits zero recursively then continues with one. Otherwise every affordable colour is visited, updating the cap, count and charge separately.

The records are two little-endian 64-bit limbs. The first is the low part of the word $x$, whose leading letter is its highest position. The second is the upper 32 bits of $x$ followed by one byte for length and one for $q$. The completion uses bit zero as $F_0$, so reverses the generated fixed order. This fixed convention still gives one representative of each orbit.

## 3. Completing an interval of free sites

[merge.c](merge.c) counts the fixed hits again before using a record. For each eligible placement it starts at $\lfloor(|R|-1)/2\rfloor$ and grows a contiguous interval. The usual order alternates three steps to the right with three to the left, taking the other end when necessary. The first site counts as a right step. At stage $k$ there are $k$ assigned sites. If the next is $j$ and its direction is $\sigma\in\{1,-1\}$, the old sites in order from that end are $j-\sigma,\ldots,j-k\sigma$. Two words store this order and its reversal. Appending a bit $v$ gives $2x+v$ at the active end and $y+2^k v$ at the opposite end. The two views are exchanged upon changing direction.

Internal hits of the free class are counted by the four-offset test of §2 on this interval. Write $p=2j+1-f$ for the new site in the full word. For an odd step $d$, denote the fixed sites at $p-\sigma d,p-3\sigma d,p+\sigma d,p+3\sigma d$ by $I_1,I_3,O_1,O_3$ respectively. Use only tests for which all sites are in the word. Write $R_{-a}$ and $R_{+a}$ here for the free sites with class indices $j-\sigma a$ and $j+\sigma a$.

A mixed hit contains two or three free sites. The last of its free sites in the assignment order must be an extreme one of these sites, since the old interval was contiguous. These are precisely the new mixed hits for a choice of $v$.

| Free sites other than the new one | Required fixed sites | When tested |
|:---|:---|:---|
| $R_{-d}$ | $I_1,I_3,O_1$ | $d\le k$ |
| $R_{-d},R_{-2d}$ | $I_1,I_3$ | $2d\le k$ |

All the sites in the row must have colour $v$. Subtract these hits from both remaining budgets in (1), and the free internal hits from the first budget only. No hit is counted twice.

### A lower bound from unassigned sites

A mixed progression whose assigned sites all agree in colour $v$ and which has exactly one unassigned site gives an obligation at that site. Choosing $v$ there will close a hit. It suffices to store one bit per site and colour. A site with obligations of both colours costs at least one future mixed hit. Distinct such sites certify distinct hits, since each certifying progression has just one unassigned site. If their number exceeds either remaining budget, prune. The hits themselves are charged only upon closing the progression.

Here are all new obligations after placing $v$ at $j$, using the same convention as above. All specified old sites must have colour $v$.

| Future free site | Test on old free sites | Fixed sites | Range |
|:---|:---|:---|:---|
| $R_{+d}$ | none | $I_1,O_1,O_3$ | all |
| $R_{+d}$ | $R_{-d}$ | $I_1,O_1$ | $d\le k$ |
| $R_{-d}$ | none | $I_1,I_3,O_1$ | $k<d$ |
| $R_{-2d}$ | $R_{-d}$ | $I_1,I_3$ | $d\le k<2d$ |

In particular a free triple with the middle site still unassigned cannot have both extremes assigned. Obligations are relative to the ends, bit zero denoting the next site beyond that end. Remove the consumed site and shift the active end by one. The new indices in the table are $d-1,d-1,d-1-k,2d-1-k$ respectively. Each is between zero and 44 where used. Swap ends along with the two word views.

### Bit implementation

For $d=2g+1$, bit $g$ of the step masks corresponds to that odd step. On either side the fixed letters at distances $d$ and $3d$ are at offsets $g$ and $3g+1$ from the nearest fixed site on that side. The nearest fixed indices to the right and left of $p$ are $j+1-f$ and $j-f$. A step mask excludes out-of-range sites even in the complemented tests. Offset 67 for $g=22$ is handled explicitly. The old free sites are at offsets $d-1=2g$ and $2d-1=4g+1$ in the active word. Gathering odd bit indices first gives the distances $2h$, and another gather gives $4h$ or $2d$ as needed.

The two far-side shifts used to record obligations deserve care. A binary obligation across the interval requires $k<d\le45$, so its 64-bit shift is safe. For a triple the position $4g+1$ can exceed 63, so it is scattered into **two** limbs before shifting by $k<2d\le90$. The masks after shifting fit into a single limb. [check_merge.py](check_merge.py) tests the new hits and the absolute positions of both colours of pending obligations against an explicit list of progressions after every placement in its controls.

### Checking the elementary tests

The events have a special form which makes the addresses used in the code easy to check. Fix a stage, a colour and a step slot. Before unions between slots, each bit used to charge a hit or to create an obligation is identically zero or a conjunction of tests that old letters are that colour. This follows directly from the masks in `choices`, `preceding` and `prepare`. Extraction, shift and reversal are coordinate selections. For a fixed colour the site tests use only AND, or the equivalent complement of OR for zero. Active slot masks are constants. In particular there is **no** data-dependent choice of an address in these expressions.

Give every assigned letter the chosen colour. For each nonzero slot, change just one old letter at a time and record exactly the changes which turn the slot off. This recovers its full set of arguments, since the predicate is a conjunction. Append the current site and, for an obligation, the single future site returned by using that slot alone in `advance`. On the literal side, take each progression with a free site and look up its last free site in the order of placement. For a mixed progression use its penultimate free site as the moment at which an obligation is created. The two multisets must agree, including the stage, the target and all five physical sites. A free-only progression is charged when complete and creates no obligation here.

[layout.c](layout.c) exposes the individual slots from the two sources. [layout.py](layout.py) performs this comparison. For each span the four production lengths, two placements and two colours give 52,360 closing tests and 35,420 obligations. The corresponding check of the fixed class has 2,200 endpoint tests. For example, changing the extraction at offset 67 to offset 66 in a separate test build loses a closing test involving sites $(0,45,90,135,180)$, which the check rejects at width 186.

The argument identifies the elementary predicates given their conjunction structure. It does not certify the surrounding traversal, counters, compiler or machine. In particular the persistence of obligations as the interval grows is a separate shift-and-union argument and is also tested in [check_merge.py](check_merge.py).

## 4. Checking the output and extending it

Each saved completion gives the fixed and free words, the input record index, the width, the placement and $q,M,T$. [readback.py](readback.py) recomputes the counts from complete words using the masks for five equal letters at distance $d$, for both colours. The records are normalized by reflecting odd placements to even, then exchanging colours when necessary to give zero at site $N-2$. Equal normalized rows from different placements can occur when the fixed class equals its reflection up to colour. A repeat within a placement is an error.

The word lists are compared in increasing binary order, including leading zeros. There are 2,624,604 distinct rows at 188 and 946,755 at 192. These counts refer to the search budgets, including the second inequality of (1). Restoring both orientations and setting the first colour to zero gives the following checks after short extensions. Every retained extension has a unique prefix. Extending on the right charges exactly the hits whose last site is new. Costs never decrease.

| Starting search | Width | Cap | Counts by $T$ up to colour, both readings |
|---|---:|---:|:---|
| 188 | 188 | 11 | 354,237 at 10 and 3,694,664 at 11 |
| | 189 | 11 | 128 at 10 and 771,676 at 11 |
| | 190 | 11 | 9,106 at 11 |
| | 191 | 11 | 20 at 11 |
| | 192 | 11 | none |
| 192 | 192 | 13 | 134 at 12 and 33,484 at 13 |
| | 193 | 13 | 228 at 13 |
| | 194 | 13 | none |

Every one of the 228 rows at 193 has 17 hits counting all steps. A separate [packed checker](quick.py) uses a byte per word in each column. It tests both directions, including old hits at steps 46 and 47 in the 192-site parent before counting the new hits at steps through 48. A byte reaches at most $15+188<256$ before the low-cost test after each step. After that check each retained total is at most 15. The quantities sent to the threshold comparisons are below 128 in every lane.

## 5. Scope and counter sizes

Each head has at most $2^{56}$ descendants at length 76. The driver requires fewer than $2^{43}$ there, with at most twenty decisions to go. This suffices for individual unsigned 64-bit level counts. Sums over prefixes are Python integers. The completion visit counters are diagnostics modulo $2^{64}$ and never govern a branch. Capacity is guarded before a write, with a persistent overflow return and retry with more space. A failed trial is never included in the enumeration. The actual lengths and per-case output counts are checked in Python.

The reference lists can be checked without any C compilation. That tests the inequalities for the words present and their extensions. Proving that missing words cannot change the result requires the enumerations in §§2–3. The list comparison and file digests serve to make disagreements easy to locate. No result here uses a random sampling assumption.
