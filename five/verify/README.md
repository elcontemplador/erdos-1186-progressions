# A second route to the finite packing inputs

[Mathematical argument](PROOF.md) · [Counts and timings](COUNTS.md) · [Resumen en español](RESUMEN.md) · [Original search](../long/README.md) · [Packing](../long/PACKING.md)

Two questions are separated here. Do the stored words pass the inequalities? Did the original search miss words? The first takes seconds to check. The second requires an exhaustive search. This directory contains a new implementation of the latter, with no imported search code or precomputed input filters. It shares the parity idea and the use of charges depending on the centre of a progression with the original calculation. This is a reproduction by the submitting authors. It is not a formal proof or an external replication.

The [external review](https://erdosproblemaday.com/submission/w7rsnd) checked the weight plan and the explicit threshold, leaving the finite inputs open. The target is the complete list at 188 under the two budgets of [§1](PROOF.md#1-which-class-to-fix), and the inequality $2T+B\ge30$ at 192. Here $T$ counts monochromatic five-term progressions of steps 1 through 45, and $B$ counts those of step 44. The computation also covers the other local inputs needed by the packing. The optional fourth case in the original search and [the proof at 195](../extra/README.md) are separate.

Run commands from this directory. Use 64-bit Python 3.11 or newer, standard library only.

## 1. Check what is actually in the lists

~~~sh
python -I -B check_quick.py
python -I -B quick.py
~~~

The two compressed files contain 2,624,604 and 946,755 binary words respectively. Each word has its full width with leading zeros and a single LF. After reflecting the fixed class onto the even sites, exchange colours so that the last even site is zero. Rows are in strict lexicographic order. The SHA-256 labels are on the ASCII digits concatenated **without** line endings.

[quick.py](quick.py) checks the syntax, order, digests and budgets, counts hits directly for every word with packed integer arithmetic, and tests the needed extensions. [check_quick.py](check_quick.py) includes the four long hits already inside a 192-site example and 16 rejected mutations. A list can pass these tests even though a counterexample is missing from it.

## 2. Build the two searches and test the implementation

Compile both C files into one library. A little-endian 64-bit target with unsigned 128-bit integers and the GCC or Clang builtins is needed. The following build uses local CPU features. Use a compiler you trust and build on the computer running the checks.

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared cover.c merge.c -o check.so
python -I -B controls.py ./check.so
~~~

On x86-64 Windows with Zig cc 0.14.1 and hardware support for BMI2 and POPCNT we used these options. Substitute the DLL path for the shared object in the remaining commands.

~~~powershell
zig cc -std=c11 -O3 -mbmi2 -mpopcnt -Wall -Wextra -Werror -shared cover.c merge.c -o check.dll
python -I -B controls.py ./check.dll
~~~

Omitting the CPU flags gives a portable path. Bit extraction and deposit can be appreciably slower in software. The checks include scalar enumeration on short instances, comparisons after each individual free placement, positive examples at the production widths, and tests for output overflow. See [check_cover.py](check_cover.py), [check_merge.py](check_merge.py) and [check_pair.py](check_pair.py).

## 2a. Verify the elementary tests at every site and step

The following additional check takes a few seconds. Compile [layout.c](layout.c) **alone**, since it includes both sources above.

~~~sh
cc -std=c11 -O3 -march=native -Wall -Wextra -Werror -fPIC -shared layout.c -o layout.so
python -I -B layout.py ./layout.so 3 4
~~~

[layout.py](layout.py) reconstructs the arguments of every elementary bit test on the production geometries. It compares them to a direct enumeration of five equally spaced positions. It checks closing hits and the creation and destination of obligations before several obligations at the same site are combined. The argument for why only single defects are needed appears in [PROOF §3](PROOF.md#checking-the-elementary-tests). This check can be run on its own. It has no search inputs, lists or checkpoints. On Windows, use the same local build options as in §2 with the source and output names changed.

## 3. Try a prefix or a full batch

~~~sh
python -I -B spot.py ./check.so 85778 0 277948 --span 11
python -I -B replay.py ./check.so example --start 211 --end 212 --jobs 1
~~~

[spot.py](spot.py) accepts any integers from 0 to 524287. Each denotes the 20-bit head of the fixed word, including its initial zero. It makes both searches from that head and independently selects the corresponding stored words using their fixed class, orientation and charge. The three heads above give 590 matches including placement. A different span changes the order of filling the free sites.

[replay.py](replay.py) repeats batches of 128 heads. The example uses 209,001 fixed words and gives 3,051 outputs at 188 and 2,813 at 192. Compare a range of the reader's choice by changing the two endpoints. The end is exclusive. A successful sample only settles the specified range.

## 4. Repeat the complete calculation

~~~sh
python -I -B replay.py ./check.so new-run --jobs 8
~~~

Use a **new directory** for a fresh computation. The program regenerates fixed words in memory, completes both placements as applicable, verifies the source indices of the reported words, and keeps only counters and completions. A second invocation with the same build and directory reuses completed batches after checking their contents. Use only your own checkpoints. To divide work, run disjoint ranges using the same build in the same private directory, then run the unrestricted command there. Keep several GiB free for memory and at least 250 MiB of free disk space. Wall time depends strongly on the processor and number of workers.

There are 4096 batches. Our two-pass run with concurrent workers took about four hours and twenty-four minutes from the start of the first batch to the end of the last, before the final comparison. See the [run record](COUNTS.md) for hardware and counts. The reference record is read **after** the search. Its rows give the batch number, fixed counts per head, fixed histogram, depth counts, fixed digest, the eight triples (placements, visits, leaves), and the output digest. The eight triples are flattened in order of widths 186, 187, 188, 192, with placements zero then one within each width. For the histogram entry $8(96-L)+q$, $L$ is the fixed length and $q$ its hit count. Both binary digests use the C record order and little-endian limbs. The `--no-manifest` switch skips this comparison. With all batches present, the program recounts every returned word, checks the complete lists entry by entry and recomputes the extension tables. This last step is essential.

## 5. Alternative with fixed arrays saved

The actual production run separated the two passes, allowing concurrent generation and completion. This version needs about 32 GB of scratch space. The second pass reads the fixed arrays back and checks their digests. These commands use normal local imports of adjacent files.

~~~sh
python -B blocks.py ./check.so fixed --jobs 8
python -B pair.py ./check.so fixed joined --span 3 --jobs 8
python -B readback.py fixed joined
python -I -B manifest.py --make fixed joined my-batches.jsonl.xz
~~~

The last command constructs the portable record of counters and digests. Ignore the compression choices when comparing records. The check is on the decompressed data. Running `python -I -B manifest.py` with no arguments summarizes the published record without doing an enumeration. The original arrays, executable libraries and private checkpoints are unnecessary for a fresh check.
