import collections
import io, zlib, struct, re, sf, nbtlib, collections
c = sf.connect()
t = c.open("/plugins/FancyNpcs/npcs.yml").read().decode()
print("NPCS_YML_START"); print(re.sub(r"(?m)^\s*(uuid|mirrorSkin|skin\S*):.*\n", "", t)[:3500]); print("NPCS_YML_END")
base = "/world/dimensions/minecraft/lobby/region/"
files = c.listdir(base); print("REGIONS", files[:20])
CH = {}
for fn in ("r.0.-1.mca", "r.-1.-1.mca"):
    d = c.open(base + fn).read()
    for i in range(1024):
        o = struct.unpack(">I", b"\0" + d[i*4:i*4+3])[0]
        if not o: continue
        p = o * 4096; ln = struct.unpack(">I", d[p:p+4])[0]
        if d[p+4] != 2: continue
        ch = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p+5:p+4+ln]))); ch = ch.get("") or ch
        cx, cz = int(ch["xPos"]), int(ch["zPos"])
        if -2 <= cx <= 2 and -2 <= cz <= 0: CH[(cx, cz)] = ch
print("CHUNKS", len(CH), "keys", list(next(iter(CH.values())).keys()))
ch0 = next(iter(CH.values())); s0 = ch0["sections"][6]; print("SEC6", {k: (type(v).__name__) for k, v in s0.items()}); print("PAL", repr(s0["block_states"]["palette"])[:300])
def unpack(arr, bits, n):
    out = []; per = 64 // bits; mask = (1 << bits) - 1
    for v in arr:
        v = int(v) & ((1 << 64) - 1)
        for i in range(per):
            if len(out) >= n: return out
            out.append((v >> (i * bits)) & mask)
    return out
_shown = [0]
def pname(b):
    if hasattr(b, "keys"):
        if _shown[0] < 3: print("PALCOMP", repr(b)[:200]); _shown[0] += 1
        v = b["Name"] if "Name" in b else (b[""] if "" in b else list(b.values())[0])
        return str(v)
    return str(b)
GRID = {}
for (cx, cz), ch in CH.items():
    for s in ch["sections"]:
        sy = int(s["Y"])
        if not (6 <= sy <= 6): continue
        bs = s["block_states"]; pal = [pname(b) for b in bs["palette"]]
        data = [0] * 4096 if len(pal) == 1 else unpack(bs["data"], max(4, (len(pal) - 1).bit_length()), 4096)
        for idx, v in enumerate(data):
            x = (cx << 4) + (idx & 15); z = (cz << 4) + ((idx >> 4) & 15); y = (sy << 4) + (idx >> 8)
            GRID[(x, y, z)] = pal[v].replace("minecraft:", "")
COMMON = {"air","brick_block","bricks","grass_block","dirt","stone","stone_bricks","cobblestone","water","stone_brick_stairs","oak_leaves","spruce_leaves","birch_leaves","grass","short_grass","tall_grass","poppy","dandelion"}
by = collections.defaultdict(list)
for (x, y, z), n in GRID.items():
    if 97 <= y <= 103 and -22 <= x <= 22 and -22 <= z <= 6 and n not in COMMON: by[n].append((x, y, z))
for n, l in sorted(by.items(), key=lambda kv: len(kv[1])):
    print("BLK", n, len(l), sorted(l, key=lambda p: (p[1], p[0], p[2]))[:14])
print("FLOOR", collections.Counter(GRID.get((x, 98, z)) for x in range(-14, 16) for z in range(-14, 0)).most_common(6))
