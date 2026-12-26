# Reusing the numerical search

The checkers in the parent directory are independent of this code.
This directory is for experimenting with other certificates. Keep
any trial data separate from `weights.json` and `transfers.json`.

## Transfer search

For each time $t$ we train at one representative length, usually
the nearest integer to $1/t$, capped at 470. The variables are the
signed transfer prices and a lower bound for each group subword
minimum. A word gives a linear upper constraint on that lower bound.
The objective adds these lower bounds with the subword multiplicities.
We first impose few constraints, minimize by dynamic programming at
the proposed prices, and add the resulting words as constraints.
The LP value may still exceed the true optimum when we stop. The
prices themselves can always be used. The exact checker recomputes
the minima for all lengths needed at each time.

`oracle.c` is a floating-point path optimizer with a 12-sign history.
It returns counts of each sign pattern in a minimizing word. `fit.py`
adds cuts and rounds a promising set of prices to integers. It identifies
prices of reversed patterns to reduce the dimension. Small changes of
solver version or tie breaking may change the output.

## Running

The optional search was tested with NumPy 2.5.5, SciPy 1.18.1 and
highspy 1.16.1. It also needs a C compiler. From this directory use
one of the following commands. The loader expects the literal name
`oracle.dll` on both platforms.

```sh
# Linux
cc -std=c99 -O3 -shared -fPIC oracle.c -o oracle.dll
# Windows with Zig
zig cc -target x86_64-windows-gnu -shared -O3 -o oracle.dll oracle.c
```

Run `python -B fit.py` for a small demo at lengths 32, 72 and 108.
At length 32 the reference run increased the cost from about 16.102
to 22.6824 before division by the sign identity and integration.
For a fresh schedule run `python -B fit.py trial.json`. This takes
considerably longer. The output path must be new.

To inspect the trial, use a copy of the directory `four` and put
the new file in place of `transfers.json` in that copy. The primary
checker prints the gross estimate first. Its assertions target the
published numbers, including a 15-decimal diagnostic, so a different
certificate may deliberately fail that comparison.

## Searching for weights

`python -B weights.py trial-weights.json 1` runs one iteration of the
outer search from the published weights. Increase the final argument
for longer experiments and choose a new output file. Limit BLAS threads
to one if running alongside other computations. The search uses a
coarser grid, a penalty on first differences, representative lengths
and a smaller set of relative steps than the final proof. It adds
linear inequalities from negative eigenvectors and the inner LP duals.
The stored objective is a heuristic score.

The continuous parameter vector has six rows followed by the diagonal.
The first two rows control the adjacent outer pairs and the distance-two
pairs. The next two distinguish the middle and end-to-end products.
They agree in the proof. The final two rows allow extra pair terms in
exploratory variants and are fixed at zero here. Round the three
matchings to multiples of $10^{-4}$ and restore the triangle and
sum conditions in Section 1 of [the proof](../FOUR.md) at every knot.
Round and adjust the diagonal in multiples of $10^{-7}$, checking
the six folded matrices on the fine grid. These manual choices and
the warm start affect the search. Reproducing the proof only requires
the selected rational witnesses and the two exact verifiers.
