import io, zlib, struct, re, sf, nbtlib, collections
c = sf.connect()
t = c.open("/plugins/FancyNpcs/npcs.yml").read().decode()
print("NPCS_YML_START"); print(re.sub(r"(?m)^\s*(uuid|mirrorSkin|skin\S*):.*\n", "", t)[:3500]); print("NPCS_YML_END")
base = "/world/dimensions/minecraft/lobby/region/"
files = c.listdir(base); print("REGIONS", files[:20])
def unpack(arr, bits, n):
    out = []; per = 64 // bits; mask = (1 << bits) - 1
    for v in arr:
        v &= (1 << 64) - 1
        for i in range(per):
            if len(out) >= n: return out
            out.append((v >> (i * bits)) & mask)
    return out
found = collections.Counter(); hits = []
for fn in files:
    if not fn.endswith(".mca"): continue
    d = c.open(base + fn).read()
    for i in range(1024):
        o = struct.unpack(">I", b"\0" + d[i*4:i*4+3])[0]
        if not o: continue
        p = o * 4096; ln = struct.unpack(">I", d[p:p+4])[0]
        if d[p+4] != 2: continue
        ch = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p+5:p+4+ln]))); ch = ch.get("") or ch
        cx, cz = int(ch["xPos"]), int(ch["zPos"])
        if not (-3 <= cx <= 3 and -3 <= cz <= 3): continue
        for s in ch["sections"]:
            sy = int(s["Y"])
            if not (5 <= sy <= 7): continue
            bs = s["block_states"]; pal = [str(b["Name"]) for b in bs["palette"]]
            if len(pal) == 1: continue
            bits = max(4, (len(pal) - 1).bit_length()); data = unpack([int(x) for x in bs["data"]], bits, 4096)
            for idx, v in enumerate(data):
                nm = pal[v]
                x = (cx << 4) + (idx & 15); z = (cz << 4) + ((idx >> 4) & 15); y = (sy << 4) + (idx >> 8)
                if 96 <= y <= 103: found[nm] += 1
                if 97 <= y <= 101 and nm.split(":")[1] in ("composter","barrel","chiseled_bookshelf","bookshelf","stonecutter","loom","cartography_table","fletching_table","smithing_table","lectern","decorated_pot","jukebox","note_block","crafter","grindstone","beehive","bee_nest","glowstone","shroomlight","lantern","campfire","sea_lantern","respawn_anchor","target","cauldron","hopper","dispenser","dropper","furnace","blast_furnace","smoker","crafting_table","chest","ender_chest"):
                    hits.append((nm, x, y, z))
print("PALETTE_96_103", found.most_common(60))
print("HITS", len(hits)); 
for h in sorted(hits, key=lambda h: (h[2], h[1], h[3]))[:80]: print("HIT", h)
