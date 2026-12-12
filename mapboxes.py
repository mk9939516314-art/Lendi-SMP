import numpy as np
def boxes(a, pal, ox, oy, oz):
    SK = ("minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:structure_void")
    pl = (lambda i: pal[int(i)])
    H, Lz, W = a.shape; runs = {}
    for y in range(H):
        for zz in range(Lz):
            row = a[y, zz]; x = 0
            while x < W:
                e = x
                while e + 1 < W and row[e + 1] == row[x]: e += 1
                s = pl(row[x])
                if s.split("[")[0] not in SK and "chest" not in s and "sign" not in s and "banner" not in s and "head" not in s and "skull" not in s:
                    runs.setdefault((y, x, e, s), []).append(zz)
                x = e + 1
    rects = {}
    for (y, x0, x1, s), zs in runs.items():
        zs.sort(); st = p = zs[0]
        for q in zs[1:] + [None]:
            if q is not None and q == p + 1: p = q; continue
            rects.setdefault((x0, x1, st, p, s), []).append(y); 
            if q is not None: st = p = q
    out = []
    for (x0, x1, z0, z1, s), ys in rects.items():
        ys.sort(); st = p = ys[0]
        for q in ys[1:] + [None]:
            if q is not None and q == p + 1: p = q; continue
            out.append(f"fill {ox+x0} {oy+st} {oz+z0} {ox+x1} {oy+p} {oz+z1} {s}")
            if q is not None: st = p = q
    return out
