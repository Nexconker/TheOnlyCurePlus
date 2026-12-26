"""3.6.0: recomprime los PNG sin perder un solo pixel (paleta exacta si hay 256 colores o menos). png_pack.py CARPETA..."""
import os, sys, io
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
def one(f):
    n = os.path.getsize(f); im = Image.open(f); im.load(); a = np.array(im.convert("RGBA")); best = open(f, "rb").read()
    def tryit(x):
        nonlocal best
        b = io.BytesIO(); x.save(b, "PNG", optimize=True); b = b.getvalue()
        if len(b) < len(best) and np.array_equal(np.array(Image.open(io.BytesIO(b)).convert("RGBA")), a): best = b
    tryit(im if im.mode == "P" else Image.fromarray(a, "RGBA"))
    if (a[..., 3] == 255).all(): tryit(Image.fromarray(a[..., :3], "RGB"))
    u, ix = np.unique(a.reshape(-1, 4), axis=0, return_inverse=True)
    if im.mode != "P" and len(u) <= 256:
        p = Image.fromarray(ix.reshape(a.shape[:2]).astype(np.uint8), "P"); p.putpalette(u[:, :3].astype(np.uint8).tobytes()); b = io.BytesIO(); k = {} if (u[:, 3] == 255).all() else {"transparency": bytes(u[:, 3].tolist())}
        p.save(b, "PNG", optimize=True, **k); b = b.getvalue()
        if len(b) < len(best) and np.array_equal(np.array(Image.open(io.BytesIO(b)).convert("RGBA")), a): best = b
    if len(best) < n: open(f, "wb").write(best)
    return n, len(best)
if __name__ == "__main__":
    L = [os.path.join(r, f) for d in sys.argv[1:] for r, _, fs in os.walk(d) for f in fs if f.lower().endswith(".png")]
    with ProcessPoolExecutor(10) as ex: R = list(ex.map(one, L, chunksize=16))
    print("%d png: %.1f -> %.1f MB" % (len(L), sum(a for a, _ in R) / 1e6, sum(b for _, b in R) / 1e6))
