"""Optional numerical search. The proof checkers do not import this module.

The first 30 coordinates consist of three blocks of 10 statistics.
Each block has eight relative sign patterns followed by two extra
pair statistics for exploratory variants. The supplied proof sets the
two extra coefficients to zero and uses equal middle and outer prices.
"""

import ctypes as C
from fractions import Fraction as F
import itertools, json
from pathlib import Path
import sys
from time import perf_counter as clock
import highspy as hi
import numpy as np

HERE = Path(__file__).resolve().parent
sweep = C.CDLL(str(HERE / "oracle.dll")).sweep
sweep.argtypes = [C.c_void_p, C.c_int] + [C.c_void_p] * 4
sweep.restype = C.c_int


def price(lengths, weights, take):
    lengths = np.ascontiguousarray(lengths, dtype=np.int32)
    weights = np.ascontiguousarray(weights, dtype=np.float64)
    size = len(lengths)
    assert weights.shape == (size, 214)
    out = np.zeros((size, 214), dtype=np.int32)
    cost = np.zeros(size)
    result = sweep(take.ctypes.data, size, *[a.ctypes.data for a in [lengths, weights, out, cost]])
    if result:
        raise ArithmeticError(result)
    return cost, out


def mesh(x, N):
    x = np.asarray(x)
    return np.maximum(0.0, 1 - np.abs(x[..., None] * (3 * N) - np.arange(N + 1)))


def eigcuts(x, mat):
    out = []
    loss = 0.0
    for block in mat:
        eig, val = np.linalg.eigh(block @ x)
        loss = min(loss, eig[0])
        for j in range(min(7, len(eig))):
            if eig[j] > -1e-8:
                break
            v = val[:, j]
            out.append((v[:, None] * v[None, :]).ravel() @ block.reshape(-1, len(x)))
    return np.array(out), loss


TYPES = np.zeros((10, 6))
for code in range(8):
    a, b, c = [1 - 2 * ((code >> i) & 1) for i in [2, 1, 0]]
    TYPES[code, :4] = [-(a * b + c), -(a * c + b), -b * c, -a]
TYPES[8, 4] = TYPES[9, 5] = -1


def design(t, N):
    h = np.array((1.0, 2.0, 4.0))
    return np.einsum("ahj,ik->ahikj", mesh(t[:, None] * h, N), TYPES).reshape(len(t), 30, -1)


def forms(M, N, D, shift=0.5):
    u = (np.arange(M) + shift) / M
    a = np.minimum(u[None, :], u[:, None])
    b = a.T + np.abs(u[:, None] - u[None, :])
    forms = np.zeros((3, M, M, 6 * (N + 1) + D))
    for h in (1, 2, 3):
        t = (b - a) / h
        for i in range(4 - h):
            good = (a - i * t >= -1e-12) & (b + (3 - h - i) * t <= 1 + 1e-12)
            channel = 1 if h == 2 else 3 if h == 3 else 2 if i == 1 else 0
            sl = slice(channel * (N + 1), (channel + 1) * (N + 1))
            forms[h - 1, :, :, sl] += mesh(t, N) * good[:, :, None] / (2 * M * h)
        if h <= 2:
            i = h + 3
            forms[h - 1, :, :, i * (N + 1) : (i + 1) * (N + 1)] += (
                mesh(t, N) * (t <= 1 / 3 + 1e-12)[:, :, None] / (2 * M * h)
            )
    forms[0] += forms[1] + forms[2]
    bins = np.minimum(np.arange(M), np.arange(M)[::-1]) * 2 * D // M
    for j in range(M):
        forms[:, j, j, 6 * (N + 1) + bins[j]] = 1.0
    m = M // 2
    return np.concatenate(
        [
            forms[:, :m, :m] + forms[:, :m, : m - 1 : -1],
            forms[:, :m, :m] - forms[:, :m, : m - 1 : -1],
        ]
    )


def balanced(m):
    # reverse order of letters up to global reversal
    rep = []
    dic = {}
    for i in range(2**m):
        bits = [0] + [(i >> j) & 1 for j in range(m)]
        v = sum((bits[m - j] ^ bits[m]) << (j - 1) for j in range(1, m + 1))
        q = min(i, v)
        if q not in dic:
            dic[q] = len(dic)
        rep.append(dic[q])
    return np.array(rep)


SL = [30, 38, 54, 118, 126, 190, 198, 214]
REV = {m: balanced(m) for m in (3, 4, 6)}


class Network:
    def __init__(self, l, U=4, V=2, variant=0):
        self.l = l
        self.word = []
        self.which = []
        self.cost = []
        self.groups = {}
        self.links = []
        self.base = []
        self.Us = U
        self.Vs = V
        self.kind = []
        for i, j in itertools.product(range(U - 2), range(V)):
            h = 2**i * 3**j
            if (i or j) and l <= h * (12 if i else 3):
                continue
            k = self.groups[i, j] = len(self.groups)
            self.base.append(h)
            self.kind.append(i == 0)
            q, r = divmod(l, h)
            for x, y in [(q, h - r), (q + 1, r)]:
                if y == 0:
                    continue
                self.word.append(x)
                self.which.append(k)
                self.cost.append(float(y))
            if i:
                self.links.append((self.groups[i - 1, j], k, 4, 2, 6))
                if not variant & 1:
                    self.links.append((self.groups[i - 1, j], k, 3, 0, 3))
            if j and (not i or not variant & 2):
                self.links.append((self.groups[i, j - 1], k, 5, 0, 3))
                self.links.append((self.groups[i, j - 1], k, 6, 1, 4))
        self.base = np.array(self.base)
        self.kind = np.array(self.kind, dtype=bool)
        self.J = len(self.groups)
        self.which = np.array(self.which)
        self.word = np.array(self.word)
        self.cost = np.array(self.cost)
        n = len(self.cost)
        self.slot = np.zeros(self.J, dtype=np.int32)
        m = 0
        self.maps = []
        self.rowvars = [[] for _ in self.base]
        for x, y, ix, iy, span in self.links:
            canon = REV[span]
            dim = canon.max() + 1
            self.slot[x] |= 1 << ix
            self.slot[y] |= 1 << iy
            for j, k, sg in [(x, ix, 1), (y, iy, -1)]:
                item = (j, slice(SL[k], SL[k + 1]), m + canon, sg)
                self.maps.append(item)
                self.rowvars[j].append(item)
            m += dim
        self.m = m
        self.take = self.slot[self.which]
        self.z = np.zeros(m)
        self.known = set()
        self.V = []
        self.patterns = None
        if not m:
            return
        a = self.lp = hi.Highs()
        for par, val in [
            ("output_flag", False),
            ("threads", 1),
            ("presolve", "off"),
            ("solver", "simplex"),
            ("simplex_strategy", 1),
            ("dual_feasibility_tolerance", 1e-8),
            ("primal_feasibility_tolerance", 1e-8),
        ]:
            a.setOptionValue(par, val)
        hi0 = hi.kHighsInf
        a.addCols(
            m + n,
            np.r_[np.zeros(m), -self.cost],
            np.r_[np.full(m, -0.8), np.full(n, -hi0)],
            np.r_[np.full(m, 0.8), np.full(n, hi0)],
            0,
            [],
            [],
            [],
        )

    def score(self, data, z):
        table = np.zeros((self.J, 214))
        table[:, :30] = data
        for j, s, ind, sg in self.maps:
            table[j, s] += sg * z[ind]
        return price(self.word, table[self.which], self.take)

    def solve(self, V, limit=110):
        data = V.copy()
        data[~self.kind, :20] = 0
        if self.m == 0:
            s, a = self.score(data, self.z)
            self.chosen = self.z
            return s[0], s[0], a[0, :30], 0
        H = self.lp

        def update():
            H.run()
            if H.getModelStatus() != hi.HighsModelStatus.kOptimal:
                H.clearSolver()
                H.run()
                if H.getModelStatus() != hi.HighsModelStatus.kOptimal:
                    raise RuntimeError(H.getModelStatus())
            self.z = np.asarray(H.getSolution().col_value[: self.m])

        if self.known:
            cnt = len(self.known)
            H.changeRowsBounds(
                cnt,
                np.arange(cnt, dtype=np.int32),
                np.full(cnt, -hi.kHighsInf),
                self.patterns @ data.ravel(),
            )
            update()
        best = -1e30
        for it in range(limit):
            cost, path = self.score(data, self.z)
            val = self.cost @ cost
            if val > best:
                best = val
                self.chosen = self.z.copy()
            new = False
            for i, y in enumerate(path):
                key = (i, y.tobytes())
                if key in self.known:
                    continue
                self.known.add(key)
                new = True
                j = self.which[i]
                p = np.zeros(30 * self.J)
                p[j * 30 : (j + 1) * 30] = y[:30]
                if not self.kind[j]:
                    p[j * 30 : j * 30 + 20] = 0
                self.V.append(p)
                f = np.zeros(self.m)
                for _, sl, ind, sg in self.rowvars[j]:
                    np.add.at(f, ind, -sg * y[sl])
                ix = np.flatnonzero(f)
                H.addRow(
                    -hi.kHighsInf,
                    y[:30] @ data[j],
                    len(ix) + 1,
                    np.r_[ix, self.m + i].astype(np.int32),
                    np.r_[f[ix], 1.0],
                )
            if new:
                update()
            top = -H.getObjectiveValue()
            if top - best < 1e-7 or not new:
                break
        self.patterns = np.array(self.V)
        co = -np.array(H.getSolution().row_dual) @ self.patterns
        return best, top, co, it


def get(p):
    data = json.loads(Path(p).read_text())
    X = np.asarray(data["channels"]) / 1e4
    if len(X) == 3:
        X = np.vstack([X, X[-1], np.zeros((2, X.shape[1]))])
    return X, data["N"]


def expanded(op, z):
    result = {}
    ptr = 0
    for i, j, ix, iy, span in op.links:
        key = (int(op.base[i]), int(op.base[j] // op.base[i]), span + 1)
        result[key] = np.asarray(z)[ptr + REV[span]].tolist()
        ptr += REV[span].max() + 1
    assert ptr == len(z)
    return result


def grid(U, V, N, T, parts=2):
    H = [2**i * 3**j for i in range(U) for j in range(V)]
    knots = {F(k, 3 * N * h) for h in H for k in range(N + 1)}
    k = 3
    while k < T:
        knots.add(F(1, k))
        k += max(1, k // 24)
    knots.add(F(1, T))
    base = sorted(knots)
    return sorted(
        knots
        | {
            a + (y - a) * j / parts
            for a, y in zip(base, base[1:])
            for j in range(1, parts)
            if a >= F(1, 55)
        }
    )


def read_schedule(file):
    return {
        F(a, b): {(x, y, k): z for x, y, k, z in data}
        for a, b, data in json.loads(Path(file).read_text())
    }


def write_schedule(file, ans):
    rows = [
        [t.numerator, t.denominator, [[*k, v] for k, v in sorted(d.items())]]
        for t, d in sorted(ans.items())
        if d
    ]
    Path(file).write_text(
        "[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n"
    )


def train(path, U, V, T, b, name, parts, variant=0, limit=240, cap=470):
    X, N = get(path)
    t0 = clock()
    answers = read_schedule(name) if Path(name).exists() else {}
    pts = grid(U, V, N, T, parts)
    old = -1
    for ii, t in enumerate(reversed(pts)):
        if t in answers or t == 0 or t >= F(1, 9):
            continue
        real = 1 / t
        a = min(cap, round(real)) if real <= T else min(cap, b)
        if a < 10:
            continue
        if a != old:
            op = Network(a, U, V, variant)
            old = a
        data = design(float(t) * op.base, N) @ X.ravel() + np.tile([4.0] + [0] * 9, 3)
        sc, top, _, it = op.solve(data, limit)
        z = np.rint(op.chosen * 10000).astype(int).tolist()
        answers[t] = expanded(op, z)
        print(
            ii,
            "term",
            a,
            round(float(t), 7),
            len(z),
            round(sc, 4),
            round(top - sc, 4),
            it,
            round(clock() - t0, 2),
            flush=True,
        )
        if ii % 10 == 0:
            write_schedule(name, answers)
    write_schedule(name, answers)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise ValueError("use a new JSON path or omit it for a demo")
    if len(sys.argv) == 2:
        dest = Path(sys.argv[1])
        if dest.exists() or dest.suffix != ".json":
            raise FileExistsError(dest)
        train(HERE.parent / "weights.json", 4, 4, 4096, 700, dest, 2)
    else:
        X, N = get(HERE.parent / "weights.json")
        for l in [32, 72, 108]:
            op = Network(l, 4, 4)
            data = design(op.base / l, N) @ X.ravel() + np.tile([4.0] + [0] * 9, 3)
            costs = data.copy()
            costs[~op.kind, :20] = 0
            before = op.cost @ op.score(costs, np.zeros(op.m))[0]
            best, relax, _, it = op.solve(data, 160)
            print(l, "no transfers", before, "achieved", best, "LP", relax, "iterations", it + 1)
