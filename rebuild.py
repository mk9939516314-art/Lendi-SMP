"""Lendi SMP - FULL REBUILD from zero on the new node (paid40). Runs before final30.py.
Everything is logged stage by stage. Nothing here touches the host beyond this one server."""
import os, re, io, sys, json, time, glob, gzip, math, struct, socket, zipfile, hashlib, uuid, tempfile, zlib, traceback, importlib.util
import yaml, nbtlib
import sf, mcsetup as M

M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
HOST = "paid40.skilloraclouds.com"; GPORT = 20055
c = sf.connect()
RESULT = {}
DM = "/world/dimensions/minecraft/"

def say(*a): print(*a, flush=True)
ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x]
def stage(name):
    def deco(f):
        if ONLY and not any(name.startswith(o) for o in ONLY): return f
        say(f"\n##### STAGE {name} #####")
        try: f(); RESULT[name] = "OK"; say(f"##### {name}: OK")
        except Exception: RESULT[name] = "FAIL"; say(f"##### {name}: FAIL\n" + traceback.format_exc())
        return f
    return deco
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def rdb(p):
    try:
        with c.open(p, "rb") as f: return f.read()
    except Exception: return None
_mk = set()
def mk(p):
    cur = ""
    for part in p.strip("/").split("/"):
        cur += "/" + part
        if cur in _mk: continue
        try: c.stat(cur)
        except IOError: c.mkdir(cur)
        _mk.add(cur)
def wr(p, data):
    mk(os.path.dirname(p))
    with c.open(p, "wb") as f:
        f.set_pipelined(True); f.write(data if isinstance(data, bytes) else data.encode())
def ex(p):
    try: c.stat(p); return True
    except IOError: return False
def sub(p, pat, rep, flags=re.M):
    t = rd(p)
    if t is None: say("SKIP missing", p); return
    n = re.sub(pat, rep, t, flags=flags)
    if n != t: wr(p, n); say("OK   edit", p, "|", pat[:40])
    else: say("--   no change", p, "|", pat[:40])
def log(): return rd("/logs/latest.log") or ""
def cmd(x, w=3):
    say("  >", x); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
def stop():
    try: st = M.state()
    except Exception as e: say("panel unreachable (%s) - assuming server offline" % str(e)[:40]); return
    if st != "offline":
        M.power("stop"); t = time.time()
        while time.time() - t < 180 and M.state() != "offline": time.sleep(4)
        if M.state() != "offline": M.power("kill"); time.sleep(10)
    say("server offline")
def start(timeout=600):
    M.power("start"); t = time.time()
    while time.time() - t < timeout:
        time.sleep(8)
        try:
            L = log()
            if "Done (" in L and M.state() == "running": time.sleep(20); say("server up"); return
        except Exception: pass
    say("---- LOG TAIL ----"); say("\n".join(log().splitlines()[-60:]))
    raise RuntimeError("server did not finish starting")
def logs_since(mark, pat=r"ERROR|WARN|Exception|Could not|Failed|Unknown|Incorrect|Done \(|Imported|imported|Created|Geyser|Started|arena|Arena|BedWars|LendiCore|NPC|Npc"):
    L = log()[mark:]
    return [l[:230] for l in L.splitlines() if re.search(pat, l) and "FancyLogger" not in l and "Via" not in l]
def off(n):
    h = bytearray(hashlib.md5(("OfflinePlayer:" + n).encode()).digest()); h[6] = (h[6] & 15) | 0x30; h[8] = (h[8] & 0x3f) | 0x80
    return str(uuid.UUID(bytes=bytes(h)))

try: say("=== REBUILD start; state:", M.state(), "===")
except Exception as e: say("=== REBUILD start; PANEL UNREACHABLE:", str(e)[:60], "- file-only stages ===")

# ---------------------------------------------------------------- 0 sanity
@stage("0-sanity")
def _():
    say("root files:", sorted(c.listdir("/")))
    say("server.properties:", rd("/server.properties"))
    stop()

# ---------------------------------------------------------------- 1 jar + props
@stage("1-paper-jar")
def _():
    spec = importlib.util.spec_from_file_location("ip", "install-paper-26.3.py"); ip = importlib.util.module_from_spec(spec); spec.loader.exec_module(ip)
    fn, jar, h, b = ip.official_paper(); wr("/server.jar", jar)
    assert c.stat("/server.jar").st_size == len(jar), "jar size mismatch"
    say("OK server.jar", fn, len(jar), "build", b)

@stage("2-properties")
def _():
    wr("/eula.txt", "eula=true\n")
    p = rd("/server.properties") or ""
    for k, v in [("server-port", GPORT), ("level-name", "world"), ("level-type", "minecraft\\:normal"), ("online-mode", "false"),
                 ("motd", "Lendi SMP"), ("allow-flight", "true"), *M.PROPS.items()]:
        p = M.setprop(p, k, v)
    wr("/server.properties", p); say(p)

# ---------------------------------------------------------------- 3 plugins
G = M.G
def hangar_ver(slug, ver):
    d = json.loads(M.http(f"https://hangar.papermc.io/api/v1/projects/{slug}/versions/{ver}"))
    return M.http(d["downloads"]["PAPER"]["downloadUrl"])
@stage("3-plugins")
def _():
    mk("/plugins/BentoBox/addons")
    skip = {"Floodgate", "Duels", "GrimAC", "CoreProtect", "ViaVersion", "ScreamingBedWars"}
    fails = []
    for name, folder, sources in M.PLUGINS:
        if name in skip: continue
        try: blob = M.fetch(sources); assert blob[:2] == b"PK", "not a jar"; wr(f"{folder}/{name}.jar", blob); say("OK  ", name, len(blob))
        except Exception as e: fails.append(name); say("FAIL", name, str(e)[:120])
    try: blob = hangar_ver("ViaVersion", "5.12.4")
    except Exception as e:
        say("ViaVersion 5.12.4 unavailable:", e); blob = M.fetch([(M.modrinth, "viaversion"), (M.hangar, "ViaVersion")])
    wr("/plugins/ViaVersion.jar", blob); say("OK   ViaVersion", len(blob))
    try:
        req = __import__("urllib.request").request.Request("https://hangar.papermc.io/api/v1/projects/ScreamingBedWars/versions/0.2.45/PAPER/download", headers={"User-Agent": "Mozilla/5.0"})
        bw = __import__("urllib.request").request.urlopen(req, timeout=90).read(); assert bw[:2] == b"PK" and len(bw) > 500000
    except Exception as e:
        say("BedWars 0.2.45 fail:", e); bw = M.fetch([(M.modrinth, "screaming-bedwars"), (M.hangar, "ScreamingBedWars")])
    wr("/plugins/BedWars.jar", bw); say("OK   BedWars", len(bw))
    wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); say("OK   LendiCore")
    say("plugins missing:", fails)

# ---------------------------------------------------------------- 4 first start (generates configs + main world)
@stage("4-first-start")
def _():
    wr("/world/datapacks/lendi/pack.mcmeta", json.dumps({"pack": {"description": "Lendi SMP maps", "min_format": 121, "max_format": 121}}))
    mark = len(log()); start(); time.sleep(30)
    say("\n".join(logs_since(0)[-80:])); stop()
    say("plugins dir:", sorted(c.listdir("/plugins")))

# ---------------------------------------------------------------- 5 worlds' files (server off)
@stage("5a-lobby-files")
def _():
    z = zipfile.ZipFile(glob.glob("*Red_Spawn*.zip")[0]); pre = "files for 1.21.11+/world/region/"; n = 0
    for nm in z.namelist():
        if nm.startswith(pre) and nm.endswith(".mca"): wr(DM + "lobby/region/" + nm.rsplit("/", 1)[1], z.read(nm)); n += 1
    assert n == 4, n; say("OK lobby regions", n)

@stage("5b-bedwars-worlds-and-arenas")
def _():
    import math as m
    bz = zipfile.ZipFile("assets/bw.zip")
    regs = {n: bz.read(n) for n in bz.namelist() if "/region/" in n and n.endswith(".mca")}
    for w in ("bw_solo", "bw_duo", "bw_squad"):
        if os.environ.get("SKIP_REGIONS"): break
        for n, b in regs.items(): wr(DM + w + "/region/" + n.rsplit("/", 1)[1], b)
        say("OK  ", w, "regions", len(regs))
    CH = {}
    for n, d in regs.items():
        for i in range(1024):
            o = struct.unpack(">I", b"\0" + d[i*4:i*4+3])[0]
            if not o: continue
            p = o * 4096; ln = struct.unpack(">I", d[p:p+4])[0]
            if d[p+4] != 2: continue
            ch = nbtlib.File.parse(io.BytesIO(zlib.decompress(d[p+5:p+4+ln])))
            ch = ch.get("") or ch; ch = ch["Level"] if "Level" in ch else ch
            CH[(int(ch["xPos"]), int(ch["zPos"]))] = ch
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
    SECS = {k: {int(sc["Y"]): bytes(b & 255 for b in sc["Blocks"]) for sc in ch["Sections"]} for k, ch in CH.items()}
    def bid(x, y, z):
        sc = SECS.get((x >> 4, z >> 4))
        if sc is None: return -1
        sec = sc.get(y >> 4)
        return 0 if sec is None else sec[((y & 15) << 8) | ((z & 15) << 4) | (x & 15)]
    NOSOLID = {0, 8, 9, 10, 11, 31, 37, 38, 50, 171, 78, 175, 106, 65, 66, 27, 28, 55, 69, 70, 72, 77, 131, 143, 6, -1}
    def house_cells(bx, bz):
        out = []
        for x in range(bx - 26, bx + 27):
            for z in range(bz - 26, bz + 27):
                if 8 <= m.hypot(x - bx, z - bz) <= 24 and bid(x, 74, z) == 0 and bid(x, 75, z) == 0 and bid(x, 73, z) not in NOSOLID \
                   and any(bid(x, 75 + k, z) not in NOSOLID | {18, 161, 17, 162} for k in range(6, 16)): out.append((x, z))
        return out
    BEDS = [(34, -45, "RED"), (-38, -45, "BLUE"), (-36, 41, "GREEN"), (36, 41, "YELLOW"), (0, 77, "CYAN"), (-2, -82, "PINK")]
    BY = 73; DIAM = [(41, 71, -1), (0, 71, 40), (-2, 71, -44), (-41, 71, -1)]; EMER = [(-16, 69, 0), (12, 70, 5), (0, 71, 10), (-1, 70, -12)]
    def L(x, y, z, yaw=0): return f"{float(x)};{float(y)};{float(z)};{float(yaw)};0.0"
    def arena(name, wname, per, minp):
        teams, spawners, stores = {}, [], []
        for bx, bz, col in BEDS:
            dx, dz = -bx, -bz; d = m.hypot(dx, dz) or 1
            sx, sz = round(bx + dx / d * 4), round(bz + dz / d * 4)
            sy = (surface(sx, sz, BY + 8) or BY) + 1; yaw = m.degrees(m.atan2(-dx, dz))
            teams[col.title()] = {"isNewColor": True, "color": col, "maxPlayers": per, "actualName": col.title(), "bed": L(bx, BY, bz), "spawn": L(sx + .5, sy, sz + .5, yaw)}
            hc = house_cells(bx, bz)
            if hc:
                cx_ = sum(c_[0] for c_ in hc) / len(hc); cz_ = sum(c_[1] for c_ in hc) / len(hc)
                st = min(hc, key=lambda c_: (c_[0] - cx_) ** 2 + (c_[1] - cz_) ** 2)
                sp = min((c_ for c_ in hc if m.hypot(c_[0] - st[0], c_[1] - st[1]) >= 3), key=lambda c_: abs(m.hypot(c_[0] - st[0], c_[1] - st[1]) - 3.2), default=st)
                say("  house", col, "store", st, "spawner", sp, "cells", len(hc))
                for k in ("iron", "gold"): spawners.append({"location": L(sp[0] + .5, BY + 1, sp[1] + .5), "type": k, "team": col.title()})
                stores.append({"loc": L(st[0] + .5, BY + 1, st[1] + .5, m.degrees(m.atan2(-(bx - st[0]), bz - st[1]))), "parent": "true", "type": "VILLAGER"})
            else:
                for k in ("iron", "gold"): spawners.append({"location": L(sx + .5, sy, sz + .5), "type": k, "team": col.title()})
                stores.append({"loc": L(sx + 2.5, sy, sz + .5), "parent": "true", "type": "VILLAGER"})
        for (x, y, z) in DIAM: spawners.append({"location": L(x + .5, y + 1, z + .5), "type": "diamond"})
        for (x, y, z) in EMER: spawners.append({"location": L(x + .5, y + 1, z + .5), "type": "emerald"})
        return {"name": name, "pauseCountdown": 20, "gameTime": 2400, "world": wname, "pos1": L(-110, 0, -120), "pos2": L(110, 255, 120),
                "specSpawn": L(0.5, 100, 0.5), "lobbySpawn": L(0.5, 151, 0.5), "lobbySpawnWorld": wname, "minPlayers": minp, "teams": teams, "spawners": spawners, "stores": stores}
    for fn, wn, per in (("solo", "bw_solo", 1), ("duo", "bw_duo", 2), ("squad", "bw_squad", 4)):
        wr(f"/plugins/BedWars/arenas/{fn}.yml", yaml.safe_dump(arena(fn.title(), wn, per, 2), sort_keys=False))
    say("OK BedWars arenas Solo/Duo/Squad")

@stage("5c-smp-world")
def _():
    z = zipfile.ZipFile("world2.zip"); n = 0
    maps = {"overworld": "smp", "the_nether": "smp_nether", "the_end": "smp_the_end"}
    for name in z.namelist():
        if name.endswith("/") or name.endswith("session.lock"): continue
        for src, dst in maps.items():
            pre = f"world2/dimensions/minecraft/{src}/"
            if name.startswith(pre): wr(DM + dst + "/" + name[len(pre):], z.read(name)); n += 1
    say("OK smp dimension files:", n)
    wr("/smp-level-backup.dat", z.read("world2/level.dat"))

@stage("5d-configs")
def _():
    # server-level tuning
    def tune(path, changes):
        t = rd(path)
        data = (yaml.safe_load(t) if t else None) or {}
        wr(path, yaml.safe_dump(M.merge(data, changes), sort_keys=False, allow_unicode=True)); say("OK   tuned", path)
    tune("/bukkit.yml", M.BUKKIT); tune("/spigot.yml", M.SPIGOT); tune("/config/paper-world-defaults.yml", M.PAPER)
    ip = socket.gethostbyname(HOST)
    for gp in ("/plugins/GriefPreventionData/config.yml", "/plugins/GriefPrevention/config.yml"):
        if ex(gp):
            tune(gp, {"GriefPrevention": {"Claims": {"Mode": M.CLAIMS}}})
            sub(gp, r"(?mi)^(\s*ProtectFreshSpawns:).*$", r"\1 false")
    g = "/plugins/Geyser-Spigot/config.yml"
    tune(g, {"bedrock": {"port": GPORT, "clone-remote-port": False, "transport": "nethernet",
                         "signaling": {"mode": "builtin", "advertise-addresses": [f"{ip}:{GPORT}"]}}})
    sub(g, r"^(\s*)auth-type:.*$", r"\1auth-type: offline"); sub(g, r"^(\s*)primary-motd:.*$", r"\1primary-motd: Lendi SMP")
    sub(g, r"^(\s*)secondary-motd:.*$", r"\1secondary-motd: Java + Bedrock"); sub(g, r"^(\s*)server-name:.*$", r"\1server-name: Lendi SMP")
    sub("/plugins/FancyNpcs/config.yml", r"^visibility_distance:\s*\d+", "visibility_distance: 200")
    sub("/plugins/FancyNpcs/config.yml", r"^turn_to_player_distance:\s*\d+", "turn_to_player_distance: 12")
    mvc = "/plugins/Multiverse-Core/config.yml"
    sub(mvc, r"^(\s*)enable-join-destination:.*$", r"\1enable-join-destination: true"); sub(mvc, r"^(\s*)join-destination:.*$", r"\1join-destination: 'w:lobby'")
    sub(mvc, r"(?m)^(\s*)enforce-access:.*$", r"\1enforce-access: true")
    # PrismSpawn: lobby world + spawn + compass menu
    p = "/plugins/PrismSpawn/config.yml"; t = rd(p)
    t = re.sub(r"(?m)^worlds: \[\]\s*$", "worlds:\n- lobby", t)
    t = re.sub(r"(?m)^spawn: \{\}\s*$", "spawn:\n  world: lobby\n  x: 0.5\n  y: 100.0\n  z: 0.5\n  yaw: 180.0\n  pitch: 0.0", t); wr(p, t)
    def item(slot, mat, name, color, lore, actions):
        a = "\n".join(f"    - {x}" for x in actions)
        return (f"  '{slot}':\n    item:\n      ==: org.bukkit.inventory.ItemStack\n      DataVersion: 5023\n      id: minecraft:{mat}\n      count: 1\n      components:\n"
                f"        minecraft:lore: '[{{color:\"gray\",italic:0b,text:\"{lore}\"}},{{italic:0b,text:\"\"}},{{color:\"yellow\",italic:0b,text:\"» Click to join\"}}]'\n"
                f"        minecraft:custom_name: '{{bold:1b,color:\"{color}\",italic:0b,text:\"{name}\"}}'\n      schema_version: 1\n    actions:\n{a}\n    player-head: false\n")
    modes = [(10, "grass_block", "Survival", "green", "Classic survival.", ["close", "console:lendigo %player% survival"]),
             (11, "redstone", "Lifesteal", "red", "Steal hearts, survive.", ["close", "console:lendigo %player% lifesteal"]),
             (12, "oak_log", "OneBlock", "yellow", "One block, endless.", ["close", "command:ob"]),
             (14, "oak_sapling", "SkyBlock", "aqua", "Your own sky island.", ["close", "command:island"]),
             (15, "red_bed", "BedWars", "dark_red", "Break beds, win.", ["close", "command:bwmenu"]),
             (16, "iron_sword", "PvP Duels", "gold", "1v1, 2v2 and queue.", ["close", "command:duelsmenu"]),
             (22, "ender_pearl", "Spawn", "white", "Back to the lobby spawn.", ["close", "spawn"])]
    sp = "/plugins/PrismSpawn/menus/selector.yml"; old = rd(sp); head = old.split("items:")[0]
    wr(sp, head + "items:\n" + "".join(item(*m_) for m_ in modes)); say("OK compass menu")
    # Multiverse-Inventories groups
    grp = {"groups": {}}
    for n_, b_ in (("survival", "survival"), ("lifesteal", "lifesteal"), ("oneblock", "oneblock_world"), ("skyblock", "bskyblock_world")):
        grp["groups"][n_] = {"worlds": [b_, b_ + "_nether", b_ + "_the_end"], "shares": ["all", "last_location"] if n_ in ("survival", "lifesteal") else ["all"]}
    grp["groups"]["hub"] = {"worlds": ["lobby", "bedwars", "bw_solo", "bw_duo", "bw_squad", "pvp"], "shares": ["all"]}
    grp["groups"]["smp"] = {"worlds": ["smp", "smp_nether", "smp_the_end", "world", "world_nether", "world_the_end"], "shares": ["all", "last_location", "bed_spawn"]}
    wr("/plugins/Multiverse-Inventories/groups.yml", yaml.safe_dump(grp, sort_keys=False)); say("OK MVI groups")
    # LifeSteal base
    wr("/plugins/EzLifesteal/lifesteal-worlds.yml", M.LIFE)
    # DeluxeMenus
    def it2(key, mat, slot, name, lore, cmds):
        cs = "".join(f"      - '{x}'\n" for x in cmds); ls = "".join(f"      - '{x}'\n" for x in lore)
        return f"  {key}:\n    material: {mat}\n    slot: {slot}\n    display_name: '{name}'\n    lore:\n{ls}    left_click_commands:\n      - '[close]'\n{cs}"
    def menu(title, cmd_, size, items): return f"menu_title: '{title}'\nopen_command: {cmd_}\nregister_command: true\nsize: {size}\nitems:\n" + "".join(items)
    D = "/plugins/DeluxeMenus/gui_menus/"
    modes_m = menu("&8Mode chuno", "modes", 27, [
        it2("survival", "GRASS_BLOCK", 10, "&aSurvival", [], ["[console] lendigo %player_name% survival"]),
        it2("lifesteal", "REDSTONE", 11, "&cLifesteal", [], ["[console] lendigo %player_name% lifesteal"]),
        it2("oneblock", "OAK_LOG", 13, "&eOneBlock", [], ["[player] ob"]), it2("skyblock", "OAK_SAPLING", 14, "&bSkyBlock", [], ["[player] island"]),
        it2("bedwars", "RED_BED", 15, "&4BedWars", [], ["[player] bwmenu"]), it2("duels", "IRON_SWORD", 16, "&6PvP Duels", [], ["[player] duelsmenu"]),
        it2("lobby", "NETHER_STAR", 22, "&fLobby", [], ["[console] mv tp %player_name% w:lobby"])])
    wr(D + "modes.yml", modes_m)
    bw = menu("&8BedWars", "bwmenu", 27, [
        it2("solo", "RED_BED", 11, "&c&lSolo", ["&7Har team me 1 player", "&7Akele jeeto!"], ["[player] bw join Solo"]),
        it2("duo", "BLUE_BED", 13, "&9&lDuo", ["&7Har team me 2 players", "&7Dost ke saath khelo"], ["[player] bw join Duo"]),
        it2("squad", "LIME_BED", 15, "&a&lSquad", ["&7Har team me 4 players", "&7Poori team banao"], ["[player] bw join Squad"]),
        it2("leave", "BARRIER", 22, "&cLobby wapas", [], ["[player] spawn"])])
    wr(D + "bedwars_menu.yml", bw)
    def go(n, title, mat, world):
        return (f"menu_title: '&8{title}'\nopen_command: {n}\nregister_command: true\nsize: 9\nitems:\n  go:\n    material: {mat}\n    slot: 4\n    display_name: '&a&l{title}'\n"
                f"    left_click_commands:\n      - '[close]'\n      - '[console] lendigo %player_name% {world}'\n")
    wr(D + "go_survival.yml", go("go_survival", "Survival", "GRASS_BLOCK", "survival")); wr(D + "go_lifesteal.yml", go("go_lifesteal", "Lifesteal", "REDSTONE_BLOCK", "lifesteal"))
    # placeholders that final30 rewrites/detaches (duels_menu, smp_menu)
    wr(D + "duels_menu.yml", menu("&8PvP Duels", "duelsmenu", 27, [it2("q", "DIAMOND_SWORD", 11, "&b&l1v1 Queue", [], ["[player] queue"])]))
    wr(D + "smp_menu.yml", "menu_title: '&8Lendi SMP'\nopen_command: smp\nregister_command: true\nsize: 9\nitems:\n  go:\n    material: GRASS_BLOCK\n    slot: 4\n    display_name: '&aSMP'\n")
    cfgp = "/plugins/DeluxeMenus/config.yml"; cfg = yaml.safe_load(rd(cfgp) or "") or {}
    gm = cfg.setdefault("gui_menus", {})
    for n_ in ("modes", "bedwars_menu", "go_survival", "go_lifesteal", "duels_menu", "smp_menu"): gm[n_] = {"file": n_ + ".yml"}
    wr(cfgp, yaml.safe_dump(cfg, sort_keys=False))
    say("OK DeluxeMenus menus")

# ---------------------------------------------------------------- 6 player data (server off)
@stage("6-player-data")
def _():
    z = zipfile.ZipFile("world2.zip"); PD = "/world/players/data/"; mk(PD); n = 0
    data = {nm.rsplit("/", 1)[1]: z.read(nm) for nm in z.namelist() if nm.startswith("world2/players/data/") and nm.endswith(".dat")}
    for f, b in data.items(): wr(PD + f, b); n += 1
    say("OK world2 player files:", n)
    def load(raw):
        p = tempfile.mktemp(); open(p, "wb").write(raw); return nbtlib.load(p)
    def put(name_uuid, nbt):
        o = tempfile.mktemp(); nbt.save(o, gzipped=True); wr(PD + name_uuid + ".dat", open(o, "rb").read())
    # RedshotOG (+ second profile), as in the live server before
    for src, dst in (("144f8ef5-651a-39ec-8f03-154425c43eb5", "f8847e71-5e87-3398-a509-4846463ebf39"), ("7ee8daa5-47ba-3e78-b1c1-353fe9aeac60", "627b3982-ae39-34e1-b0a8-7aa5c7e8a798")):
        if src + ".dat" in data: wr(PD + dst + ".dat", data[src + ".dat"]); say("OK old data ->", dst)
    # Spiderxswastik: inventory from 7ee8daa5, standing at smp spawn
    s = load(data["7ee8daa5-47ba-3e78-b1c1-353fe9aeac60.dat"])
    s["Dimension"] = nbtlib.tag.String("minecraft:smp")
    s["Pos"] = nbtlib.tag.List[nbtlib.tag.Double]([nbtlib.tag.Double(1.5), nbtlib.tag.Double(68.0), nbtlib.tag.Double(-57.5)])
    for nm in ("Spiderxswastik", "spiderXswastik"): put(off(nm), s)
    say("OK Spider inventory", len(s["Inventory"]))
    # void21738: candidate with totems in ender chest
    cands = []
    for f, raw in data.items():
        if f.startswith(("144f8ef5", "f8847e71", "00000000")): continue
        try:
            n_ = load(raw); ids = lambda k: [str(i.get("id", "")) for i in n_.get(k, [])]
            ec, inv = ids("EnderItems"), ids("Inventory")
            if any("totem" in x for x in ec): cands.append((f, len(inv), len(ec), sum("diamond" in x or "netherite" in x for x in inv + ec)))
        except Exception: pass
    if cands:
        pick = max(cands, key=lambda x: (x[3], x[1] + x[2]))[0]; say("void21738 pick", pick)
        v = load(data[pick]); v["Dimension"] = nbtlib.tag.String("minecraft:smp")
        v["Pos"] = nbtlib.tag.List[nbtlib.tag.Double]([nbtlib.tag.Double(1.5), nbtlib.tag.Double(68.0), nbtlib.tag.Double(-57.5)])
        put(off("void21738"), v); say("OK void21738 data")
    else: say("no void21738 candidate")

# ---------------------------------------------------------------- 7 start: worlds, lobby, gamerules
@stage("7-worlds-and-lobby")
def _():
    mark = len(log()); start()
    for x in ["mv import lobby normal --generator VoidGen --no-adjust-spawn"]: cmd(x, 20)
    cmd("mv setspawn lobby:0.5,101,0.5,180,0 --unsafe", 4)
    for s_ in ["set pvp false", "set difficulty peaceful", "set gamemode adventure"]: cmd("mv modify lobby " + s_, 3)
    for w in ("survival", "lifesteal"):
        for suf, env in (("", "normal"), ("_nether", "nether"), ("_the_end", "the_end")):
            cmd(f"mv create {w}{suf} {env}", 25); cmd(f"mv modify {w}{suf} set difficulty " + ("hard" if w == "lifesteal" else "normal"), 3)
    for w in ("bw_solo", "bw_duo", "bw_squad"): cmd(f"mv import {w} normal -g VoidGen --skip-folder-check", 15)
    cmd("mv import smp normal --skip-folder-check", 25); cmd("mv import smp_nether nether --skip-folder-check", 20); cmd("mv import smp_the_end the_end --skip-folder-check", 20)
    cmd("gamerule max_command_sequence_length 2000000", 3)
    for w in ("lobby", "bw_solo", "bw_duo", "bw_squad"): cmd(f"mv modify {w} set respawn-world lobby", 3)
    for x in ["execute in minecraft:lobby run time set day", "execute in minecraft:lobby run weather clear", "execute in minecraft:lobby run gamerule advance_time false",
              "execute in minecraft:lobby run gamerule spawn_mobs false"] + [f"execute in minecraft:lobby run kill @e[type=minecraft:{t}]" for t in ("cow", "pig", "sheep", "chicken")]: cmd(x, 3)
    for w in ("bw_solo", "bw_duo", "bw_squad"):
        cmd(f"execute in minecraft:{w} run forceload add 0 0", 5)
        cmd(f"execute in minecraft:{w} run fill -4 150 -4 4 150 4 minecraft:white_stained_glass", 3)
        cmd(f"execute in minecraft:{w} run fill -5 151 -5 5 153 5 minecraft:glass hollow", 3)
        cmd(f"execute in minecraft:{w} run fill -4 151 -4 4 152 4 minecraft:air", 3)
        cmd(f"execute in minecraft:{w} run gamerule spawn_mobs false", 3)
    cmd("execute in minecraft:smp positioned -13 64 20 positioned over motion_blocking run setworldspawn ~ ~ ~", 4)
    cmd('datapack enable "file/lendi"', 5)
    for x in ("mv list", "bw list", "plugins", "datapack list"): cmd(x, 4)
    say("\n".join(logs_since(mark)[-200:]))
    wy = rd("/plugins/Multiverse-Core/worlds.yml") or ""
    for w in ("lobby", "survival", "lifesteal", "bw_solo", "bw_duo", "bw_squad", "smp", "smp_nether", "smp_the_end"):
        say(("OK    world registered: " if re.search(rf"(?m)^\s*(minecraft:)?{w}:", wy) or w in wy else "MISSING world: ") + w)

# ---------------------------------------------------------------- 7b lobby fix (import needs --skip-folder-check)
@stage("7b-lobby-fix")
def _():
    if M.state() == "offline": start()
    mark = len(log())
    cmd("mv import lobby normal --generator VoidGen --no-adjust-spawn --skip-folder-check", 25)
    cmd("mv setspawn lobby:0.5,101,0.5,180,0 --unsafe", 4)
    for s_ in ["set pvp false", "set difficulty peaceful", "set gamemode adventure", "set respawn-world lobby"]: cmd("mv modify lobby " + s_, 3)
    for w in ("bw_solo", "bw_duo", "bw_squad"): cmd(f"mv modify {w} set respawn-world lobby", 3)
    for x in ["execute in minecraft:lobby run time set day", "execute in minecraft:lobby run weather clear", "execute in minecraft:lobby run gamerule advance_time false",
              "execute in minecraft:lobby run gamerule spawn_mobs false"] + [f"execute in minecraft:lobby run kill @e[type=minecraft:{t}]" for t in ("cow", "pig", "sheep", "chicken")]: cmd(x, 3)
    cmd("mv list", 4); L = log()[mark:]; say("\n".join(l[:200] for l in L.splitlines() if re.search(r"lobby|Error|ERROR", l))[:2500])
    assert re.search(r"lobby - NORMAL", L), "lobby world not loaded"

@stage("7c-datapack-dirs")
def _():
    mk("/world/datapacks/lendi/data/lendi/function"); say("OK function dir")

# ---------------------------------------------------------------- 8 NPCs
@stage("8-npcs")
def _():
    NP = [("smp", "<light_purple><bold>Lendi SMP", "Skeppy", "smp"), ("survival", "<green><bold>Survival", "Dream", "go_survival"),
          ("lifesteal", "<red><bold>Lifesteal", "Sapnap", "go_lifesteal"), ("oneblock", "<yellow><bold>OneBlock", "jeb_", "ob"),
          ("skyblock", "<aqua><bold>SkyBlock", "GeorgeNotFound", "island"), ("bedwars", "<dark_red><bold>BedWars", "CaptainSparklez", "bwmenu"),
          ("duels", "<gold><bold>PvP Duels", "Technoblade", "duelsmenu")]
    for i, (n_, title, skin, act) in enumerate(NP):
        x = -12.0 + 4.0 * i + .5
        cmd(f"npc create {n_} --location {x} 99 -8.5 --world lobby", 3); cmd(f"npc displayname {n_} {title}", 2); cmd(f"npc turn_to_player {n_} true", 2)
    cmd("npc save", 4); cmd("npc list", 4); stop()
    fp = "/plugins/FancyNpcs/npcs.yml"; raw = rd(fp); wr(fp + ".before-rebuild", raw or ""); data = yaml.safe_load(raw)
    npcs = data["npcs"]; meta = {n_: (skin, act) for n_, t, skin, act in NP}; found = set()
    for k, v in npcs.items():
        n_ = v["name"]
        if n_ in meta:
            found.add(n_); skin, act = meta[n_]; a = {"1": {"action": "player_command", "value": act}}
            v["skin"] = {"identifier": skin, "variant": "AUTO", "mirrorSkin": False}; v["scale"] = 2.0; v["visibility_distance"] = 200; v["turnToPlayer"] = True
            v["actions"] = {"ANY_CLICK": dict(a), "RIGHT_CLICK": dict(a), "LEFT_CLICK": dict(a)}; v["interactionCooldown"] = 1.0
    assert found == set(meta), f"NPCs missing: {set(meta) - found}"
    wr(fp, yaml.safe_dump(data, sort_keys=False, allow_unicode=True)); say("OK NPCs configured:", sorted(found))

# ---------------------------------------------------------------- 9 final boot + verify
@stage("9-boot-verify")
def _():
    mark = len(log()); start()
    for x in ("mv list", "bw list", "npc list", "plugins"): cmd(x, 4)
    say("\n".join(logs_since(mark, r"ERROR|Exception|Could not|Failed|Done \(|Geyser|Started|Registered|LendiCore|Arena|arena|NPC|Npc")[-120:]))
    L = log()
    say("GEYSER:", [l[:200] for l in L.splitlines() if "Geyser" in l and ("Started" in l or "port" in l.lower() or "ERROR" in l)][-6:])

say("\n=== REBUILD SUMMARY ===")
for k, v in RESULT.items(): say(f"  {v:5} {k}")
sys.exit(1 if any(v == "FAIL" for v in RESULT.values()) else 0)
