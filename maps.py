import nbtlib, numpy as np
def sponge(path):
    r = nbtlib.load(path); r = r.get("Schematic", r)
    W, H, L = int(r["Width"]), int(r["Height"]), int(r["Length"])
    pal = {int(v): k for k, v in r["Palette"].items()}
    raw = bytes(b & 0xFF for b in r["BlockData"]); ids = []; i = 0
    while i < len(raw):
        v = sh = 0
        while True:
            b = raw[i]; i += 1; v |= (b & 0x7F) << sh; sh += 7
            if not b & 0x80: break
        ids.append(v)
    a = np.array(ids, dtype=np.int32).reshape(H, L, W)   # y,z,x
    return a, pal
def litematic(path):
    l = nbtlib.load(path); out = []
    for name, rg in l["Regions"].items():
        sx, sy, sz = (int(rg["Size"][k]) for k in "xyz"); px, py, pz = (int(rg["Position"][k]) for k in "xyz")
        pal = [(str(p["Name"]) + ("[" + ",".join(f"{k}={v}" for k, v in p["Properties"].items()) + "]" if "Properties" in p and len(p["Properties"]) else "")) for p in rg["BlockStatePalette"]]
        ax, ay, az = abs(sx), abs(sy), abs(sz); n = ax * ay * az
        bits = max(2, (len(pal) - 1).bit_length()); longs = np.array([int(x) & 0xFFFFFFFFFFFFFFFF for x in rg["BlockStates"]], dtype=np.uint64)
        idx = np.arange(n, dtype=np.uint64) * np.uint64(bits); wi = (idx >> np.uint64(6)).astype(np.int64); off = idx & np.uint64(63)
        v = (longs[wi] >> off); over = (off + np.uint64(bits)) > np.uint64(64)
        nxt = longs[np.minimum(wi + 1, len(longs) - 1)] << (np.uint64(64) - off)
        v = np.where(over, v | nxt, v) & np.uint64((1 << bits) - 1)
        out.append((np.array(v, dtype=np.int32).reshape(ay, az, ax), pal, (px, py, pz)))
    return out
def fills(a, pal, ox, oy, oz, skip=("minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:structure_void")):
    """RLE along x -> /fill lines (relative offsets ox,oy,oz)"""
    lines = []; H, L, W = a.shape
    for y in range(H):
        for z in range(L):
            row = a[y, z]; x = 0
            while x < W:
                s = pal[row[x]] if not isinstance(pal, dict) else pal[int(row[x])]
                e = x
                while e + 1 < W and row[e + 1] == row[x]: e += 1
                if not s.split("[")[0] in skip:
                    lines.append(f"fill {ox+x} {oy+y} {oz+z} {ox+e} {oy+y} {oz+z} {s}" if e > x else f"setblock {ox+x} {oy+y} {oz+z} {s}")
                x = e + 1
    return lines
