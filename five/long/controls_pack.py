"""Small independent window counts, direct positions and negative controls."""

from fractions import Fraction
import random
import packing as p
import audit_pack as a


def need(ok):
    if not ok:
        raise ArithmeticError("control failed")


def windows(rng):
    # List the admissible starts by residue, without grouping into cycles.
    tested = 0
    for _ in range(75):
        n = rng.choice([186, 187, 188, 190, 192, 194])
        u = rng.choice([1, 2, 3, 7, 18, 23])
        e = rng.randint(1, 11)
        m = rng.randint(1, (n - 4) // e)
        if _ % 10 == 0:
            m, e = n - 4, 1
        x = u * rng.randint(n - 2, 3 * n)
        y = x + rng.randint(1, 50)
        gain = Fraction(0)
        for L in range(x, y):
            starts = [
                t
                for t in range(L - u * (n - 1))
                if ((t // u) % (n - 4)) % e == 0 and (t // u) % (n - 4) < m * e
            ]
            need(len(starts) == a.starts(L, u, n, m, e))
            gain += Fraction(len(starts), (L - 1) * L * (L + 1))
            tested += 1
        v = p.window(x, y, u, n, m, e)
        need(v <= gain * p.S <= v + 4 * m * (2 + y // ((n - 4) * u)))
        overlap = a.ring(n, m, e)
        for d in range(1, 46):
            need(overlap[d - 1] == min(m, (n - 4 * d + e - 1) // e))
    print("Direct periodic counts", tested)


def positions(rng):
    # Enumerate all tests covered by the batch and compare the full interval.
    checked = 0
    for k in p.KINDS:
        n, _, _ = p.KINDS[k]
        for u in (1, 2, 3, 11):
            z = rng.randint(1, 100)
            for d in range(1, 46):
                found = []
                for b in range(z, z + u):
                    for i in range(n - 4 * d):
                        found.append(b + i * u)
                need(sorted(found) == list(range(z, z + u * (n - 4 * d))))
                checked += len(found)
    print("Batched incidences", checked)


def reject(call):
    try:
        call()
    except (ValueError, ArithmeticError):
        return
    raise ArithmeticError("bad row accepted")


def faults():
    W = p.W
    # Local controls test the inequalities directly, independent of the
    # final numerical threshold. Adjacent intervals just touch at step 1.
    for offset in (182, 181):
        rows = [(1, "186", 0, W), (1, "186", offset, W)]
        data = [a.term(f"1 186 {z} {W}") for _, _, z, _ in rows]
        for check in (lambda: p.position(368, 369, rows), lambda: a.batches(368, 369, data)):
            if offset == 182:
                need(check() > 0)
            else:
                reject(check)
    for k in ("192B", "188B"):
        # Half or two thirds would meet the charge at step 44.
        r = [(1, k, 0, W)]
        reject(lambda: p.position(192, 193, r))
        reject(lambda: a.batches(192, 193, [a.term(f"1 {k} 0 {W}")]))
    r = [(1, "188", 184, 1, W), (1, "188", 1, 1, 1)]
    reject(lambda: p.periodic(188, 189, r))
    reject(lambda: a.periodic(188, 189, [a.term(f"1 188 {m} {e} {w}") for _, _, m, e, w in r], 100))
    for bad in ("47 188 0 1", "1 188 0 -2", "1 195 0 42"):
        reject(lambda: list(p.bands(["P 10000 10001", bad])))
        reject(lambda: a.term(bad))
    print(
        "Touching positions accepted. Overlaps, bonuses at full weight,",
        "overload by one unit and malformed rows rejected.",
    )


if __name__ == "__main__":
    rng = random.Random(4792)
    positions(rng)
    windows(rng)
    faults()
