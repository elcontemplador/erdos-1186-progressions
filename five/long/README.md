# Five-term progressions beyond the 186-site window

**elcontemplador · Computer-assisted research draft for [Erdős #1186](https://erdosproblemaday.com/problem/1186) · 27 December 2026**

[Resumen en español](RESUMEN.md) · [Short windows](FINITE.md) · [A weighted inequality](WEIGHTED.md) · [Packing](PACKING.md) · [Run record](COUNTS.md) · [Second search](../verify/README.md)

Count monochromatic five-term arithmetic progressions in a two-colouring of $1,\ldots,n$, once per start and **positive** step. Write $A(n;5)$ for the minimum. The corresponding truncated count uses only steps up to 45. The two minima already differ at 193.

**Scope.** The computations give exact minima through 194 and a truncated minimum at 195. The [additional classification](../extra/README.md) gives the full minimum at 195.

| $n$ | 186 | 187 | 188 | 189 | 190 | 191 | 192 | 193 | 194 | 195 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Minimum through step 45 | 8 | 9 | 10 | 10 | 11 | 11 | 12 | 13 | 14 | 15 |
| Minimum over all steps | 8 | 9 | 10 | 10 | 11 | 11 | 12 | 14 | 15 | 16 |

In any 192-site window let $T$ be its truncated count and $B$ the number of hits at step 44. The key local inequality is $2T+B\ge30$. For each of $T=12,13,14$ there is a colouring attaining equality. Windows with few hits have to concentrate some of them at a particular step. This makes the weighting useful.

The [integer plan](plan.txt) then gives
$$
  \delta_5=\liminf_{n\to\infty}\frac{A(n;5)}{n^2}
  \ \ge\ \frac{101173486604}{10^{15}}\ >\ \frac1{9900}.
$$
A [finite version](EFFECTIVE.md) gives $A(n;5)>n^2/9900$ for every integer $n\ge10^{13}$. We use the normalization by $n^2$ throughout. This is a fixed-length lower bound. The order as the number of terms grows remains open. The [review of the five-term bound](https://erdosproblemaday.com/submission/w7rsnd) checked the packing, threshold and examples, leaving the exhaustive searches unverified. Our [second implementation](../verify/README.md) covers the finite inputs used by the packing, including 186, without the original search programs.

**Update on 29 December.** With the same eight local inputs a [second calculation](../threshold/README.md) gives the finite bound from 10,000 onwards and $\delta_5>1/9820$. The commands here still reproduce the first version.

## Reading order

1. [The earlier proof](../FIVE.md) supplies 186. [FINITE](FINITE.md) gives the finite search through 192, including $T+B\ge12$ at 188.
2. [WEIGHTED §§1–3](WEIGHTED.md#1-three-searches) give the 192-site inequality and count the cheap extensions through 194. The packing uses the truncated minimum at 194.
3. [PACKING](PACKING.md) separates chains by step. A window of a given width and stride can be placed at different starts depending on the chain length. The two small checkers take the finite bounds as hypotheses. They verify the loads and evaluate the sum independently.
4. [WEIGHTED §5](WEIGHTED.md#5-optional-fourth-search) is a further enumeration for the full count at 194 and the truncated one at 195. The [full count at 195](SHIELD.md) was completed separately and checked by [another search](../extra/README.md).

The starting points are [David Rosa's overlapping windows](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/joint.md) and [his residue packing](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/residue_packing.md). In particular the 186-site upper witness and the parity observation at small costs precede this work. See the [earlier account](../FIVE.md) for attribution. No priority claim is needed for the calculation.

## First checks

Use a complete checkout and work from **this directory**. CPython 3.11 or later with its standard library suffices. The programs use neighbouring modules. Do not isolate the interpreter from this directory. No external solver, numerical optimizer or downloaded data are needed.

~~~sh
python3 -B -S witness.py
python3 -B -S packing.py
python3 -B -S audit_pack.py
python3 -B -S controls_pack.py
python3 -B -S effective.py
~~~

The witness check lists each progression in one example per width. The two packers read the same plan. At scale $10^{15}$ expect the respective lower integers 101173486604 and 101031571653. The latter uses a finite lower sum. The controls include purposely overloaded inputs. The finite estimate uses 13,156 intervals and checks both its main term and error using integers. None of these commands enumerates all colourings.

## Build and test

Use GCC or Clang on a 64-bit target supporting unsigned 128-bit arithmetic. Compile the two translation units below. Other C files, including those in the parent directory, are included by the first one.

~~~sh
cc -std=c11 -O3 -fPIC -shared long.c -o long.so
cc -std=c11 -O3 -fPIC -shared direct.c -o direct.so
python3 -B -S controls.py
python3 -B -S controls_weighted.py
python3 -B -S controls_direct.py
python3 -B -S controls_shield.py
~~~

On 64-bit Windows with a GNU-compatible target omit $\texttt{-fPIC}$ and name the libraries $\texttt{long.dll}$ and $\texttt{direct.dll}$. On an x86-64 CPU with fast BMI2 bit extraction and POPCNT add $\texttt{-mbmi2 -mpopcnt}$ for speed. The direct library is used only for tests. The controls compare complete short searches, larger samples, both parity placements and positive cases. See [the run record](COUNTS.md) for the distinction between controls and exhaustive work.

## Full computations

Run the [186-site verification](../README.md) separately, including its finite search. For the new packing one complete run of each of the following is sufficient.

~~~sh
python3 -B -S replay.py middle --jobs 4 --cache .work
python3 -B -S weighted.py --jobs 4 --cache .work
~~~

The first command includes the cheaper 187 and 188 exclusions, the width-188 list at budget eleven and its extensions. The second runs the three searches at 192 needed by the packing. Here are the longer options.

* Substitute $\texttt{replay.py both}$ for the first command to generate both fixed lists and compare them entry by entry with the costs. This also compares the two completion orders. The argument through 192 needs only one complete method. The choice $\texttt{prefix}$ runs the slower alternative alone. With $\texttt{--cap 4}$ a run checks just 187 and 188.
* Add $\texttt{--extended}$ to the second command to include the fourth search. This restores all colourings of truncated cost up to fourteen on 192 sites, up to colour and reversal, before following their extensions in both directions. The three searches alone can omit cost-fourteen words.
* Use $\texttt{--part 5}$, $\texttt{--part 6}$, $\texttt{--part 7}$ or $\texttt{--part 8}$ with the same cache to examine individual branches. The final unpartitioned command is needed to combine them. The optional $\texttt{--part 9}$ and $\texttt{--full195}$ relate to [the first method at 195](SHIELD.md).

These are long jobs. Budget many tens of CPU-hours per large search on a recent desktop, with substantial variation by processor and compiler. Start with a few workers. With four workers allow several GB of RAM and at least 40 GB of free storage if comparing both lists with a cache. The temporary comparison alone uses about 11.3 GB and opens 256 files. Set $\texttt{--temp}$ to an existing directory on a suitable disk if needed.

Omit $\texttt{--cache}$ for a fresh run or give it an empty directory on the first attempt. An interruption can then be resumed with the same command and the same files. Use short paths on Windows. The [checkpoint reader](checkpoint.py) checks digests and names the directory using the compiled library and Python sources. A digest cannot establish that a search was done. Use only a cache you generated yourself and do not run the same job twice into one directory at once.
