"""Both cases for the 196-site list at cost at most 17. See SEVENTEEN.md."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import ctypes as C
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_plus as cp
import check_rim
import fifteen
import near
import outer
from fifteen import U, blocks, need, PARTS
from near import rb

COUNT = 2 * PARTS
HERE = Path(__file__).resolve().parent


def end_lib(path):
    lib = cp.methods(path)
    lib.sixteen.argtypes = lib.fifteen.argtypes
    lib.sixteen.restype = U
    lib.extract15.argtypes = [cp.P, U, cp.P, U, cp.P]
    lib.extract15.restype = U
    return lib


def end_search(lib, data, n, span, special):
    cap = 65536
    while True:
        stats = (U * 48)()
        dest = (U * (5 * cap))()
        k = lib.sixteen(data, n, dest, cap, stats, span, int(special))
        if k != blocks.LIMIT:
            break
        cap *= 2
        need(cap <= 1 << 26, "increase maximum output size")
    need(k <= cap and k == sum(stats[2::3]), "end records", k)
    return k, dest, stats[:]


def compact(lib, data, n, dest, k):
    hist = (U * 17)()
    m = lib.extract15(data, n, dest, k, hist)
    need(m <= k and sum(hist) == k and m + hist[16] == k, "record check", k)
    return hist[:], sha256(memoryview(dest).cast("B")[:40*m]).hexdigest()


def end_batch(j, lib, generate, extend, opt):
    fixed, buf = fifteen.base_inputs(lib, generate, j, opt.fixed)
    n = sum(fixed["hist"])
    need(buf.nbytes == 16*n and sha256(buf).hexdigest() == fixed["digest"], "fixed", j)
    data = (U * (2*n)).from_buffer(buf)
    k, dest, stats = end_search(lib, data, n, opt.span, j >= PARTS)
    raw = memoryview(dest).cast("B")[:40*k]
    digest = sha256(raw).hexdigest()
    found = near.collect(extend, raw.tobytes(), 196, 17)
    # This operation overwrites the initial segment of the output array.
    hist, short = compact(lib, data, n, dest, k)
    desc = dict(source=fixed["digest"], j=j, span=opt.span, stats=stats, digest=digest)
    fifteen.validate(fixed, desc, j)
    return dict(fixed=fixed["digest"], stats=stats, answers=digest,
                short=short, hist=hist), found


def rim_mix(lib, data, n, span):
    cap = 1024
    while True:
        out = (U * (5 * cap))()
        stats = (U * 54)()
        k = lib.inward(data, n, out, cap, stats, span, 17)
        if k != outer.LIMIT:
            break
        cap *= 2
        need(cap <= 1 << 24, "increase output size")
    need(k <= cap and k == sum(stats[2::3]) and 2*n == sum(stats[::3]), "inside", k)
    return k, out, stats[:]


def lifts(data, n, out, k):
    for i in range(k):
        w, x, idx, width, f, q, m, cost = outer.b.decode(out[5*i:5*i+5])
        need(idx < n and width == 192, "index")
        v, hits = outer.unpack(data[2*idx], data[2*idx+1])
        need(hits == q and w == (v >> 1) & ((1 << 96) - 1), "parity")
        word = outer.b.join(192, f, w, x)
        a, b, odd, _ = rb.recount(word)
        need((b if f else a) == q and odd == m and cost == a+b+m
             and cost <= 17 and 2*q+m <= 17, "expense")
        for s in check_rim.lift(word, f, v):
            if sum(rb.recount(s)[:3]) <= 17:
                yield s


def rim_batch(j, lib, opt):
    if opt.seeds:
        ref = blocks.get_json(opt.rim_run/f"{j:04}.json")
        need(ref["heads"] == outer.heads(j) and ref["base"] == list(outer.BASE),
             "rim inputs")
        fp = (opt.seeds/f"{j:04}.bin").open("rb")
    else:
        fp = None
    outputs = sha256()
    fixed = sha256()
    found = []
    sizes = []
    stats = [0]*54
    try:
        for i, head in enumerate(outer.heads(j)):
            if fp is not None:
                n = ref["sizes"][i]
                chunk = fp.read(16*n)
                need(len(chunk) == 16*n, "short input", j, i)
                data = (U * (2*n)).from_buffer_copy(chunk)
            else:
                n, data, _ = outer.inputs(lib, head)
            sizes.append(n)
            fixed.update(memoryview(data).cast("B")[:16*n])
            if not n:
                continue
            k, out, more = rim_mix(lib, data, n, opt.span)
            outputs.update(memoryview(out).cast("B")[:40*k])
            stats = [a+b for a,b in zip(stats, more)]
            found.extend(lifts(data, n, out, k))
        if fp is not None:
            need(not fp.read(1) and fixed.hexdigest() == ref["digests"][0],
                 "wrong parity array", j)
    finally:
        if fp is not None:
            fp.close()
    return dict(fixed=fixed.hexdigest(), sizes=sizes, stats=stats,
                answers=outputs.hexdigest()), found


def check_batch(doc, j, mode, span, build):
    need(doc["j"] == j and doc["mode"] == mode and doc["span"] == span and
         doc["build"] == build, "wrong task", j)
    s = doc["stats"]
    need(len(s) == (54 if mode == "rim" else 48) and
         all(type(x) is int and x >= 0 for x in s) and
         all(a <= b for a,b in zip(s[::3], s[1::3])), "work totals")
    if mode == "rim":
        need(len(doc["sizes"]) == outer.EACH and
             sum(s[::3]) == 2*sum(doc["sizes"]), "rim sizes")
    else:
        need(len(doc["hist"]) == 17 and sum(doc["hist"]) == sum(s[2::3]),
             "end totals")
    need(doc["n"] <= doc["raw"] <= (4 if mode == "rim" else 80)*sum(s[2::3]),
         "extensions")
    need(all(len(doc[v]) == 64 for v in ("fixed", "answers", "words")), "digests")


def read(folder, j, mode, span, build):
    path = folder/f"{j:04}.json"
    doc = blocks.get_json(path)
    check_batch(doc, j, mode, span, build)
    raw = path.with_suffix(".bin").read_bytes()
    need(len(raw) == 25*doc["n"] and sha256(raw).hexdigest() == doc["words"],
         "word file", j)
    return doc, raw


def execute(opt, build, j, lib, generate, extend):
    path = opt.folder/f"{j:04}.json"
    if opt.check or path.exists():
        doc, _ = read(opt.folder, j, opt.mode, opt.span, build)
    else:
        start = time.perf_counter()
        if opt.mode == "rim":
            doc, strings = rim_batch(j, lib, opt)
        else:
            doc, strings = end_batch(j, lib, generate, extend, opt)
        vals = sorted({int(s,2) for s in strings})
        raw = b"".join(w.to_bytes(25,"big") for w in vals)
        with tempfile.NamedTemporaryFile(dir=opt.folder,delete=False) as fp:
            need(fp.write(raw) == len(raw), "write")
        Path(fp.name).replace(path.with_suffix(".bin"))
        doc.update(j=j, mode=opt.mode, span=opt.span, build=build,
                   n=len(vals), raw=len(strings), words=sha256(raw).hexdigest(),
                   seconds=time.perf_counter()-start)
        check_batch(doc, j, opt.mode, opt.span, build)
        blocks.put_json(path,doc)
    if opt.lower:
        old, _ = fifteen.read(opt.lower, j)
        need(old["fixed"]["digest"] == doc["fixed"] and
             old["joined"]["span"] == doc["span"] and
             old["joined"]["digest"] == doc["short"], "different low outputs", j)
    if opt.rim_run:
        old = blocks.get_json(opt.rim_run/f"{j:04}.json")
        need(old["digests"][0] == doc["fixed"] and old["sizes"] == doc["sizes"],
             "different rim inputs", j)
    return doc


def build_id(mode, library, extension=None):
    if mode == "end":
        code = fifteen.build_id(library)
        code += [blocks.binary_digest(extension), blocks.binary_digest(HERE/"sixteen.c")]
    else:
        code = outer.build_id(library)
    return code + [blocks.binary_digest(HERE/p) for p in
                   ("width196.py","near.py","descend.py","extend.c")]


def driver(opt):
    need(0 <= opt.start < opt.end <= COUNT and 1 <= opt.jobs <= 64
         and sys.byteorder == "little" and 1 <= opt.span <= 96, "arguments")
    dirs = (opt.fixed,opt.lower,opt.seeds,opt.rim_run)
    need(all(v is None or v.resolve() != opt.folder.resolve() for v in dirs),
         "choose distinct directories")
    if opt.mode == "end":
        need(opt.extension and not opt.seeds and not opt.rim_run, "end inputs")
        lib = end_lib(opt.library)
        ext = near.library(opt.extension)
        gen = fifteen.cover_fn(opt.library)
    else:
        need(not any((opt.extension,opt.fixed,opt.lower)) and
             (not opt.seeds or opt.rim_run), "rim inputs")
        lib = outer.library(opt.library)
        ext = gen = None
    build = build_id(opt.mode, opt.library, opt.extension)
    if not opt.check:
        opt.folder.mkdir(parents=True,exist_ok=True)
    jobs = list(range(opt.start,opt.end))
    if opt.fixed and not opt.check:
        jobs.sort(key=lambda i: (opt.fixed/f"{i:04}.bin").stat().st_size if i<PARTS else -1)
    if opt.seeds and not opt.check:
        jobs.sort(key=lambda i: (opt.seeds/f"{i:04}.bin").stat().st_size)
    seen = set()
    seconds = kept = inputs = outputs = 0
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=64) as pool:
        running = {}
        while jobs or running:
            lab = opt.jobs
            if opt.jobs_file and opt.jobs_file.exists():
                lab = int(opt.jobs_file.read_text(encoding="ascii").strip())
                need(1 <= lab <= 64, "worker setting")
            while jobs and len(running)<lab:
                j = jobs.pop()
                f = pool.submit(execute,opt,build,j,lib,gen,ext)
                running[f] = j
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            for f in finished:
                h = running.pop(f)
                doc = f.result()
                need(h == doc["j"] and h not in seen, "wrong batch")
                seen.add(h)
                inputs += sum(doc["stats"][::3])
                outputs += sum(doc["stats"][2::3])
                kept += doc["n"]
                seconds += doc["seconds"]
                if len(seen)%64 == 0 or len(seen) == opt.end-opt.start:
                    print("batches",len(seen),"placements",inputs,"inner",outputs,
                          "stored",kept,"seconds summed",round(seconds,2),
                          "wall",round(time.perf_counter()-start,1),flush=True)
    need(seen == set(range(opt.start, opt.end)), "coverage")
    print("All batches of this case." if len(seen) == COUNT else "Subset only.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("end","rim"))
    p.add_argument("library",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--extension",type=Path)
    p.add_argument("--fixed",type=Path)
    p.add_argument("--lower",type=Path)
    p.add_argument("--seeds",type=Path)
    p.add_argument("--rim-run",type=Path)
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--end",type=int,default=COUNT)
    p.add_argument("--span",type=int,default=4)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--jobs-file",type=Path)
    p.add_argument("--check",action="store_true")
    driver(p.parse_args())
