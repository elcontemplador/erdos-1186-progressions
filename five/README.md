# Replaying the five-term calculation

[Proof at width 186](FIVE.md) · [Longer windows and stronger bound](long/README.md) · [Top-level record](../RESEARCH.md)

For a two-colouring of 186 positions the smallest number of
monochromatic progressions of five terms is **eight**. This stays
true if the progression step is limited to 45. We also obtain
$\delta_5>0.000055680$ in the normalization of Erdős 1186.

The calculation has two parts. Either method for the finite minimum
is sufficient, followed by either check of the weighted sum. All
Python files use only the standard library, Python 3.11 or later.
Work from this directory. No files need to be downloaded separately.

## Check the packing first

These two checks take seconds and assume the finite input of eight.

```sh
python -I -B packing.py
python -I -B audit.py
```

Each row of [plan.txt](plan.txt) contains two integer band endpoints
followed by groups of four integers $u,m,e,a$. A final upper endpoint
of zero means infinity. The first check uses a primitive for each
mark. The second enumerates phases and successive lengths directly.
Both check the claimed rational bound. The numerical optimizer which
selected the weights has no role in the proof.

## Compile once and test on small cases

Use a 64-bit target with GCC or Clang, unsigned 128-bit integers and
the usual popcount and count-trailing-zeros builtins. Compile
**only** `library.c`. The other C files are included by it.

For Linux or macOS with a local compiler, a suitable command is

```sh
cc -std=c11 -O3 -march=native -fPIC -shared library.c -o search.so
```

On Windows with Zig 0.14.1 on an x86-64 CPU supporting BMI2 and POPCNT
we used

```powershell
zig cc -target x86_64-windows-gnu -shared -O3 -std=c11 -Wall -Wextra -Werror -mbmi2 -mpopcnt -o search.dll library.c
```

On a CPU without these instructions, omit `-mbmi2 -mpopcnt`.
A portable filter replaces the parallel bit extraction. This can
be much slower. Build on the machine that will run the search.

```sh
python -I -B controls.py
```

The controls compare masks for 7,097 inputs per method, 112,499
representatives and 379,520 completions on short instances. They
also recover the witness twice for each step cutoff, and reject
thirteen mutations of the packing with each checker.

## Full enumeration

For one verification use

```sh
python -I -B verify.py middle --jobs 4
```

This is a substantial computation. It constructs 93-term classes
from their centres. The alternative `prefix` invocation generates
89-letter prefixes, then extends at one end. For the most thorough
test, run the following command **instead of** the previous one.
It repeats both searches from scratch and compares the two sorted
censuses in memory. Allow at least 1 GiB of spare memory for four
workers in this mode. The shared library is loaded from this
directory unless `--library PATH` is supplied. The number of
worker threads is adjustable.

```sh
python -I -B verify.py both --jobs 4
```

Each method counts the classes and the completions at step cutoffs
45 and 44. The latter is a positive control for the cases with at
most two internal hits on the fixed parity. There are exactly 240
such completions. Their sorted binary strings, concatenated with no
separators and encoded as ASCII after fixing the final even bit
to zero, have SHA-256

```text
fa924764b92ac12605959afffbc898efc586e3d1c4b6f35588fee137635685f5
```

For the fixed classes let $A$ be the 93-bit word with the first site
in the low bit and the last site fixed to zero. In `both` mode the
14,480,106 rows are compared after sorting the integers $A+2^{120}q$.
Encoding each as sixteen little-endian bytes and concatenating gives
SHA-256

```text
59d268d74b5c41773a27ddbd44ec3de7694b54cc5a462b1b94e446721f512e2f
```

The hashes are for diagnosis. The program performs the searches,
compares all class records byte by byte in `both` mode, and checks
the absence of completions at cutoff 45 directly. No checkpoint,
cached list or precomputed classification is an input.

## Optional search for weights

To rerun the numerical search use NumPy and SciPy. We used NumPy
2.5.5 and SciPy 1.18.1 with HiGHS. Allow several minutes and a few
gigabytes of free memory. Choose a new filename.

```sh
python -I -B search/propose.py candidate.txt
```

[The search](search/propose.py) solves one linear program per band.
The solver's objective is an estimate. Different solver versions
can return different tables. The verification commands above read
the supplied `plan.txt` and test the exact bound recorded here.
Reproducing the numerical optimization is optional.
