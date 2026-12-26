"""Exact knot and interpolation data shared by the primary verifier."""

from fractions import Fraction as F  # noqa: F401 - re-exported
import json
from pathlib import Path
import numpy as np


P = 10_000
W = 10**7


# Bits are ordered from the newest sign towards the left.
# Code 000 is monochromatic. Each line contains the coefficients of -Q.
def price_row(mask):
    a, b, c = (1 - 2 * ((mask >> j) & 1) for j in range(3))
    return [-(a + b * c), -(b + a * c), -(c + a * b)]


MAP = np.array([price_row(i) for i in range(8)], dtype=np.int64)


def require(cond, m):
    if not cond:
        raise ValueError(m)


def model(p):
    data = json.loads(Path(p).read_text(encoding="utf-8"))
    require(set(data) == {"N", "channels", "diagonal"}, "unexpected field")
    N = data["N"]
    raw = data["channels"]
    d = data["diagonal"]
    require(type(N) == int and 1 <= N <= 128, "knot count")
    require(len(raw) == 3 and all(len(row) == N + 1 for row in raw) and 1 <= len(d) <= 64, "shapes")
    require(all(type(v) == int and 0 <= v <= P for row in raw for v in row), "weight")
    require(all(type(v) == int and 0 <= v <= W // 8 for v in d), "penalty")
    A = np.array(raw, dtype=np.int64)
    D = np.array(d, dtype=np.int64)
    costs = MAP @ A
    costs[0] += 4 * P
    require(costs.min() >= 0, "a knot has negative residual price")
    return N, A, D


def integral(x, y, u, v, a, b):
    """Integrate the product of the affine functions taking values u,v and a,b."""
    return (y - x) * (u * (2 * a + b) + v * (a + 2 * b)) / 6
