"""Reproduce the fixed-length bound from two JSON files using Python and NumPy."""

import os

for name in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[name] = "1"

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact import F, model, require
from chains import evaluate
from matrix import check
from error import error

ROOT = Path(__file__).resolve().parent
U, V, T, b, parts = 4, 4, 4096, 700, 2
M = 5760


def report(label, v):
    # All decimal diagnostics are rounded down here. Assertions are exact.
    print(label, 10**15 * v.numerator // v.denominator, "/ 10^15 (floor)", flush=True)


def main():
    N, A, D = model(ROOT / "weights.json")
    require(N == 32 and len(D) == 12, "unexpected size")
    gross = evaluate(A, U, V, T, b, parts, ROOT / "transfers.json")
    report("Gross", gross)
    require(gross > F("0.00623528"), "chain target")
    e = error(N, A, M)
    print("Error bound", e, flush=True)
    penalty = check(N, A, D, M)
    print("Mean penalty", penalty, flush=True)
    require(penalty == F(188723, 120000000) < F("0.001572692"), "mean penalty")
    require(e == F(767623829, 2985984000000) < F("0.000257076"), "approximation error")
    result = gross - (penalty + e) / 4
    report("Lower bound", result)
    require(result > F("0.0057778") > F(1, 174), "target")
    require(10**15 * result // 1 == 5777842920327, "published floor")
    print("PASS")


if __name__ == "__main__":
    main()
