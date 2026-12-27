"""Optional local checkpoints. The default proof run uses no stored data.
Use only your own directory. A digest detects accidental changes but does
not certify that a stored enumeration was ever performed.
"""

from pathlib import Path
from hashlib import sha256
from struct import pack, unpack_from
from tempfile import NamedTemporaryFile
import ctypes
import sys

U = ctypes.c_uint64


class Store:
    def __init__(self, path, library):
        h = sha256(Path(library).read_bytes())
        h.update(sys.byteorder.encode())
        for source in sorted(Path(__file__).resolve().parent.glob("*.py")):
            h.update(source.name.encode())
            h.update(source.read_bytes())
        self.base = Path(path) / h.hexdigest()
        self.base.mkdir(exist_ok=True, parents=True)

    def get(self, name):
        f = self.base / name
        if not f.exists():
            return None
        data = bytearray(f.read_bytes())
        d = sha256(name.encode())
        if len(data) < 32:
            raise ValueError(("short checkpoint", f))
        d.update(memoryview(data)[32:])
        if d.digest() != data[:32]:
            raise ValueError(("damaged checkpoint", f))
        return memoryview(data)[32:]

    def put(self, name, *chunks):
        d = sha256(name.encode())
        for p in chunks:
            d.update(p)
        with NamedTemporaryFile(dir=self.base, delete=False) as f:
            f.write(d.digest())
            for p in chunks:
                f.write(p)
        Path(f.name).replace(self.base / name)


def rows(store, name, compute):
    if store is None:
        return compute()
    data = store.get(name)
    if data is None:
        raw, n, visits = compute()
        store.put(name, pack("<Q", visits), memoryview(raw).cast("B")[: 16 * n])
        return raw, n, visits
    if len(data) < 8 or len(data) % 16 != 8:
        raise ValueError("fixed checkpoint shape")
    n = (len(data) - 8) // 16
    return (U * (2 * n)).from_buffer(data, 8), n, unpack_from("<Q", data)[0]


def save(store, name, jobs, counts, words):
    parts = []
    for job in jobs:
        parts.append(pack("<24Q", *(x for row in counts[job] for x in row)))
        parts.extend(words[job])
    store.put(name, *parts)


def fetch(store, name, jobs):
    if store is None:
        return None
    data = store.get(name)
    if data is None:
        return None
    ptr = 0
    counts = {}
    words = {}
    for job in jobs:
        vector = unpack_from("<24Q", data, ptr)
        ptr += 192
        counts[job] = [list(vector[i : i + 8]) for i in range(0, 24, 8)]
        length = job[0]
        end = ptr + length * sum(counts[job][2])
        if end > len(data):
            raise ValueError("short completion checkpoint")
        words[job] = [bytes(data[i : i + length]) for i in range(ptr, end, length)]
        ptr = end
    if len(data) != ptr:
        raise ValueError("checkpoint tail")
    return counts, words
