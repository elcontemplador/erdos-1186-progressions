"""Verify the finite matrix estimate by rounded factors and integer dominance."""

from exact import W, P, require, np
from fractions import Fraction


def assemble(N, A, D, M):
    require(M % (2 * len(D)) == 0 and 64 <= M <= 6400, "grid")
    q = 30000 * M
    require(q * q % W == 0, "diagonal units")
    half = M // 2
    # Only first block row is needed by reflection.
    u = np.arange(1, M, 2, dtype=np.int64)[:, None]
    v = np.arange(1, 2 * M, 2, dtype=np.int64)[None, :]
    lo = np.minimum(u, v)
    gap = np.abs(u - v) // 2
    diagonal = D[np.arange(half) * len(D) // half] * (q * q // W)
    diag = np.diag_indices(half)
    for h in (1, 2, 3):
        data = np.zeros(gap.shape, dtype=np.int64)
        a = M * h
        scale, rem = divmod(q * q, 2 * P * a * a)
        require(not rem, "noninteger scaling")
        j, r = np.divmod(np.minimum(3 * N * gap, N * a), a)
        for i in range(4 - h):
            good = (h * lo >= 2 * i * gap) & (h * lo + 2 * (3 - i) * gap <= 2 * a)
            row = 1 if h == 2 else 2 if h == 3 or i == 1 else 0
            c = A[row]
            weight = (a - r) * c[j] + r * c[np.minimum(j + 1, N)]
            data += scale * good * weight
        if h == 1:
            total = data.copy()
        else:
            total += data
            data[diag] += diagonal
            yield h, data
    total[diag] += diagonal
    yield 0, total


def test(block, q):
    require(np.array_equal(block, block.T), "asymmetry")
    m = len(block)
    # Treat a rounded Cholesky factor solely as a proposal.
    work = block.astype(float)
    work[np.diag_indices(m)] -= q * q // 1000000
    witness = np.rint(np.linalg.cholesky(work))
    require(np.isfinite(witness).all() and np.abs(witness).max() <= 30000000, "large proposal")
    L = witness.astype(np.int64)
    require(m * 30000000**2 + int(np.abs(block).max()) < 2**62, "dot product range")
    residual = block - L @ L.T
    margins = [2 * int(z[i]) - sum(abs(int(v)) for v in z) for i, z in enumerate(residual)]
    require(min(margins) > 0, "no diagonal dominance")
    return min(margins)


def check(N, A, D, M):
    worst = 10**100
    for channel, B in assemble(N, A, D, M):
        k = M // 2
        for sign in (-1, 1):
            b = B[:, :k] + sign * B[:, : k - 1 : -1]
            val = test(b, 30000 * M)
            print(channel, sign, val, flush=True)
            worst = min(val, worst)
    print("minimum", worst)
    return Fraction(sum(map(int, D)), W * len(D))
