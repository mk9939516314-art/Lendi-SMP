import sf, re, yaml, math
from bwgeo import blk, top, AIR
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8", "replace")
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
BEDS = [((35, -45), "RED"), ((-39, -45), "BLUE"), ((-37, 41), "GREEN"), ((37, 41), "YELLOW"), ((0, 78), "CYAN"), ((-2, -81), "PINK")]
DIAM = [(41, 71, -1), (0, 71, 40), (-2, 71, -44), (-41, 71, -1)]
EMER = [(-16, 69, 0), (12, 70, 5), (0, 71, 10), (-1, 70, -12)]
def L(x, y, z, yaw=0): return f"{float(x)};{float(y)};{float(z)};{float(yaw)};0.0"
def island(bx, bz):
    seen = {(bx, bz)}; q = [(bx, bz)]
    while q:
        x, z = q.pop()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, z + dz)
            if n in seen or abs(n[0] - bx) > 40 or abs(n[1] - bz) > 40: continue
            t = top(*n, 90)
            if t is not None and 70 <= t <= 76: seen.add(n); q.append(n)
    return sum(p[0] for p in seen) / len(seen), sum(p[1] for p in seen) / len(seen)
def arena(name, wname, per, minp):
    teams, sp, stores = {}, [], []
    for (bx, bz), col in BEDS:
        cx, cz = island(bx, bz); cx, cz = round(cx), round(cz)
        dx, dz = bx - cx, bz - cz; d = math.hypot(dx, dz) or 1; ux, uz = dx / d, dz / d
        sx, sz = round(cx - ux * 2), round(cz - uz * 2)               # spawn: bed ke opposite side
        gy = (top(cx, cz, 90) or 72) + 1
        sy = (top(sx, sz, 90) or 72) + 1
        yaw = math.degrees(math.atan2(-(bx - sx), bz - sz))
        teams[col.title()] = {"isNewColor": True, "color": col, "maxPlayers": per, "actualName": col.title(),
                              "bed": L(bx, 73, bz), "spawn": L(sx + .5, sy, sz + .5, yaw)}
        for k in ("iron", "gold"): sp.append({"location": L(cx + .5, gy, cz + .5), "type": k, "team": col.title()})
        px, pz = -uz, ux                                               # shop: bed ke side me, island ke andar
        for s in (1, -1):
            x, z = round(cx + px * 4 * s + ux * 1), round(cz + pz * 4 * s + uz * 1)
            stores.append({"loc": L(x + .5, (top(x, z, 90) or 72) + 1, z + .5), "parent": "true", "type": "VILLAGER"})
            break
    for (x, y, z) in DIAM: sp.append({"location": L(x + .5, y + 1, z + .5), "type": "diamond"})
    for (x, y, z) in EMER: sp.append({"location": L(x + .5, y + 1, z + .5), "type": "emerald"})
    return {"name": name, "pauseCountdown": 20, "gameTime": 2400, "world": wname, "pos1": L(-110, 0, -120), "pos2": L(110, 255, 120),
            "specSpawn": L(0.5, 100, 0.5), "lobbySpawn": L(0.5, 151, 0.5), "lobbySpawnWorld": wname, "minPlayers": minp,
            "teams": teams, "spawners": sp, "stores": stores}
for fn, wn, per, mp in (("solo", "bw_solo", 1, 2), ("duo", "bw_duo", 2, 2), ("squad", "bw_squad", 4, 2)):
    wr(f"/plugins/BedWars/arenas/{fn}.yml", yaml.safe_dump(arena(fn.title(), wn, per, mp), sort_keys=False)); print("OK arena", fn)
# resources
t = rd("/plugins/BedWars/config.yml")
res = """resources:
  iron:
    material: IRON_INGOT
    color: GRAY
    name: Iron
    interval: 1
    translate: resource_iron
    spread: 1.0
  gold:
    material: GOLD_INGOT
    color: GOLD
    name: Gold
    interval: 6
    translate: resource_gold
    spread: 1.0
  diamond:
    material: DIAMOND
    color: AQUA
    name: Diamond
    interval: 30
    translate: resource_diamond
    spread: 1.0
  emerald:
    material: EMERALD
    color: GREEN
    name: Emerald
    interval: 55
    translate: resource_emerald
    spread: 1.0
"""
t2 = re.sub(r"(?s)resources:\n.*?(?=\nrespawn:\n)", res.rstrip("\n"), t, count=1)
wr("/plugins/BedWars/config.yml.before-hyp", t); wr("/plugins/BedWars/config.yml", t2); print("OK resources", t2 != t)
# shop
def it(price, typ, amt=1, color=False, ench=None, name=None):
    s = f"   - price: {price}\n"
    if color: s += '     properties: "applycolorbyteam"\n'
    s += f"     stack:\n      type: {typ}\n      amount: {amt}\n"
    if name: s += f"      display-name: \"{name}\"\n"
    if ench: s += "      enchants:\n" + "".join(f"        {k}: {v}\n" for k, v in ench.items())
    return s
def cat(icon, name, lore, items): return f'- stack: "{icon};1;{name};{lore}"\n  items:\n' + "".join(items)
shop = "data:\n" + "".join([
 cat("terracotta", "&aBlocks", "Bed bachane ke liye blocks", [it("4 of iron", "white_wool", 16, True), it("12 of iron", "white_terracotta", 16, True), it("12 of iron", "white_stained_glass", 4, True),
      it("24 of iron", "end_stone", 12), it("4 of gold", "oak_planks", 16), it("4 of iron", "ladder", 16), it("4 of emerald", "obsidian", 4)]),
 cat("golden_sword", "&aMelee", "Talwaar aur knockback", [it("10 of iron", "stone_sword"), it("7 of gold", "iron_sword"), it("4 of emerald", "diamond_sword"), it("5 of gold", "stick", 1, False, {"knockback": 1})]),
 cat("iron_boots", "&aArmor", "Armor permanent hai", [it("24 of iron", "chainmail_boots"), it("12 of gold", "iron_boots"), it("6 of emerald", "diamond_boots")]),
 cat("stone_pickaxe", "&aTools", "Pickaxe, axe aur shears", [it("20 of iron", "shears"), it("10 of iron", "iron_pickaxe"), it("3 of gold", "golden_pickaxe", 1, False, {"efficiency": 2}), it("6 of gold", "diamond_pickaxe"), it("10 of iron", "iron_axe"), it("3 of gold", "diamond_axe")]),
 cat("bow", "&aRanged", "Bow aur arrows", [it("2 of gold", "arrow", 8), it("12 of gold", "bow"), it("24 of gold", "bow", 1, False, {"power": 1}), it("6 of emerald", "bow", 1, False, {"power": 1, "punch": 1})]),
 cat("tnt", "&aUtility", "Golden apple, TNT, pearl", [it("3 of gold", "golden_apple"), it("4 of gold", "tnt"), it("3 of gold", "water_bucket"), it("4 of emerald", "ender_pearl"), it("8 of iron", "cobweb")]),
])
wr("/plugins/BedWars/shop.yml.before-hyp", rd("/plugins/BedWars/shop.yml")); wr("/plugins/BedWars/shop.yml", rd("/plugins/BedWars/shop.yml.before-hyp").split("\ndata:")[0].rsplit("\n", 0)[0] + "\n" + shop if False else shop)
print("OK shop")
# lifesteal only in lifesteal worlds
p = "/plugins/EzLifesteal/lifesteal-worlds.yml"; w = rd(p)
w = re.sub(r"(?m)^enabled-worlds:.*$", "enabled-worlds: [lifesteal, lifesteal_nether, lifesteal_the_end]", w, count=1); wr(p, w); print("OK EZ enabled-worlds")
d = rd("/plugins/Duels/config.yml"); print("DUELS>", [f"{i}:{l.strip()}" for i, l in enumerate(d.splitlines()) if re.search(r"accept|gui|bedrock|form|request", l, re.I)][:25])
