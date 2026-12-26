"""Rule out a pair cover in the small-support lemma. Python 3.11+, no packages.

An edge is one of the subsets of {0,...,n-1} with size 2, 3 or 4.
Vertex labels increase with the index. Masks for vertex sets, pairs
and lists of available edges live in three different index spaces.
"""

from functools import lru_cache
from itertools import combinations

EXPECTED = {5: 14, 6: 33, 7: 103, 8: 677, 9: 5288, 10: 47505, 11: 525947}


def mask(values):
    return sum(1 << j for j in values)


def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m -= b


def dominates(a, b):
    # Can match every vertex of b to a distinct vertex of a at
    # least as large. Only called for distinct edges.
    return len(a) >= len(b) and all(i >= j for i, j in zip(reversed(a), reversed(b)))


def build(n):
    edges = [e for k in (2, 3, 4) for e in combinations(range(n), k)]
    pairs = list(combinations(range(n), 2))
    index = {p: j for j, p in enumerate(pairs)}
    covers = [mask(index[p] for p in combinations(e, 2)) for e in edges]
    extensions = [0] * len(pairs)
    for i, c in enumerate(covers):
        for j in bits(c):
            extensions[j] |= 1 << i
    conflict = [0] * len(edges)
    for i, e in enumerate(edges):
        for j in range(i):
            f = edges[j]
            if dominates(e, f) or dominates(f, e):
                conflict[i] |= 1 << j
                conflict[j] |= 1 << i
    return edges, covers, extensions, conflict


def add_row(basis, row):
    # Gaussian elimination over F_2. The basis has n+1 slots.
    # A new pivot is legal only if at least four slots will stay empty.
    while row:
        p = row.bit_length() - 1
        if basis[p]:
            row ^= basis[p]
        else:
            if basis.count(0) <= 4:
                return None
            return basis[:p] + (row,) + basis[p + 1 :]
    return basis


def search(n):
    edges, covers, ext, conflict = build(n)
    vertices = list(map(mask, edges))
    # containing[u] records every edge whose vertex mask includes u.
    containing = [0] * (1 << n)
    for i, m in enumerate(vertices):
        u = m
        while u:
            containing[u] |= 1 << i
            u = (u - 1) & m

    @lru_cache(None)
    def cancel(i, j):
        # Edges A and B have been chosen. Forbid C if any one of
        # A, B and C contains the symmetric difference of the other two.
        a, b = vertices[i], vertices[j]
        forbid = containing[a ^ b]
        # A xor C is contained in B iff A minus B is contained in C
        # and C is contained in A union B. Exchange A and B too.
        for k in bits(containing[a & ~b] | containing[b & ~a]):
            if vertices[k] & ~(a | b) == 0:
                forbid |= 1 << k
        return forbid

    calls = 0

    def branch(need, pool, path, basis):
        nonlocal calls
        calls += 1
        if not need:
            raise ArithmeticError(("surviving cover", n, [edges[i] for i in path]))
        # Branch on the uncovered pair with the fewest options.
        size = len(edges) + 1
        for p in bits(need):
            test = ext[p] & pool
            k = test.bit_count()
            if k == 0:
                return
            if k < size:
                size = k
                options = test
        for i in bits(options):
            # In this branch i is the first chosen option for the pair.
            pool &= ~(1 << i)
            new = add_row(basis, vertices[i] | (1 << n))
            if new is None:
                continue
            keep = pool & ~conflict[i]
            for j in path:
                keep &= ~cancel(i, j)
            branch(need & ~covers[i], keep, path + [i], new)

    branch((1 << len(ext)) - 1, (1 << len(edges)) - 1, [], (0,) * (n + 1))
    cancel.cache_clear()
    return calls


if __name__ == "__main__":
    for n in range(5, 12):
        count = search(n)
        if count != EXPECTED[n]:
            raise ArithmeticError((n, count))
        print(n, "vertices,", count, "calls, no cover")
