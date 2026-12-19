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
        for k in ("Name", "name", "id"):
            if k in b: return str(b[k])
        return "?" + ",".join(b.keys())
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
for y in (97, 98, 99, 100, 101):
    print("Y", y)
    for z in range(-14, 0):
        print("%4d " % z + " ".join(GRID.get((x, y, z), "?")[:7].ljust(7) if GRID.get((x, y, z)) != "air" else "  .    " for x in range(-14, 17)))
print("XHDR", list(range(-14, 17)))
