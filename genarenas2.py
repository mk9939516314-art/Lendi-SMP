"""Builds per-arena worlds data: maps_out/<world>.boxes (fill lines, origin at 0,64,0) + duel-arenas2.json (spawns validated against the same arrays)."""
import json, random, math, zipfile, collections
import numpy as np, maps, mapboxes
from scipy import ndimage
random.seed(11)
AIRN = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:structure_void", "minecraft:light"}
BAD = ("slab", "stairs", "fence", "wall", "leaves", "glass_pane", "ice", "trapdoor", "carpet", "water", "lava", "vine", "cobweb", "web", "button", "pressure", "rail", "torch", "lantern", "chain", "bars", "door", "sign", "flower", "fern", "bush", "sapling", "mushroom", "candle", "head", "skull", "_bed", "pot", "cake", "anvil", "chest", "barrel", "barrier", "lily", "kelp", "coral", "fire", "web", "campfire", "cactus", "berry", "dripstone", "amethyst", "end_rod", "banner", "lever", "gate", "pane", "ladder", "scaffold", "sculk", "frogspawn", "moss_carpet", "pickle", "egg")
def analyse(a, nm, name, ring=None):
    """a: [y,z,x] ids ; nm: id->short name. returns dict with spawn data in array coords (y relative to array)"""
    H, L, W = a.shape
    isair = np.vectorize(lambda i: nm[int(i)] in AIRN)(np.arange(len(nm)))  # per id
    isair = np.array([nm[i] in AIRN for i in range(len(nm))]); isbar = np.array(["barrier" in nm[i] for i in range(len(nm))]); isleaf = np.array(["leaves" in nm[i] for i in range(len(nm))])
    ok = np.zeros((L, W), bool); top = -np.ones((L, W), int)
    for z in range(L):
        for x in range(W):
            col = a[:, z, x]
            if isbar[col].any(): continue                       # never spawn in/under a barrier column
            nz = np.where(~isair[col] & ~isleaf[col])[0]
            if len(nz) == 0: continue
            t = nz.max()
            if t + 3 >= H: continue
            if (~isair[col[t + 1:t + 4]]).any(): continue       # need 3 air above
            if (isleaf[col[t + 1:]]).any(): continue
            n = nm[int(col[t])]
            if any(b in n for b in BAD) or n in ("minecraft:short_grass", "minecraft:tall_grass", "minecraft:grass", "minecraft:snow", "minecraft:seagrass", "minecraft:tall_seagrass"): continue
            ok[z, x] = True; top[z, x] = t
    flat = np.zeros_like(ok)
    for z in range(2, L - 2):
        for x in range(2, W - 2):
            if ok[z, x] and (abs(top[z - 1:z + 2, x - 1:x + 2] - top[z, x]) <= 0).sum() >= 7 and ok[z - 1:z + 2, x - 1:x + 2].sum() >= 7: flat[z, x] = True
    # playable region
    if ring is not None:
        rx0, rx1, rz0, rz1 = ring; reg = np.zeros_like(ok); reg[4:L - 4, 4:W - 4] = True; reg[max(0, rz0 - 4):rz1 + 5, max(0, rx0 - 4):rx1 + 5] = False   # play OUTSIDE the barrier cage
    else:
        reg = np.zeros_like(ok); reg[4:L - 4, 4:W - 4] = True
    cand = flat & reg
    # connectivity over walkable cells (height step <=1)
    walk = ok & reg; lab = -np.ones((L, W), int); n = 0; sizes = []
    for z in range(L):
        for x in range(W):
            if walk[z, x] and lab[z, x] < 0:
                q = collections.deque([(z, x)]); lab[z, x] = n; c = 0
                while q:
                    cz, cx = q.popleft(); c += 1
                    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        zz, xx = cz + dz, cx + dx
                        if 0 <= zz < L and 0 <= xx < W and walk[zz, xx] and lab[zz, xx] < 0 and abs(top[zz, xx] - top[cz, cx]) <= 1: lab[zz, xx] = n; q.append((zz, xx))
                sizes.append(c); n += 1
    if not sizes: return None
    main = int(np.argmax(sizes)); cells = [(z, x) for z in range(L) for x in range(W) if cand[z, x] and lab[z, x] == main]
    return dict(cells=cells, top=top, area=sizes[main], flat=cand, ok=ok)
def pick_pair(cells, cx, cz, rad):
    c2 = [c for c in cells if math.hypot(c[0] - cz, c[1] - cx) <= rad] or cells
    best = None
    sample = random.sample(c2, min(len(c2), 700))
    for p in sample:
        for q in sample:
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if best is None or d > best[0]: best = (d, p, q)
    return best
out = {"arenas": [], "ffa": None}
a, pal = maps.sponge("assets/arena.schem"); nm = {k: v.split("[")[0] for k, v in pal.items()}
nmv = [nm[i] for i in range(len(nm))]
bar = np.array(["barrier" in v for v in nmv]); H, L, W = a.shape
solid = np.array([v not in AIRN and "barrier" not in v for v in nmv])[a]
col = solid.any(axis=0); lab, n = ndimage.label(ndimage.binary_dilation(col, iterations=3))
B = bar[a]; names = {1: "colosseum", 2: "octagon", 3: "citadel", 4: "corridor", 5: "ring"}
# order components by x/z for stable names
for i in range(1, n + 1):
    zs, xs = np.where(lab == i); x0, x1, z0, z1 = xs.min(), xs.max(), zs.min(), zs.max()
    ys = np.where(solid[:, z0:z1 + 1, x0:x1 + 1].any(axis=(1, 2)))[0]
    pad = 2; X0, X1, Z0, Z1 = max(0, x0 - pad), min(W - 1, x1 + pad), max(0, z0 - pad), min(L - 1, z1 + pad)
    sub = a[:, Z0:Z1 + 1, X0:X1 + 1]; sb = B[:, Z0:Z1 + 1, X0:X1 + 1]
    ring = None
    if sb.any():
        bz, bx = np.where(sb.any(axis=0)); ring = (bx.min(), bx.max(), bz.min(), bz.max())
    info = analyse(sub, nmv, "m%d" % i, ring)
    if not info: print("map", i, "no spawn area"); continue
    h, w = sub.shape[1], sub.shape[2]
    cx, cz = w / 2, h / 2
    rad = 0.4 * max(h, w)
    d, p, q = pick_pair(info["cells"], cx, cz, rad)
    print("map", i, "bbox", (x0, x1, z0, z1), "ring", ring, "walkable", info["area"], "pair dist %.0f" % d, p, q)
    out["arenas"].append(dict(idx=i, sub=sub, info=info, cx=cx, cz=cz, p=p, q=q, ring=ring, size=(w, h), area=info["area"], d=d))
MIN_AREA = 450
keep = [m for m in out["arenas"] if m["area"] >= MIN_AREA and m["d"] >= 18]
print("kept", [m["idx"] for m in keep], "dropped", [m["idx"] for m in out["arenas"] if m not in keep])
res = {"arenas": [], "ffa": None}
def blockpos(m, zx, top): return None
OX, OY, OZ = 8, 64, 8
for m in keep:
    wn = "duel_" + names.get(m["idx"], "m%d" % m["idx"]); sub = m["sub"]
    lines = mapboxes.boxes(sub, pal, OX, OY, OZ); open(f"maps_out/{wn}.boxes", "w").write("\n".join(lines) + "\n")
    top = m["info"]["top"]; pz, px = m["p"]; qz, qx = m["q"]
    A = [OX + px + .5, OY + int(top[pz, px]) + 1, OZ + pz + .5]; Bp = [OX + qx + .5, OY + int(top[qz, qx]) + 1, OZ + qz + .5]
    yaw = lambda f, t: round(math.degrees(math.atan2(-(t[0] - f[0]), t[2] - f[2])), 1)
    # practice: player at A, bots near centre
    ccx, ccz = OX + m["cx"], OZ + m["cz"]
    cells = [c for c in m["info"]["cells"] if 6 <= math.hypot(c[0] - pz, c[1] - px) <= 13]
    random.shuffle(cells); bots = []
    for c in cells:
        P = [OX + c[1] + .5, OY + int(top[c[0], c[1]]) + 1, OZ + c[0] + .5]
        if all(math.hypot(P[0] - b[0], P[2] - b[2]) >= 3 for b in bots): bots.append(P)
        if len(bots) == 6: break
    ar = dict(name=wn[5:], world=wn, a=A, b=Bp, yawa=yaw(A, Bp), yawb=yaw(Bp, A), player=A, pyaw=yaw(A, [ccx, 0, ccz]), bots=bots,
              border=[OX + m["size"][0] / 2, OZ + m["size"][1] / 2, max(m["size"]) + 12], area=int(m["area"]))
    res["arenas"].append(ar); print("ARENA", wn, "A", A, "B", Bp, "bots", len(bots), "lines", len(lines))
# FFA nature map
zf = zipfile.ZipFile("assets/ffa.zip"); open("/tmp/ffa.litematic", "wb").write(zf.read([n for n in zf.namelist() if n.endswith(".litematic")][0]))
arr, pl, pos = next(iter(maps.litematic("/tmp/ffa.litematic"))); fn = [v.split("[")[0] for v in pl]
pal2 = {i: v for i, v in enumerate(pl)}
info = analyse(arr, fn, "ffa", None)
lines = mapboxes.boxes(arr, pal2, OX, OY, OZ); open("maps_out/duel_ffa.boxes", "w").write("\n".join(lines) + "\n")
H2, L2, W2 = arr.shape; top = info["top"]; cells = info["cells"]
spawns = []
random.shuffle(cells)
for c in cells:
    if math.hypot(c[0] - L2 / 2, c[1] - W2 / 2) > 0.45 * max(L2, W2): continue
    P = [OX + c[1] + .5, OY + int(top[c[0], c[1]]) + 1, OZ + c[0] + .5]
    if all(math.hypot(P[0] - s[0], P[2] - s[2]) >= 28 for s in spawns): spawns.append(P)
    if len(spawns) == 14: break
res["ffa"] = dict(world="duel_ffa", spawns=spawns, center=[OX + W2 / 2, OY + 20, OZ + L2 / 2], border=[OX + W2 / 2, OZ + L2 / 2, max(L2, W2) + 10], walkable=int(info["area"]))
print("FFA walkable", info["area"], "spawns", len(spawns), "lines", len(lines), "dims", arr.shape)
json.dump(res, open("duel-arenas2.json", "w"))
