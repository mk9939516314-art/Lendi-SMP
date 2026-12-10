"""Lendi SMP - final all-in-one build. Server STOP -> files -> START -> console."""
import os, io, re, sys, json, math, time, zipfile, struct, zlib, posixpath, yaml
import numpy as np, nbtlib
import sf, maps, mcsetup as M

M.KEY = os.environ["PANEL_KEY"].strip()
M.SID = "a8cf0a4a"
def say(*a): print(*a, flush=True)

# ============ 0. server stop
try:
    st = M.state()
except Exception as e:
    sys.exit("panel api fail: %s" % e)
say("state", st)
if st != "offline":
    M.power("stop")
    t = time.time()
    while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
    if M.state() != "offline":
        M.power("kill"); M.wait("offline", 90)
say("server stopped")

c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, data):
    mk(posixpath.dirname(p))
    with c.open(p, "w") as f: f.write(data.encode() if isinstance(data, str) else data)
_mk = set()
def mk(p):
    cur = ""
    for part in p.strip("/").split("/"):
        cur += "/" + part
        if cur in _mk: continue
        try: c.stat(cur)
        except IOError: c.mkdir(cur)
        _mk.add(cur)
def ex(p):
    try: c.stat(p); return True
    except IOError: return False
def mv(a, b):
    try: c.rename(a, b); say("OK   rename", a, "->", b)
    except Exception as e: say("SKIP rename", a, e)
def sub(p, pat, rep, flags=re.M):
    t = rd(p)
    if t is None: say("SKIP missing", p); return
    n = re.sub(pat, rep, t, flags=flags)
    if n != t: wr(p, n); say("OK   edit", p)
    else: say("--   no change", p)

# ============ 1. plugins: PrismSpawn on, Floodgate off
if ex("/plugins/PrismSpawn.off") and not ex("/plugins/PrismSpawn.jar"): mv("/plugins/PrismSpawn.off", "/plugins/PrismSpawn.jar")
for f in ("floodgate-spigot.jar", "Floodgate.jar"):
    if ex("/plugins/" + f): mv("/plugins/" + f, "/plugins/" + f + ".off")

# ============ 2. configs: naam, geyser offline, npc distance
sub("/server.properties", r"^motd=.*$", "motd=Lendi SMP")
g = "/plugins/Geyser-Spigot/config.yml"
sub(g, r"^(\s*)auth-type:.*$", r"\1auth-type: offline")
sub(g, r"^(\s*)primary-motd:.*$", r"\1primary-motd: Lendi SMP")
sub(g, r"^(\s*)secondary-motd:.*$", r"\1secondary-motd: Java + Bedrock")
sub(g, r"^(\s*)server-name:.*$", r"\1server-name: Lendi SMP")
sub("/plugins/FancyNpcs/config.yml", r"^visibility_distance:\s*\d+", "visibility_distance: 200")
sub("/plugins/FancyNpcs/config.yml", r"^turn_to_player_distance:\s*\d+", "turn_to_player_distance: 12")
sub("/plugins/Multiverse-Core/config.yml", r"^(\s*)enable-join-destination:.*$", r"\1enable-join-destination: true")
sub("/plugins/Multiverse-Core/config.yml", r"^(\s*)join-destination:.*$", r"\1join-destination: 'w:lobby'")
# MV Inventories groups
grp = M.GROUPS.replace("worlds: [lobby, bedwars, pvp]",
        "worlds: [lobby, bedwars, bw_solo, bw_duo, bw_squad, pvp]")
grp += "  smp:\n    worlds: [smp, smp_nether, smp_the_end, world, world_nether, world_the_end]\n    shares: [all]\n"
old = rd("/plugins/Multiverse-Inventories/groups.yml")
if old: wr("/plugins/Multiverse-Inventories/groups.yml.before-final", old)
wr("/plugins/Multiverse-Inventories/groups.yml", grp)
say("OK   MVI groups")

# ============ 3. smp nether/end + players data from world2.zip
z2 = zipfile.ZipFile("world2.zip"); DM = "/world/dimensions/minecraft/"
for src, dst in (("the_nether", "smp_nether"), ("the_end", "smp_the_end")):
    if ex(DM + dst): say("--   exists", dst); continue
    n = 0
    for name in z2.namelist():
        pre = f"world2/dimensions/minecraft/{src}/"
        if name.startswith(pre) and not name.endswith("/") and not name.endswith("session.lock"):
            wr(DM + dst + "/" + name[len(pre):], z2.read(name)); n += 1
    say("OK  ", dst, n, "files")
n = 0
mk("/world/players/data")
have = {a.filename for a in c.listdir_attr("/world/players/data")}
for name in z2.namelist():
    if name.startswith("world2/players/data/") and name.endswith(".dat"):
        b = name.rsplit("/", 1)[1]
        if b not in have: wr("/world/players/data/" + b, z2.read(name)); n += 1
say("OK   player data copied:", n)

# ============ 4. BedWars: desert map x3 + arenas
bz = zipfile.ZipFile("assets/bw.zip")
regs = {n: bz.read(n) for n in bz.namelist() if "/region/" in n and n.endswith(".mca")}
def chunks_of(n):
    d = regs[n]; out = {}
    for i in range(1024):
        o = struct.unpack(">I", b"\0" + d[i*4:i*4+3])[0]
        if not o: continue
        p = o * 4096; ln = struct.unpack(">I", d[p:p+4])[0]
        if d[p+4] != 2: continue
        ch = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p+5:p+4+ln])))
        ch = ch.get("") or ch; ch = ch["Level"] if "Level" in ch else ch
        out[(int(ch["xPos"]), int(ch["zPos"]))] = ch
    return out
CH = {}
for n in regs: CH.update(chunks_of(n))
def surface(x, z, ymax=110):
    ch = CH.get((x >> 4, z >> 4))
    if ch is None: return None
    secs = {int(s["Y"]): bytes(b & 255 for b in s["Blocks"]) for s in ch["Sections"]}
    for y in range(ymax, 0, -1):
        s = secs.get(y >> 4)
        if s is None: continue
        b = s[((y & 15) << 8) | ((z & 15) << 4) | (x & 15)]
        if b not in (0, 8, 9, 10, 11, 31, 18, 161, 78): return y
    return None
for wname in ("bw_solo", "bw_duo", "bw_squad"):
    if ex(DM + wname + "/region"): say("--   exists", wname); continue
    for n, b in regs.items(): wr(DM + wname + "/region/" + n.rsplit("/", 1)[1], b)
    say("OK  ", wname, "uploaded")
BEDS = [(34, -45, "RED"), (-38, -45, "BLUE"), (-36, 41, "GREEN"), (36, 41, "YELLOW"), (0, 77, "CYAN"), (-2, -82, "PINK")]
BY = 73
DIAM = [(41, 71, -1), (0, 71, 40), (-2, 71, -44), (-41, 71, -1)]
EMER = [(-16, 69, 0), (12, 70, 5), (0, 71, 10), (-1, 70, -12)]
def L(x, y, z, yaw=0): return f"{float(x)};{float(y)};{float(z)};{float(yaw)};0.0"
def arena(name, wname, per, minp):
    teams, spawners, stores = {}, [], []
    for bx, bz, col in BEDS:
        dx, dz = -bx, -bz; d = math.hypot(dx, dz) or 1
        sx, sz = round(bx + dx / d * 4), round(bz + dz / d * 4)
        sy = (surface(sx, sz, BY + 8) or BY) + 1
        yaw = math.degrees(math.atan2(-dx, dz))
        by = BY
        teams[col.title()] = {"isNewColor": True, "color": col, "maxPlayers": per, "actualName": col.title(),
                              "bed": L(bx, by, bz), "spawn": L(sx + .5, sy, sz + .5, yaw)}
        for k in ("bronze", "iron"):
            spawners.append({"location": L(sx + .5, sy, sz + .5), "type": k, "team": col.title()})
        stores.append({"loc": L(sx + 2.5, sy, sz + .5), "parent": "true", "type": "VILLAGER"})
    for (x, y, z) in DIAM + EMER:
        spawners.append({"location": L(x + .5, y + 1, z + .5), "type": "gold"})
    return {"name": name, "pauseCountdown": 20, "gameTime": 2400, "world": wname,
            "pos1": L(-110, 0, -120), "pos2": L(110, 255, 120),
            "specSpawn": L(0.5, 100, 0.5), "lobbySpawn": L(0.5, 151, 0.5), "lobbySpawnWorld": wname,
            "minPlayers": minp, "teams": teams, "spawners": spawners, "stores": stores}
if ex("/plugins/BedWars/arenas/isles.yml"): mv("/plugins/BedWars/arenas/isles.yml", "/plugins/BedWars/isles.yml.off")
for fn, wn, per, mp in (("solo", "bw_solo", 1, 2), ("duo", "bw_duo", 2, 2), ("squad", "bw_squad", 4, 2)):
    wr(f"/plugins/BedWars/arenas/{fn}.yml", yaml.safe_dump(arena(fn.title(), wn, per, mp), sort_keys=False))
say("OK   BedWars arenas Solo/Duo/Squad")

# ============ 5. PvP maps -> datapack functions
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
def top(a, pal, x, zz):
    for y in range(a.shape[0] - 1, -1, -1):
        s = pal[int(a[y, zz, x])].split("[")[0]
        if s not in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:structure_void", "minecraft:barrier") and "leaves" not in s:
            return y
    return None
FUN = "/world/datapacks/lendi/data/lendi/function/"
wr("/world/datapacks/lendi/pack.mcmeta", json.dumps({"pack": {"description": "Lendi SMP maps", "min_format": 121, "max_format": 121}}))
chunkfiles = []; forceloads = []; DUELS = []
def emit(tag, lines):
    for i in range(0, len(lines), 30000):
        n = f"{tag}{i//30000}"; wr(FUN + n + ".mcfunction", "\n".join(lines[i:i+30000]) + "\n"); chunkfiles.append(n)
def fl(x0, z0, x1, z1):
    cx0, cx1, cz0, cz1 = x0 >> 4, x1 >> 4, z0 >> 4, z1 >> 4
    for cx in range(cx0, cx1 + 1, 8):
        forceloads.append((cx * 16, cz0 * 16, min(cx + 7, cx1) * 16 + 15, cz1 * 16 + 15))
def place(name, a, pal, ox, oy, oz, kit_note):
    ln = boxes(a, pal, ox, oy, oz); say("maps", name, "commands:", len(ln))
    emit(name, ln)
    H, Lz, W = a.shape; fl(ox, oz, ox + W, oz + Lz)
    spots = []
    for fx in (0.22, 0.78):
        best = None
        for dx in range(0, 40, 2):
            for sgn in (1, -1):
                x = int(W * fx) + sgn * dx; zz = Lz // 2
                if 0 <= x < W:
                    t = top(a, pal, x, zz)
                    if t is not None and "water" not in pal[int(a[t, zz, x])] and "lava" not in pal[int(a[t, zz, x])]:
                        best = (x, t, zz); break
            if best: break
        spots.append(best or (int(W * fx), H // 2, Lz // 2))
    (x1, y1, z1), (x2, y2, z2) = spots
    DUELS.append((name, (ox + x1 + .5, oy + y1 + 1.0, oz + z1 + .5), (ox + x2 + .5, oy + y2 + 1.0, oz + z2 + .5)))
a, p = maps.sponge("assets/arena.schem"); place("bundle", a, p, 1000, 60, 0, "")
zf = zipfile.ZipFile("assets/ffa.zip"); open("/tmp/ffa.litematic", "wb").write(zf.read([n for n in zf.namelist() if n.endswith(".litematic")][0]))
for arr, pal, pos in maps.litematic("/tmp/ffa.litematic"):
    place("nature", arr, pal, 2000, 60, 0, ""); break
say("map chunk functions:", chunkfiles, "forceloads:", len(forceloads))
# Duels arenas.json
def P(x, y, z, yaw): return {"world": "pvp", "x": x, "y": y, "z": z, "pitch": 0.0, "yaw": yaw}
arenas = [{"name": n, "disabled": False, "kits": [], "positions": {"1": P(*p1, -90.0), "2": P(*p2, 90.0)}} for n, p1, p2 in DUELS]
wr("/plugins/Duels/arenas.json", json.dumps(arenas, indent=2))
# Duels kits
def it(t, n=1): return {"item": {"==": "org.bukkit.inventory.ItemStack", "v": 3955, "type": t, "amount": n}}
def kit(name, icon, inv, arm, off=None):
    return {"name": name, "displayed": {"item": it(icon)["item"]}, "usePermission": False, "arenaSpecific": False, "characteristics": [],
            "items": {"INVENTORY": {str(i): it(*x) for i, x in enumerate(inv)}, "ARMOR": {str(i + 1): it(x) for i, x in enumerate(arm)},
                      "OFFHAND": {"0": it(off or "SHIELD")}}}
inv_slots = lambda lst: {s: v for s, v in lst}
KITS = {}
def addkit(name, icon, inv, arm, off=None):
    k = kit(name, icon, [], arm, off); k["items"]["INVENTORY"] = {str(s): it(*v) for s, v in inv}; KITS[name] = k
addkit("classic", "IRON_SWORD", [(0, ("IRON_SWORD",)), (1, ("BOW",)), (2, ("GOLDEN_APPLE", 4)), (3, ("COOKED_BEEF", 16)), (9, ("ARROW", 24))],
       ["IRON_HELMET", "IRON_CHESTPLATE", "IRON_LEGGINGS", "IRON_BOOTS"])
addkit("diamond", "DIAMOND_SWORD", [(0, ("DIAMOND_SWORD",)), (1, ("BOW",)), (2, ("GOLDEN_APPLE", 8)), (3, ("ENDER_PEARL", 4)), (4, ("COOKED_BEEF", 16)), (9, ("ARROW", 32))],
       ["DIAMOND_HELMET", "DIAMOND_CHESTPLATE", "DIAMOND_LEGGINGS", "DIAMOND_BOOTS"])
addkit("archer", "BOW", [(0, ("STONE_SWORD",)), (1, ("BOW",)), (2, ("GOLDEN_APPLE", 3)), (3, ("COOKED_BEEF", 16)), (9, ("ARROW", 64))],
       ["LEATHER_HELMET", "CHAINMAIL_CHESTPLATE", "LEATHER_LEGGINGS", "LEATHER_BOOTS"], "ARROW")
addkit("uhc", "LAVA_BUCKET", [(0, ("DIAMOND_SWORD",)), (1, ("BOW",)), (2, ("LAVA_BUCKET",)), (3, ("WATER_BUCKET",)), (4, ("COBBLESTONE", 64)), (5, ("GOLDEN_APPLE", 6)), (6, ("COOKED_BEEF", 16)), (9, ("ARROW", 32))],
       ["IRON_HELMET", "DIAMOND_CHESTPLATE", "IRON_LEGGINGS", "IRON_BOOTS"])
addkit("axe", "DIAMOND_AXE", [(0, ("DIAMOND_AXE",)), (1, ("GOLDEN_APPLE", 6)), (2, ("COOKED_BEEF", 16))],
       ["IRON_HELMET", "IRON_CHESTPLATE", "IRON_LEGGINGS", "IRON_BOOTS"])
wr("/plugins/Duels/kits.json", json.dumps(KITS, indent=2))
wr("/plugins/Duels/lobby.json", rd("/plugins/Duels/lobby.json") or "{}")
say("OK   Duels: arenas", len(arenas), "kits", list(KITS))

# ============ 6. DeluxeMenus: bedwars / duels / smp menus
def it2(key, mat, slot, name, lore, cmds, extra=""):
    cs = "".join(f"      - '{x}'\n" for x in cmds)
    ls = "".join(f"      - '{x}'\n" for x in lore)
    return f"  {key}:\n    material: {mat}\n    slot: {slot}\n    display_name: '{name}'\n    lore:\n{ls}    left_click_commands:\n      - '[close]'\n{cs}{extra}"
def menu(title, cmd, size, items):
    return f"menu_title: '{title}'\nopen_command: {cmd}\nregister_command: true\nsize: {size}\nitems:\n" + "".join(items)
bw = menu("&8BedWars", "bwmenu", 27, [
    it2("solo", "RED_BED", 11, "&c&lSolo", ["&7Har team me 1 player", "&7Akele jeeto!"], ["[player] bw join Solo"]),
    it2("duo", "BLUE_BED", 13, "&9&lDuo", ["&7Har team me 2 players", "&7Dost ke saath khelo"], ["[player] bw join Duo"]),
    it2("squad", "LIME_BED", 15, "&a&lSquad", ["&7Har team me 4 players", "&7Poori team banao"], ["[player] bw join Squad"]),
    it2("leave", "BARRIER", 22, "&cLobby wapas", [], ["[player] spawn"])])
du = menu("&8PvP Duels", "duelsmenu", 27, [
    it2("q", "DIAMOND_SWORD", 11, "&b&l1v1 Queue", ["&7Kit chuno aur random", "&7opponent se ladho"], ["[player] queue"]),
    it2("k", "NETHERITE_CHESTPLATE", 13, "&6&lKit Preview", ["&7Kits dekho: classic, diamond,", "&7archer, uhc, axe"], ["[player] kit"]),
    it2("c", "PLAYER_HEAD", 15, "&e&lChallenge Friend", ["&7Command: &f/duel <naam>"], ["[message] &eType: &f/duel <friend ka naam>"]),
    it2("lb", "BARRIER", 22, "&cLobby wapas", [], ["[player] spawn"])])
smp = menu("&8Lendi SMP (Private)", "smp", 27, [
    it2("go", "GRASS_BLOCK", 13, "&a&lSMP World", ["&7Purane dosto ka world", "&7Sirf allowed players"],
        ["[console] execute in minecraft:smp positioned -13 64 20 positioned over motion_blocking run tp %player_name% ~ ~1 ~"],
        "    click_requirement:\n      requirements:\n        perm:\n          type: has permission\n          permission: lendi.smp\n      deny_commands:\n        - '[message] &cYe world sirf allowed players ke liye hai.'\n")])
for n, t in (("bedwars_menu", bw), ("duels_menu", du), ("smp_menu", smp)):
    wr(f"/plugins/DeluxeMenus/gui_menus/{n}.yml", t)
cfgp = "/plugins/DeluxeMenus/config.yml"; cfg = yaml.safe_load(rd(cfgp)) or {}
gm = cfg.setdefault("gui_menus", {})
for n in ("bedwars_menu", "duels_menu", "smp_menu"): gm[n] = {"file": n + ".yml"}
wr(cfgp + ".before-final", rd(cfgp) or ""); wr(cfgp, yaml.safe_dump(cfg, sort_keys=False))
say("OK   DeluxeMenus: bedwars_menu duels_menu smp_menu")

# PrismSpawn compass -> menus
ss = "/plugins/PrismSpawn/menus/selector.yml"
sub(ss, r"command:bw join Isles", "command:bwmenu"); sub(ss, r"command:queue", "command:duelsmenu")

# ============ 7. FancyNpcs: poses off; skins, scale, actions, new smp npc
fp = "/plugins/FancyNpcs/npcs.yml"; data = yaml.safe_load(rd(fp)); npcs = data["npcs"]
SK = {"survival": ("Dream", "<green><bold>Survival"), "lifesteal": ("Sapnap", "<red><bold>Lifesteal"), "oneblock": ("jeb_", "<yellow><bold>OneBlock"),
      "skyblock": ("GeorgeNotFound", "<aqua><bold>SkyBlock"), "bedwars": ("CaptainSparklez", "<dark_red><bold>BedWars"),
      "duels": ("Technoblade", "<gold><bold>PvP Duels")}
ACT = {"bedwars": "bwmenu", "duels": "duelsmenu"}
ids = {}
for k, v in npcs.items():
    n = v["name"]; ids[n] = k
    if n in SK:
        v["skin"] = {"identifier": SK[n][0], "variant": "AUTO", "mirrorSkin": False}
        v["scale"] = 2.0; v["visibility_distance"] = 200; v["turnToPlayer"] = True
        if n in ACT: v["actions"] = {"ANY_CLICK": {"1": {"action": "player_command", "value": ACT[n]}}}
if "smp" not in ids:
    import uuid, copy
    base = copy.deepcopy(npcs[ids["skyblock"]]); base["name"] = "smp"; base["displayName"] = "<light_purple><bold>Lendi SMP"
    base["location"]["x"] = -14.5; base["skin"] = {"identifier": "Skeppy", "variant": "AUTO", "mirrorSkin": False}
    base["actions"] = {"ANY_CLICK": {"1": {"action": "player_command", "value": "smp"}}}
    npcs[str(uuid.uuid4())] = base
# spread NPCs on a wider arc (every 4 blocks)
order = ["smp", "survival", "lifesteal", "oneblock", "skyblock", "bedwars", "duels"]
for i, n in enumerate(order):
    for v in npcs.values():
        if v["name"] == n: v["location"]["x"] = -12.0 + 4.0 * i + .5
wr(fp + ".before-final", rd(fp)); wr(fp, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
say("OK   FancyNpcs updated")
# GriefPrevention: PvP protection off
for gp in ("/plugins/GriefPrevention/config.yml", "/plugins/GriefPreventionData/config.yml"):
    t = rd(gp)
    if t:
        say("GP file", gp, [l.strip() for l in t.splitlines() if "pvp" in l.lower()][:12])
        t2 = re.sub(r"(?mi)^(\s*ProtectFreshSpawns:).*$", r"\1 false", t); t2 = re.sub(r"(?mi)^(\s*PvP\.ProtectFreshSpawns:).*$", r"\1 false", t2)
        if t2 != t: wr(gp, t2); say("OK   GP ProtectFreshSpawns off")
json.dump({"chunkfiles": chunkfiles, "forceloads": forceloads}, open("plan.json", "w"))
say("FILES DONE")
