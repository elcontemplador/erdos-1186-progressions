# Reproduction record

[Main guide](README.md) · [Short-window proof](FINITE.md) · [Long-window proof](WEIGHTED.md) · [Position and step weights](PACKING.md)

A computation has three different parts. The exhaustive searches establish the local inputs. A short arithmetic check bounds the load on each possible progression and evaluates the resulting lower sum. Tests with known outputs are a way to look for implementation errors. Tests and digests alone do not prove exhaustiveness.

## 1. Complete short-window searches

We checked the two shorter exclusions for 187 and 188 with two generators. Limiting the internal cost to four gives 72,228,165 different fixed words on 93 sites after identifying colour complements, including both directions. The normalized lists and costs matched. The exclusion counts are in [FINITE §4](FINITE.md#4-completing-the-other-class).

For five internal hits the central search visited 21,766,915,933,513 nodes. It produced 175,399,098 leaves and 350,798,065 oriented records. The two completions used different orders of the free sites and returned the same 2,624,604 words at length 188 with at most eleven hits through step 45. That total includes a budget test on the fixed parity as described in [FINITE §2](FINITE.md#2-reduction-by-parity). The counts by cost, orientation convention, full word digest and extensions are in [§6](FINITE.md#6-the-188-site-list-and-its-extensions).

The central enumeration is sufficient for the five-hit input. An independent generation from prefixes visited 87,443,423,835,448 nodes. We grouped the central records by their 14-bit prefixes after normalization. Sorting both sets within 512 batches gave an entry-by-entry match for all 350,798,065 oriented records including their costs. This comparison used its own ordering. The [prefix aggregation log](prefix-log.txt) records the further check using this second generation as input to the alternating completion. We loaded all 512 locally computed batches and compared the sorted outputs to the central search, word by word. Both 187-site lists were empty. All 2,624,604 outputs at 188 matched. Times in this log are for reading and comparing the saved results. The command with $\texttt{replay.py both}$ in [the guide](README.md) runs both calculations and comparisons from scratch when given a fresh directory.

The normalized 93-site list for cap five has digest

~~~text
359249939c33a622e3d3db92ced84b671c2fac4f30f7fbb8cfb5bc066c0e01e2
~~~

This is SHA-256 on the 256 sorted bins concatenated in increasing order as in [replay.py](replay.py) and [long.c](long.c), with two little-endian 64-bit limbs per record. These digests are for comparing runs. The proof does not depend on collision resistance.

The fixed generators also give a short check on counter size. A core of length thirteen has at most $2^{60}$ nodes at depth 73. A prefix of length fourteen has at most $2^{59}$. In each call [replay.py](replay.py) checks fewer than $2^{44}$ visits at depth 73. At most twenty more bits can be assigned, so each later count fits in 64 bits. In the 96-bit tilted searches the analogous cut is at 75, with a bound of $2^{43}$ and twenty-one bits left. The free-class routines reserve an unused final record when returning a list. A filled buffer triggers a rerun with more room. A counter which wrapped despite filling the buffer would overwrite that final sentinel.

## 2. At width 192

The identifiers in the table are the numbers used with the option $\texttt{--part}$. In row 5 the three new fixed bits are included before starting the free-class count. In the other rows each fixed word gives two starts, one for each parity. Visit counts in the completion include the initial state. Output counts precede the filter $q\le r$. Row 8 is optional for the packing.

| ID | Fixed words with placement | Completion visits | Outputs |
|---:|---:|---:|---:|
| 5 | 212,684,556 | 2,737,542,442,620 | 385,962 |
| 6 | 705,291,336 | 538,547,236,612 | 653,329 |
| 7 | 2,543,359,708 | 262,558,502,890 | 0 |
| 8 | 492,130,190 | 46,261,478,945 | 1,687,640 |

In the same order the last three generators visited 5,756,793,408,733, 14,575,345,643,437 and 5,760,028,407,068 nodes. Rows 5 and 6 were checked in 512 and 2,048 batches, rows 7 and 8 in 4,096 each. In the 96-bit searches the largest total at depth 75 in any one of these batches was 211,174,863, at row 7. We obtained no completed word in that row. Thus all possible violations with a tied internal cost of seven and at most one hit of step 44 are excluded. Row 8 instead returned 843,820 words for each placement before removing duplicate orientations.

For the separate total-cost-thirteen control, row 5 had 18,428 outputs, and row 6 had none. In both rows we checked that tightening both inequalities in the total-cost-fourteen run gives exactly the smaller lists before filtering. The separate search can be omitted in a reproduction. Restoring both orientations gives **33,618 words** up to colour. Of these 134 have twelve hits and 33,484 have thirteen. We checked all 67,236 one-site extensions. Exactly 228 have truncated cost thirteen, each with seventeen hits in full, and none have fewer than thirteen. All 456 extensions of these 228 have truncated cost at least fourteen.

### Additional four-row calculation

All four rows give 1,231,997 distinct 192-site roots up to reversal and colour exchange, after the $q\le r$ filter. Restoring orientations but still identifying colour exchange gives the following counts. We append at the right and retain words of cost at most fourteen, counting steps 1 through 45.

| Sites | $T=12$ | $T=13$ | $T=14$ |
|---:|---:|---:|---:|
| 192 | 134 | 33,484 | 2,429,492 |
| 193 | 0 | 228 | 44,880 |
| 194 | 0 | 0 | 342 |
| 195 | 0 | 0 | 0 |

All 342 survivors at 194 have exactly eighteen hits when the longer steps are also counted. Any colouring with at most fourteen full hits would have occurred on this list. The [example with fifteen](witness.py) therefore gives the exact full minimum at 194. At 195 the empty list and the example with fifteen truncated hits give the exact truncated minimum. The [additional computation](../extra/README.md) gives sixteen for the full count there.

A separate recount used one byte per colour and direct comparisons of five letters on every 192-site output. It checked the costs and the number of hits at step 44 before deduplicating. It tried both appended letters in each orientation and recounted the surviving extensions. For comparing runs, the sorted 2,463,110 oriented 192-site words, each normalized to start with zero and concatenated as ASCII without separators, have SHA-256

~~~text
90a82b69e2b6627ae3bca7e8b948987cade5f92462aab3b3144c79cebaf2e7ab
~~~

## 3. Checkers and controls

The [control log](controls-log.txt) records the first two groups of commands in [the guide](README.md) with the witnesses and small checks first and the packing and effective threshold computations last. The shared libraries were freshly compiled with Zig cc for x86-64 Windows, including BMI2 and POPCNT. Earlier control runs also used the portable paths. The short and sample comparisons include 489,201 fixed words, 525,024 completions, 21,379 leaves for the tilted tests at small sizes, and 64,140 fixed words in the full-length special-step samples. Zero-hit samples and positive samples are both included. Some tests deliberately increase a budget to obtain nonempty answers. The independent [direct implementation](direct.c) is for these comparisons.

The two evaluations of the 84,707 plan rows use different lower sums. Their floors in units of $10^{-15}$ are 101173486604 and 101031571653. An independent internal check, using differences of placement counts with rounding at scale $10^{50}$ and reporting at scale $10^{30}$, enclosed the credit of this particular plan between 101173486604744440114437670 and 101173486604744440114437671 at that scale. Both ends of that interval refer to the credit of the plan. Neither provides an upper bound on $\delta_5$.

For the [effective threshold](EFFECTIVE.md), the computation has 155 constant position intervals and 13,001 periodic intervals. The lower main term rounded down at scale $10^{15}$ is 101137092683. The upper variation rounded up term by term at scale $10^8$ is 40664265692. A separate summation using the signed jumps with the final drop included gave the same integers.

## 4. Scope

The [log of the final joint check](run-log.txt) records the aggregation of all four searches. A local driver read the batches in the order 5, 6, 8, 7 as they became available and passed them to the analysis in [weighted.py](weighted.py). The times cover reading, waiting for final batches and checking the output. They exclude the work of generating the batches. Each summary contains a list of four totals in order, namely generation visits, fixed words with placement, completion visits and outputs. The first zero in row 5 stands for the separately counted 93-site enumeration. Each parity digest uses the concatenated sorted ASCII words before filtering, normalized to end the fixed class in zero. The final placement check covers only [the first branch at 195](SHIELD.md).

We used separate enumeration and completion jobs with local checkpoints to share expensive fixed lists between budgets. The published programs integrate those steps and can start with empty storage. The long searches used optimized builds. We compared intermediate data, tested the integrated routines on selected batches and ran the controls with portable builds. The [later full case at 195](SHIELD.md) is separate. Its second branch is independent of the bounds in this file.
