"""3.6.0: comprime los .X (modelos y animaciones) al formato oficial comprimido de DirectX ("xof 0303tzip0032", bloques MSZIP), que lee la propia
libreria del juego (Assimp). Sin perdida: dentro va el mismo texto. xz_pack.py CARPETA... [--unpack]   Idempotente. Comprobar con xz/Check.java"""
import os, sys, struct, zlib
from concurrent.futures import ProcessPoolExecutor
B = 32768 - 256
def pack(raw):
    """raw = .X de texto. Cada bloque: tamano sin comprimir, tamano comprimido + 2, 'CK', deflate con el bloque anterior como diccionario"""
    assert raw[:16].startswith(b"xof 0303txt 0032"); d = raw[16:].replace(b"\r\n", b"\n"); out = [b"xof 0303tzip0032", struct.pack("<I", len(d) + 16)]; prev = b""
    for i in range(0, len(d), B):
        b = d[i:i + B]; c = zlib.compressobj(9, zlib.DEFLATED, -15, 9, zlib.Z_DEFAULT_STRATEGY, prev) if prev else zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = c.compress(b) + c.flush(); prev = b; out.append(struct.pack("<HH", len(b), len(z) + 2) + b"CK" + z)
    return b"".join(out)
def unpack(z):
    if z[8:12] != b"tzip": return z
    p = 20; out = [b"xof 0303txt 0032"]; prev = b""
    while p + 4 < len(z): n, m = struct.unpack("<HH", z[p:p + 4]); assert z[p + 4:p + 6] == b"CK"; d = zlib.decompressobj(-15, prev) if prev else zlib.decompressobj(-15); b = d.decompress(z[p + 6:p + 4 + m]); assert len(b) == n; prev = b; out.append(b); p += 4 + m
    return b"".join(out)
def one(a):
    f, un = a; r = open(f, "rb").read()
    if un: w = unpack(r)
    else:
        if r[8:12] != b"txt ": return len(r), len(r)
        w = pack(r); assert unpack(w)[16:] == r[16:].replace(b"\r\n", b"\n"), f
    if w != r: open(f, "wb").write(w)
    return len(r), len(w)
if __name__ == "__main__":
    un = "--unpack" in sys.argv; L = [(os.path.join(r, f), un) for d in sys.argv[1:] if d != "--unpack" for r, _, fs in os.walk(d) for f in fs if f.lower().endswith(".x")]
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(one, L, chunksize=8))
    print("%d archivos: %.1f -> %.1f MB" % (len(L), sum(a for a, _ in R) / 1e6, sum(b for _, b in R) / 1e6))
