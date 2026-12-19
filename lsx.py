import os, io, json, zlib, struct, math, sf, nbtlib
c = sf.connect()
D = "/world/dimensions/minecraft/duels/region/"
print("REGIONS", [(f.filename, f.st_size) for f in c.listdir_attr(D)])
cache = {}
def region(rx, rz):
    k = (rx, rz)
    if k not in cache:
        try: cache[k] = c.open(D + f"r.{rx}.{rz}.mca").read()
        except Exception: cache[k] = None
    return cache[k]
def block(x, y, z):
    d = region(x >> 9, z >> 9)
    if d is None: return "NOREGION"
    cx, cz = (x >> 4) & 31, (z >> 4) & 31
    o = struct.unpack(">I", b"\0" + d[(cx + cz * 32) * 4:(cx + cz * 32) * 4 + 3])[0]
    if not o: return "NOCHUNK"
    p = o * 4096; ln = struct.unpack(">I", d[p:p + 4])[0]
    nb = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p + 5:p + 4 + ln])))
    nb = nb.get("") or nb
    for s in nb["sections"]:
        if int(s["Y"]) == (y >> 4):
            bs = s["block_states"]; print("PALDBG", list(bs.keys()), repr(bs["palette"][0])[:200]) if not globals().get("_d") else None; globals()["_d"]=1; pal = [str(e["Name"]) if hasattr(e,"keys") and "Name" in e else str(e) for e in bs["palette"]]
            if len(pal) == 1 or "data" not in bs: return pal[0]
            bits = max(4, (len(pal) - 1).bit_length()); per = 64 // bits
            i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
            w = int(bs["data"][i // per]) & 0xFFFFFFFFFFFFFFFF
            return pal[(w >> ((i % per) * bits)) & ((1 << bits) - 1)]
    return "minecraft:air"
j = json.load(open("duel-arenas.json")); bad = 0
for ar in j["arenas"]:
    for k in ("a", "b"):
        x, y, z = [math.floor(v) for v in ar[k]]
        b, a1, a2 = block(x, y - 1, z), block(x, y, z), block(x, y + 1, z)
        ok = "air" not in b and "air" in a1 and "air" in a2
        bad += (not ok); print("VERIFY", "OK " if ok else "BAD", ar["name"], k, (x, y, z), b, a1, a2)
print("VERIFY_BAD", bad)
