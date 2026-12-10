import zipfile, io, struct, zlib, nbtlib, math, collections
bz = zipfile.ZipFile("assets/bw.zip")
CH = {}
for n in bz.namelist():
    if "/region/" in n and n.endswith(".mca"):
        d = bz.read(n)
        for i in range(1024):
            o = struct.unpack(">I", b"\0" + d[i*4:i*4+3])[0]
            if not o: continue
            p = o * 4096; ln = struct.unpack(">I", d[p:p+4])[0]
            if d[p+4] != 2: continue
            ch = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p+5:p+4+ln]))); ch = ch.get("") or ch; ch = ch["Level"] if "Level" in ch else ch
            secs = {}
            for s in ch["Sections"]:
                B = bytes(b & 255 for b in s["Blocks"]); D = bytes(b & 255 for b in s["Data"]) if "Data" in s else bytes(2048)
                secs[int(s["Y"])] = (B, D)
            CH[(int(ch["xPos"]), int(ch["zPos"]))] = secs
def blk(x, y, z):
    s = CH.get((x >> 4, z >> 4), {}).get(y >> 4)
    if not s: return 0, 0
    j = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15); b = s[0][j]; dn = s[1][j >> 1]
    return b, (dn >> 4) if j & 1 else dn & 15
AIR = (0, 8, 9, 10, 11, 31, 78, 175)
def top(x, z, ymax=120):
    for y in range(ymax, 0, -1):
        b, _ = blk(x, y, z)
        if b not in AIR and b not in (18, 161, 106, 38, 37, 175, 6): return y
    return None
