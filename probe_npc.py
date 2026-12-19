import io, zlib, struct, re, sf, nbtlib, collections
c = sf.connect()
t = c.open("/plugins/FancyNpcs/npcs.yml").read().decode()
print("NPCS_YML_START"); print(re.sub(r"(?m)^\s*(uuid|mirrorSkin|skin\S*):.*\n", "", t)[:3500]); print("NPCS_YML_END")
base = "/world/dimensions/minecraft/lobby/region/"
files = c.listdir(base); print("REGIONS", files[:20])
import collections
CH = {}
for fn in files:
    if not fn.endswith(".mca"): continue
    d = c.open(base + fn).read()
    for i in range(1024):
        o = struct.unpack(">I", b"\0" + d[i*4:i*4+3])[0]
        if not o: continue
        p = o * 4096; ln = struct.unpack(">I", d[p:p+4])[0]
        if d[p+4] != 2: continue
        ch = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p+5:p+4+ln]))); ch = ch.get("") or ch; ch = ch["Level"] if "Level" in ch else ch
        CH[(int(ch["xPos"]), int(ch["zPos"]))] = ch
print("CHUNKS", len(CH), "format", "Sections" in next(iter(CH.values())))
SEC = {k: {int(s["Y"]): (bytes(b & 255 for b in s["Blocks"]), bytes(b & 255 for b in s["Data"])) for s in ch["Sections"]} for k, ch in CH.items()}
def blk(x, y, z):
    sc = SEC.get((x >> 4, z >> 4))
    if not sc: return (-1, 0)
    s = sc.get(y >> 4)
    if not s: return (0, 0)
    i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
    return (s[0][i], (s[1][i >> 1] >> 4) if i & 1 else (s[1][i >> 1] & 15))
for y in (97, 98, 99, 100, 101):
    print("Y", y)
    for z in range(-14, 0):
        print("%4d " % z + " ".join("%3d:%-2d" % blk(x, y, z) if blk(x, y, z)[0] not in (0,) else "  .   " for x in range(-14, 17)))
print("XHDR", list(range(-14, 17)))
