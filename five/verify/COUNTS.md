# Reproduction of the eight finite inputs

**Erdős #1186 · 29 December 2026 · [Argument](PROOF.md) · [Commands](README.md) · [First run](../long/COUNTS.md)**

The second calculation rebuilt the two lists needed for the $n^2/9900$ result. The programs use the same division into even and odd sites. They have new implementations of the fixed search, the completion and the check of the short extensions. In particular the 192-site search makes its own fixed classes. It can run without the 188-site list and without any earlier checkpoints.

The search went through all 524,288 fixed heads in 4,096 batches, with span three in the completion. We used the two-pass procedure in [§5](README.md#5-alternative-with-fixed-arrays-saved), with the two C sources built separately. Generation and completion overlapped. The first generation started at about 06:12 UTC and the last completion ended at about 10:36 UTC on a Ryzen AI Max+ 395 also doing other calculations. Summing elapsed times of individual batches gives 229,603 and 86,888 seconds, respectively. These sums count concurrent workers separately. They do not predict the elapsed time on other machines.

## Fixed words

One reading per orbit under reversal and colour exchange, before selecting a placement. In the 96-site column the last row excludes fixed hits of internal step 22.

| Fixed hits | 93 sites | 94 sites | 96 sites |
|---:|---:|---:|---:|
| 0 | 21,527 | 20,054 | 21,290 |
| 1 | 185,802 | 166,433 | 162,983 |
| 2 | 1,131,286 | 999,850 | 906,633 |
| 3 | 5,901,454 | 5,126,580 | 4,345,921 |
| 4 | 28,874,059 | 24,290,632 | 19,244,576 |
| 5 | | 111,839,935 | 81,662,226 |
| 6 | | | 345,058,619 |
| 7 | | | 1,266,122,744 |

There were 1,896,082,604 records and 14,293,061,301,531 visits in the generation, counting from depth 20. The largest batch had 3,072,368 records, the largest single head 2,757,831. Level 76 had 323,154,882,253 visits in total, at most 169,785,316 in any batch. The largest level over all batches combined was 68 with 694,372,066,433 visits. See the [counter-size argument](PROOF.md#5-scope-and-counter-sizes).

As an additional local check we restored the two directions and put zero at the first site. For the overlap with the old 93-site generator, we appended all needed suffixes to its outputs and tested the costs. Comparing sorted records in each bin matched 72,228,165 at 93 through cost four, 284,884,431 at 94 through five, and 212,684,556 at 96 through five. This auxiliary comparison uses the original working files. The reproduction here needs none of them.

## Filling the other class

| Width | Fixed parity | Placements | Non-leaf visits | Outputs |
|---:|:---|---:|---:|---:|
| 186 | even | 7,240,069 | 4,713,792,571 | 0 |
| 186 | odd | 7,240,069 | 4,777,135,635 | 0 |
| 187 | even | 6,312,917 | 4,540,027,507 | 0 |
| 187 | odd | 36,114,128 | 13,259,503,458 | 0 |
| 188 | even | 142,443,484 | 139,075,266,037 | 987,820 |
| 188 | odd | 142,443,484 | 139,177,087,867 | 1,637,159 |
| 192 | even | 1,717,524,992 | 1,207,968,841,932 | 401,773 |
| 192 | odd | 1,717,524,992 | 1,201,947,767,400 | 544,982 |
| Total | | 3,776,844,135 | 2,715,459,422,407 | 3,571,734 |

As in [§5 of the argument](PROOF.md#5-scope-and-counter-sizes), the completion visits are diagnostics. All decisions use the local budgets. The program checks each fixed cost again, rejects bad record widths and retries with a larger buffer on overflow. It checks each result against its fixed record.

The [batch record](batches.jsonl.xz) allows prefixes of the calculation to be compared before a full run. For example, batch 211 has 209,001 fixed words and gives 3,051 outputs at 188 and 2,813 at 192. Its two binary SHA-256 values in record order are

~~~text
1463709cadcf00b270b83cc94275282db0c60288c63a8862b9ec5061cc0ec836
a97cecce6f84ac16612f4ae37ef2c50dd132c18c003b802d0449288f4ca6fb61
~~~

## Comparison of actual words

We identified the two placements by reflecting the odd one to even and required a zero at the last even site. At width 188 there were 375 repeats, all between different placements with a reflection-symmetric fixed class up to colour. At width 192 there were none. The following counts are before any filter requiring that the fixed class be cheaper than the other one.

| Fixed hits | Distinct at 188 | Distinct at 192 |
|---:|---:|---:|
| 0 | 192 | 0 |
| 1 | 12,099 | 535 |
| 2 | 83,999 | 4,413 |
| 3 | 296,868 | 26,838 |
| 4 | 810,370 | 104,367 |
| 5 | 1,421,076 | 249,809 |
| 6 | | 560,793 |
| 7 | | 0 |
| Total | 2,624,604 | 946,755 |

The old run at 192 had 385,962 outputs in case 5 and 653,329 in case 6. The latter used more than one representative for some fixed classes. Case 7 had no outputs. Normalizing as above gives the same set of **946,755** words. In particular, the extra [case 8](../long/COUNTS.md#2-at-width-192) is not part of this comparison. It is not needed for $2T+B\ge30$ or for the cheaper extensions used in the packing.

We compared every entry of both new sets with the earlier working files and with the compressed lists in this directory. The lists have a single LF after each word. SHA-256 on all ASCII digits in sorted order with line endings removed gives

~~~text
188  9b2b00303969e19806b2e7be19265f3ef917eb0fdcad840e27a03660a8773d37
192  e6e83fb32033135df1768cd5b7b2a4e980a712d95e662a50e7e6031803f31882
~~~

Both sets agreed exactly. Direct counts on the returned words and the [short extensions](PROOF.md#4-checking-the-output-and-extending-it) gave all eight inequalities used in the [original weight plan](../long/PACKING.md#1-local-inputs). Checking only the saved lists skips the expensive step of proving coverage. For that step use the [full replay](README.md#4-repeat-the-complete-calculation).
