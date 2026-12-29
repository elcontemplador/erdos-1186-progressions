# A concentration test on 236 sites

**Erdős #1186 · elcontemplador · 29 December 2026**

Number sites from 0. A hit is a monochromatic arithmetic progression of five terms with positive step at most 45. Let $T$ count hits, and let $E$ count only those of even step. All words use two colours.

## 1. Statement and consequences

**Concentration test.** On 236 sites, suppose no hit uses any of the first 38 or the last 38 sites. Then at least ten hits lie in each parity class, so $E\ge20$.

The assertion is a finite computation. Its proof below does not depend on the earlier minima. Here is why the test is useful. Suppose every word of length $a$ has at least $c$ hits, where $c\le19$. In any longer word with at most $c$ hits, all the hits must lie in the intersection of its length-$a$ windows. Indeed each such window already needs all $c$ hits. On $n\ge a$ sites that intersection is $[n-a,a-1]$ in zero-based notation.

* For $a\le198$ and $n=236$ the intersection is inside $[38,197]$. This contradicts the concentration test. The resulting lower bound is $c+1$.
* For $a=236$ and $n=312$ the intersection is $[76,235]$. Apply the test on the 236 sites from 38 to 273. The intersection is exactly the part left after removing 38 sites at each end of this subword. This gives the lower bound $c+1$ when the hypothesis on the shorter interval is $T\ge c$ with $c\le19$.

In particular the [bound of 18 at 198](SEVENTEEN.md) gives at least **19 at 236** and **20 at 312**. There are also useful versions with shorter inputs.

| Initial lower bound | At 236 | At 312 |
|---|---:|---:|
| $T\ge16$ at 196 from [the through-15 search](README.md) | 17 | 18 |
| $T\ge17$ at 197 from [the through-16 search](SIXTEEN.md) | 18 | 19 |
| $T\ge18$ at 198 from [the through-17 search](SEVENTEEN.md) | 19 | 20 |

The second application always uses the lower bound in the middle column. It does not need an example attaining that bound.

## 2. Fixed words

Assume a counterexample to the concentration test. Fix a parity class having at most nine internal hits. Write $f=0$ or $1$ for its first site and $X_i$ for the letter at $2i+f$, $0\le i<118$. A hit within this class has internal step at most 22. Its first and last indices must lie in $[19,98]$. Since both parity placements are allowed, reflection of the whole word and interchange of the two colours are legitimate.

[horizon.c](horizon.c) enumerates these 118-bit strings. For each hit with first and last indices $i,j$ charge the nonnegative price
$$
24+\max(-24,\min(24,117-i-j)).
$$
The two readings have prices adding to 48 per hit. With $q$ hits, some reading has total price at most $24q$ and can have leading colour zero. Both readings are allowed on a tie. The generator partitions the normalized 20-bit prefixes by the same permutation as [blocks.py](../verify/blocks.py). It counts every hit already contained in the prefix and every later one when its last letter is installed. It immediately excludes a hit whose first site is below 19 or whose last site is at least 99.

On a partial path the bounds are nine hits and $9\cdot24$ cost units. At a leaf apply the sharper price test $24q$. For each new site the bit masks for a black or a white hit are those of the [earlier generation](../verify/PROOF.md). If the remaining budget cannot pay the cheapest unblocked hit then only choices with **zero** new hits need be explored. The same is true after nine hits. A full buffer sets a persistent error flag, forcing repetition with a larger buffer. No counter that could wrap is used for rejection or as an unchecked array index. [horizon.py](horizon.py) also checks the level counts starting with 128 specified prefixes per batch and an upper bound of twice the preceding count at each subsequent depth.

## 3. A short inconsistency proof for a fixed word

For this check we read each stored word from its low bit. This reverses all fixed words together, which is harmless since both placements are checked. Let $Y_j$ be the site between $X_j$ and $X_{j+1}$, at position $2j+f+1$, for $0\le j<117$. The one remaining site of the free class can be ignored.

For odd $d\le45$ consider
$$
 X_i,\quad Y_{i+(d-1)/2},\quad X_{i+d},\quad
 Y_{i+(3d-1)/2},\quad X_{i+2d}.
$$
These are successive sites at step $d$. Use the test when $i+2d<118$ and either $i<19$ or $i+2d\ge99$. If the three fixed letters are all colour $b$, the two intervening letters cannot both have colour $b$. Thus assigning $b$ to either one forces the other to be $1-b$.

For each fixed word and each parity placement the certificate gives a single index $j$. Try both possible colours of $Y_j$. Close each assignment under the preceding implications. There is a contradiction when a letter is forced to have both colours, or five forced letters of one colour form an even-step hit touching a forbidden site. This uses only necessary implications. Showing a contradiction for both assignments rules out that fixed word in that placement. The strategy need not work on arbitrary instances. It must succeed on **every** fixed word returned here.

[pivot.c](pivot.c) searches for the indices by following implications on the 117 intervening vertices. [horizon.py](horizon.py) checks the indices independently using positions on the original 236 sites. It enumerates each start and step, builds the implications anew, and tests even steps in the free class. A bit in a column represents one fixed word and one proposed colour of its chosen site. The two placements are processed separately. An unsuccessful deduction, an unforced case or a missing index fails the check. No SAT solver is required.

## 4. Reproduction

Use 64-bit Python 3.11 or later on a little-endian 64-bit platform with an unsigned 128-bit integer type for the C searches. Run the following commands in this directory.

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared horizon.c -o horizon.so
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared pivot.c -o pivot.so
python -I -B check_horizon.py ./horizon.so ./pivot.so
python -I -B horizon.py ./horizon.so horizon-run --jobs 4
python -I -B horizon.py ./horizon.so horizon-run --check
~~~

Use a new empty run directory. The generation accepts half-open subranges of the 4,096 batches. The final command compares all regenerated fixed records and level counts with the archive before completing the checks. It also checks the local build identifier. The first run recorded the fixed-class library and the three C sources in the identifier. For that original run only, the readback has an explicit `--old-run` option. The current generator includes the Python driver, the helper modules and the generation parameters as well. The original enumeration and the later pivot checks are separate. The generator is unchanged in its choices of heads, words and prices.

To make a fresh transcript including new pivots use the following command.

~~~sh
python -I -B horizon.py ./horizon.so horizon-run --pivot ./pivot.so --write new.jsonl.xz
~~~

The short command below uses only the Python standard library. The [archive](horizon.jsonl.xz) consists of lines of JSON, each giving the batch index, histogram and fixed records. The first ten histogram entries count accepted words by cost $q$, followed by the visit counters at depths 0 through 120. Each fixed record contains a 30-digit hexadecimal word, $q$, and the two intervening-site indices in placement order.

~~~sh
python -I -B horizon.py
~~~

The short command checks the recorded fixed words, all deductions for both placements and both colours, and consistency of the batch information. It independently computes the number of admissible prefixes at depths 20, 21 and 22 in every batch. At these depths any hit would touch the forbidden left boundary, so all prefixes surviving from those levels must be hit-free. An omitted fixed word could hide a counterexample. Checking completeness requires the full enumeration.

[check_horizon.py](check_horizon.py) compares literal searches on 239,872 short strings and on four 30-bit prefixes at the production width. It checks all 232 pivot cases from the resulting 58 fixed words with scalar propagation, and rejects four altered inputs.

## 5. Execution record

All 4,096 batches passed. The first three recorded depths, 20 through 22, had 127,922, 201,499, and 312,912 visits respectively. Across all levels there were 1,000,673,183,257 visits to the fixed search. The following counts are before any attempt to complete the other parity class.

| Fixed hits | Distinct fixed words |
|---:|---:|
| 0 | 139,675 |
| 1 | 4,144 |
| 2 | 9,534 |
| 3 | 13,483 |
| 4 | 17,822 |
| 5 | 7,925 |
| 6 | 78,750 |
| 7 | 85,126 |
| 8 | 144,417 |
| 9 | 406,215 |
| **Total** | **907,091** |

The two placements and two colours gave 3,628,364 pivot cases. Every one led to a contradiction. Both an inspection against the generated batches and a second read of the compressed transcript as a standalone input passed. Its SHA-256 on the compressed bytes is

~~~text
ea521af6e8efe7d21cc08ca7e3691100c6e1ee6f7118e5e516b556321c2471b0
~~~
