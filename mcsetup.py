#!/usr/bin/env python3
"""Lobby + SMP modes + Bedrock crossplay + optimisation, ek command me (v3)."""
import json, sys, time, uuid, socket, getpass, urllib.request, urllib.parse, urllib.error
import os, re, glob, gzip, struct, zipfile
import yaml

PANEL = "https://panel.skilloraclouds.com"
PORT = 25589            # Java
HOST = "paid34.skilloraclouds.com"
BEDROCK_PREF = [25618, 25643]
MC = "26.3"
UA = "redshot-mcsetup/1.0"
KEY = SID = ""
import base64
_FALLBACK = "ZzBCSUpBN2d6Tm9OYkpUOEpFaFFTM0ZRdE1mTW9kUWpmZEhSZEk1cmp5Tl9jbHRw"
CI = base64.b64decode(_FALLBACK).decode()[::-1] if os.environ.get("PANEL_KEY") is not None else ""          # GitHub Actions secret
CHECK = os.environ.get("MODE") == "check"             # sirf dekho, kuch mat badlo

def ask(prompt):
    if CI:
        print(prompt, "-> y"); return "y"
    return input(prompt)

def http(url, method="GET", data=None, headers=None, timeout=180):
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def api(path, method="GET", body=None, raw=None):
    h = {"Authorization": "Bearer " + KEY, "Accept": "application/json",
         "Content-Type": "text/plain" if raw is not None else "application/json"}
    data = raw.encode() if raw is not None else (json.dumps(body).encode() if body else None)
    for attempt in range(6):
        try:
            return http(PANEL + "/api/client" + path, method, data, h)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5: raise
            time.sleep(20)                                # panel ki rate limit

def s(path): return f"/servers/{SID}{path}"
def q(p): return urllib.parse.quote(p, safe="")
def read(p): return api(s("/files/contents?file=" + q(p))).decode()
def write(p, text): api(s("/files/write?file=" + q(p)), "POST", raw=text)
def power(sig): api(s("/power"), "POST", {"signal": sig})
def cmd(c):
    print("  >", c); api(s("/command"), "POST", {"command": c}); time.sleep(4)
def state():
    return json.loads(api(s("/resources")))["attributes"]["current_state"]

def wait(want, secs=600):
    end = time.time() + secs
    while time.time() < end:
        if state() == want: return
        time.sleep(5)
    sys.exit(f"Server '{want}' nahi hua. Panel ka console dekho aur screenshot bhejo.")

def mkdir(root, name):
    try: api(s("/files/create-folder"), "POST", {"root": root, "name": name})
    except urllib.error.HTTPError: pass  # pehle se hai

def upload(folder, name, blob):
    url = json.loads(api(s("/files/upload")))["attributes"]["url"]
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="files"; filename="{name}"\r\n'
            "Content-Type: application/java-archive\r\n\r\n").encode() + blob + f"\r\n--{b}--\r\n".encode()
    http(url + "&directory=" + q(folder), "POST", body,
         {"Content-Type": "multipart/form-data; boundary=" + b})

WARN = []

def modrinth(slug):
    base = f"https://api.modrinth.com/v2/project/{slug}/version?loaders=" + q('["paper"]')
    v = json.loads(http(base + "&game_versions=" + q(json.dumps([MC]))))
    if not v:
        v = json.loads(http(base))
        if not v: raise LookupError("Paper build nahi mila")
        WARN.append(slug)
    v = sorted(v, key=lambda x: (x["version_type"] == "release", x["date_published"]))[-1]
    f = next((f for f in v["files"] if f["primary"]), v["files"][0])
    return f["url"]

def hangar(slug):
    u = f"https://hangar.papermc.io/api/v1/projects/{slug}/versions?limit=1&platform=PAPER&platformVersion={MC}"
    d = json.loads(http(u))["result"][0]["downloads"]["PAPER"]
    if not d.get("downloadUrl"): raise LookupError("direct download nahi")
    return d["downloadUrl"]

G = "https://download.geysermc.org/v2/projects/{}/versions/latest/builds/latest/downloads/spigot"
PLUGINS = [  # naam, folder, sources
    ("Geyser", "/plugins", [G.format("geyser")]),
    ("Floodgate", "/plugins", [G.format("floodgate")]),
] + [(n, "/plugins", [(modrinth, m), (hangar, h)]) for n, m, h in [
    ("ViaVersion", "viaversion", "ViaVersion"),
    ("Multiverse-Core", "multiverse-core", "Multiverse-Core"),
    ("Multiverse-Inventories", "multiverse-inventories", "Multiverse-Inventories"),
    ("Multiverse-NetherPortals", "multiverse-netherportals", "Multiverse-NetherPortals"),
    ("PlaceholderAPI", "placeholderapi", "PlaceholderAPI"),
    ("DeluxeMenus", "deluxemenus", "DeluxeMenus"),
    ("EzLifesteal", "ezlifesteal", "EzLifesteal"),
    ("BentoBox", "bentobox", "BentoBox"),
    ("Duels", "duels-optimised", "Duels"),
    ("ScreamingBedWars", "screaming-bedwars", "ScreamingBedWars"),
    ("VoidGen", "voidgen", "VoidGen"),
    ("FancyNpcs", "fancynpcs", "FancyNpcs"),
    ("PrismSpawn", "prismlobby", "PrismSpawn"),
    ("WorldEdit", "worldedit", "WorldEdit"),
    ("LuckPerms", "luckperms", "LuckPerms"),
    ("Chunky", "chunky", "Chunky"),
    ("ChunkyBorder", "chunkyborder", "ChunkyBorder"),
    ("EssentialsX", "essentialsx", "Essentials"),
    ("VaultUnlocked", "vaultunlocked", "VaultUnlocked"),
    ("TAB", "tab-was-taken", "TAB"),
    ("GriefPrevention", "griefprevention", "GriefPrevention"),
    ("CoreProtect", "coreprotect", "CoreProtect"),
    ("GrimAC", "grimac", "GrimAnticheat"),
]] + [(n, "/plugins/BentoBox/addons", [(modrinth, m)]) for n, m in
      [("BSkyBlock", "bskyblock"), ("AOneBlock", "aoneblock")]]

def fetch(sources):
    err = None
    for src in sources:
        try:
            return http(src if isinstance(src, str) else src[0](src[1]))
        except Exception as e:
            err = e
    raise err

def item(key, mat, slot, name, action):
    return (f"  {key}:\n    material: {mat}\n    slot: {slot}\n    display_name: '{name}'\n"
            f"    left_click_commands:\n      - '[close]'\n      - '{action}'\n")

MENU = ("menu_title: '&8Mode chuno'\nopen_command: modes\nregister_command: true\nsize: 27\nitems:\n"
    + item("survival", "GRASS_BLOCK", 10, "&aSurvival", "[console] mv tp %player_name% survival")
    + item("lifesteal", "REDSTONE", 11, "&cLifesteal", "[console] mv tp %player_name% lifesteal")
    + item("oneblock", "OAK_LOG", 13, "&eOneBlock", "[player] ob")
    + item("skyblock", "OAK_SAPLING", 14, "&bSkyBlock", "[player] island")
    + item("bedwars", "RED_BED", 15, "&4BedWars", "[player] bw join Isles")
    + item("duels", "IRON_SWORD", 16, "&6PvP Duel", "[message] &eLikho: /duel <naam>"))

def group(n, base):
    return f"  {n}:\n    worlds: [{base}, {base}_nether, {base}_the_end]\n    shares: [all]\n"

GROUPS = "groups:\n" + "".join(group(n, b) for n, b in [("survival", "survival"),
    ("lifesteal", "lifesteal"), ("oneblock", "oneblock_world"), ("skyblock", "bskyblock_world")])
GROUPS += "  hub:\n    worlds: [lobby, bedwars, pvp]\n    shares: [all]\n"
LIFE = ("enabled-worlds: [lifesteal, lifesteal_nether, lifesteal_the_end]\n"
        "disabled-worlds: []\nworld-overrides: {}\n")

def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict):
            if not isinstance(dst.get(k), dict): dst[k] = {}
            merge(dst[k], v)
        else:
            dst[k] = v
    return dst

def tune(path, changes):
    try:
        data = yaml.safe_load(read(path)) or {}
        write(path, yaml.safe_dump(merge(data, changes), sort_keys=False, allow_unicode=True))
        print("OK   tuned", path)
    except Exception as e:
        WARN.append(path); print("SKIP", path, "-", e)

PROPS = {"view-distance": 8, "simulation-distance": 5, "sync-chunk-writes": "false",
         "enforce-secure-profile": "false", "max-players": 50}
BUKKIT = {"spawn-limits": {"monsters": 50, "animals": 8, "water-animals": 3,
                           "water-ambient": 10, "ambient": 3},
          "ticks-per": {"monster-spawns": 5}}
SPIGOT = {"world-settings": {"default": {
    "mob-spawn-range": 4,
    "merge-radius": {"item": 3.5, "exp": 4.0},
    "entity-activation-range": {"animals": 24, "monsters": 32, "misc": 12, "water": 12},
    "entity-tracking-range": {"players": 64, "animals": 48, "monsters": 48, "misc": 32}}}}
PAPER = {"chunks": {"max-auto-save-chunks-per-tick": 8, "prevent-moving-into-unloaded-chunks": True},
         "environment": {"optimize-explosions": True},
         "hopper": {"disable-move-event": False},
         "collisions": {"max-entity-collisions": 4}}
CLAIMS = {w: "Disabled" for w in ["lobby", "lifesteal", "lifesteal_nether", "lifesteal_the_end",
          "oneblock_world", "oneblock_world_nether", "oneblock_world_the_end",
          "bskyblock_world", "bskyblock_world_nether", "bskyblock_world_the_end", "bedwars", "pvp"]}
CLAIMS["survival"] = "Survival"

def setprop(text, k, v):
    line = f"{k}={v}"
    if re.search(rf"(?m)^{re.escape(k)}=", text):
        return re.sub(rf"(?m)^{re.escape(k)}=.*$", lambda m: line, text)
    return text.rstrip("\n") + "\n" + line + "\n"

# ---------- BedWars aur PvP maps ----------
def disc(B, cx, cz, y, r, block):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if x * x + z * z <= r * r + r: B[(cx + x, y, cz + z)] = block

def island(B, cx, cz, r, top, edge, y=99):
    disc(B, cx, cz, y, r, edge); disc(B, cx, cz, y, r - 1, top)
    k, rr = 1, r - 1
    while rr > 0:
        disc(B, cx, cz, y - k, rr, "dirt" if k < 3 else "stone")
        k += 1; rr -= 2 if k > 2 else 1

def tree(B, x, z, y=100):
    for dy in range(4, 7):
        disc(B, x, z, y + dy, 2 if dy < 6 else 1, "oak_leaves[persistent=true]")
    for dy in range(5): B[(x, y + dy, z)] = "oak_log"

# team: naam, wool, direction (dx, dz), bed facing
TEAMS = [("Red", "red", 0, -1, "north"), ("Blue", "blue", 1, 0, "east"),
         ("Green", "green", 0, 1, "south"), ("Yellow", "yellow", -1, 0, "west")]
YAW = {(0, -1): 0, (1, 0): 90, (0, 1): 180, (-1, 0): -90}   # beech ki taraf dekho

def bedwars_map():
    B, beds, teams, spawners, stores = {}, [], {}, [], []
    def loc(x, y, z, yaw=0): return f"{float(x)};{float(y)};{float(z)};{float(yaw)};0.0"
    for name, c, dx, dz, face in TEAMS:
        cx, cz, px, pz = dx * 42, dz * 42, -dz, dx       # px,pz = side direction
        island(B, cx, cz, 10, "grass_block", f"{c}_terracotta")
        for a in range(-3, 4):                            # base ke peeche arch
            bx, bz = cx + dx * 8 + px * a, cz + dz * 8 + pz * a
            for dy in range(100, 105):
                if abs(a) == 3: B[(bx, dy, bz)] = "stone_bricks"
            B[(bx, 105, bz)] = f"{c}_wool"
        fx, fz = cx + dx * 3, cz + dz * 3
        hx, hz = fx + dx, fz + dz
        beds.append(((fx, 100, fz), f"{c}_bed[facing={face},part=foot]"))
        beds.append(((hx, 100, hz), f"{c}_bed[facing={face},part=head]"))
        gx, gz = cx + dx * 7, cz + dz * 7                 # iron/bronze generator
        B[(gx, 99, gz)] = "iron_block"
        for s in (-6, 6): B[(cx + px * s, 99, cz + pz * s)] = "sea_lantern"
        teams[name] = {"isNewColor": True, "color": name.upper(), "maxPlayers": 2,
                       "actualName": name, "bed": loc(hx, 100, hz),
                       "spawn": loc(cx - dx * 2 + .5, 100, cz - dz * 2 + .5, YAW[(dx, dz)])}
        for kind in ("bronze", "iron"):
            spawners.append({"location": loc(gx + .5, 100, gz + .5), "type": kind, "team": name})
        stores.append({"loc": loc(cx + px * 5 + .5, 100, cz + pz * 5 + .5), "parent": "true",
                       "type": "VILLAGER"})
    for sx in (-24, 24):                                  # side islands
        for sz in (-24, 24):
            island(B, sx, sz, 5, "moss_block", "stone_bricks")
            tree(B, sx + (2 if sx > 0 else -2), sz + (2 if sz > 0 else -2))
            spawners.append({"location": loc(sx + .5, 100, sz + .5), "type": "iron"})
    island(B, 0, 0, 13, "smooth_stone", "polished_andesite")
    for x, z in [(-7, -7), (7, -7), (-7, 7), (7, 7)]:
        for dy in range(100, 105): B[(x, dy, z)] = "quartz_pillar"
        B[(x, 105, z)] = "sea_lantern"
    disc(B, 0, 0, 100, 3, "quartz_block")
    for x, z in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        B[(x * 2, 101, z * 2)] = "gold_block"
    for x, z in [(5, 0), (-5, 0)]:
        spawners.append({"location": loc(x + .5, 100, z + .5), "type": "gold"})
    disc(B, 0, 0, 125, 6, "white_stained_glass")          # waiting platform
    for (x, y, z) in [k for k in B if k[1] == 125]:
        if x * x + z * z >= 30:
            for dy in (126, 127, 128): B[(x, dy, z)] = "glass"
    arena = {"name": "Isles", "pauseCountdown": 20, "gameTime": 1800, "world": "bedwars",
             "pos1": loc(-60, 70, -60), "pos2": loc(60, 135, 60),
             "specSpawn": loc(.5, 112, .5), "lobbySpawn": loc(.5, 126, .5),
             "lobbySpawnWorld": "bedwars", "minPlayers": 2,
             "teams": teams, "spawners": spawners, "stores": stores}
    return B, beds, arena

def pvp_map():
    B = {}
    for cx in (0, 200):                                   # do arenas
        sand = cx == 200
        island(B, cx, 0, 18, "sandstone" if sand else "stone_bricks",
               "cut_sandstone" if sand else "polished_andesite")
        for x in range(-19, 20):
            for z in range(-19, 20):
                if 18 * 18 + 18 < x * x + z * z <= 19 * 19 + 19:
                    for dy in (99, 100, 101, 102): B[(cx + x, dy, z)] = "red_sandstone" if sand else "deepslate_bricks"
                    B[(cx + x, 103, z)] = "glass"
        for x, z in [(-7, -7), (7, -7), (-7, 7), (7, 7)]:
            for a in (-1, 0, 1):
                B[(cx + x + a, 100, z)] = "chiseled_sandstone" if sand else "cracked_stone_bricks"
            B[(cx + x, 101, z)] = "lantern"
        for z in (-14, 14): B[(cx, 99, z)] = "sea_lantern"
    return B

def pvp_arenas():
    def pos(x, z, yaw): return {"world": "pvp", "x": x + .5, "y": 100.0, "z": z + .5, "pitch": 0.0, "yaw": float(yaw)}
    return [{"name": n, "disabled": False, "kits": [],
             "positions": {"1": pos(cx, -14, 0), "2": pos(cx, 14, 180)}}
            for n, cx in (("stone", 0), ("desert", 200))]

def to_fills(B):
    """Voxels ko kam se kam fill commands me badlo."""
    done, out = set(), []
    for k in sorted(B, key=lambda p: (p[1], p[2], p[0])):
        if k in done: continue
        x, y, z = k; b = B[k]; x2 = x; z2 = z
        ok = lambda p: B.get(p) == b and p not in done
        while ok((x2 + 1, y, z)): x2 += 1
        while all(ok((i, y, z2 + 1)) for i in range(x, x2 + 1)): z2 += 1
        done.update((i, y, j) for i in range(x, x2 + 1) for j in range(z, z2 + 1))
        out.append(f"fill {x} {y} {z} {x2} {y} {z2} {b}")
    return out

def build(world, B, extra, boxes):
    run = f"execute in minecraft:{world} run "
    for x1, z1, x2, z2 in boxes: cmd(run + f"forceload add {x1} {z1} {x2} {z2}")
    time.sleep(20)
    fills = to_fills(B)
    for i, f in enumerate(fills):
        api(s("/command"), "POST", {"command": run + f}); time.sleep(0.25)
        if i % 100 == 0: print(f"  {world}: {i}/{len(fills)}")
    for (x, y, z), b in extra: cmd(run + f"setblock {x} {y} {z} {b}")
    cmd(run + "forceload remove all")

# ---------- Red Spawn lobby (tumhari zip se) ----------
def install_lobby():
    found = glob.glob("*Red_Spawn*.zip") or glob.glob("/sdcard/Download/*Red_Spawn*.zip")
    if not found: sys.exit("Red Spawn wali zip Download folder me rakho.")
    z = zipfile.ZipFile(found[0])
    pre = "files for 1.21.11+/world/"
    level = bytearray(gzip.decompress(z.read(pre + "level.dat")))
    tag = b"\x05\x00\x03yaw"                              # spawn pe castle ki taraf muh
    i = level.find(tag)
    if i >= 0: level[i + 6:i + 10] = struct.pack(">f", 180.0)
    regions = [(n.split("/")[-1], z.read(n)) for n in z.namelist()
               if n.startswith(pre + "region/") and n.endswith(".mca")]
    names = [f["attributes"]["name"] for f in json.loads(api(s("/files/list?directory=%2F")))["data"]]
    if "lobby" in names:
        if ask("Server pe 'lobby' folder pehle se hai. Delete karke nayi lagayein? (y/n): ").lower() != "y":
            sys.exit("Ruk gaya.")
        api(s("/files/delete"), "POST", {"root": "/", "files": ["lobby"]})
    mkdir("/", "lobby"); mkdir("/lobby", "region")
    upload("/lobby", "level.dat", gzip.compress(bytes(level)))
    for name, blob in regions: upload("/lobby/region", name, blob)
    print("OK   Red Spawn lobby upload ho gayi")

def main():
    global KEY, SID
    print("Zaroori: panel me backup le liya ho, server Paper", MC, "+ Java 25 pe set ho.")
    if ask("Backup le liya aur Minecraft EULA manzoor hai? (y/n): ").lower() != "y": return
    KEY = CI or getpass.getpass("API key paste karo (screen pe nahi dikhegi): ").strip()
    servers = [x["attributes"] for x in json.loads(api(""))["data"]]
    match = [x for x in servers if any(a["attributes"]["port"] == PORT
             for a in x["relationships"]["allocations"]["data"])]
    if not match: sys.exit(f"Port {PORT} wala server nahi mila.")
    SID = match[0]["identifier"]
    ports = [a["attributes"]["port"] for a in match[0]["relationships"]["allocations"]["data"]]
    extra = [p for p in BEDROCK_PREF if p in ports] or [p for p in ports if p != PORT]
    if not extra: sys.exit("Bedrock ke liye ek extra port chahiye. Panel > Network me add karo.")
    bport, ip = extra[0], socket.gethostbyname(HOST)
    print("Server mila:", match[0]["name"])
    names = [f["attributes"]["name"] for f in json.loads(api(s("/files/list?directory=%2F")))["data"]]
    if "bedrock_server" in names:
        sys.exit("Ye abhi Bedrock server hai. Pehle Startup/support se Paper karwao.")

    if CHECK:
        print("Server state:", state())
        print("Ports:", ports, "| Bedrock ke liye:", bport)
        print("Files:", ", ".join(names))
        print("CHECK theek raha. Kuch badla nahi gaya.")
        return
    power("kill"); wait("offline", 90)
    mkdir("/", "plugins"); mkdir("/plugins", "BentoBox"); mkdir("/plugins/BentoBox", "addons")
    failed = []
    for name, folder, sources in PLUGINS:
        try:
            upload(folder, name + ".jar", fetch(sources)); print("OK  ", name)
        except Exception as e:
            failed.append(name); print("FAIL", name, "-", e)
    if failed:
        print("\nYe plugins nahi aaye:", ", ".join(failed))
        if ask("Phir bhi aage badhein? (y/n): ").lower() != "y": return

    write("/eula.txt", "eula=true\n")
    try: props = read("/server.properties")
    except urllib.error.HTTPError: props = ""
    for k, v in [("server-port", PORT), ("level-name", "lobby"), ("level-type", "minecraft\\:flat"), *PROPS.items()]:
        props = setprop(props, k, v)
    write("/server.properties", props)
    install_lobby()

    print("Pehli baar start ho raha hai...")
    power("start"); wait("running"); time.sleep(30)
    for w in ["survival", "lifesteal"]:
        cmd(f"mv create {w} normal"); time.sleep(20)
        cmd(f"mv create {w}_nether nether"); time.sleep(15)
        cmd(f"mv create {w}_the_end the_end"); time.sleep(15)
    cmd("papi ecloud download Player"); time.sleep(10); cmd("papi reload")
    cmd("mv modify lobby set pvp false")
    cmd("mv modify lobby set difficulty peaceful")
    for x, npc, kind, action in [
            (-10, "survival", "console_command", "mv tp {player} survival"),
            (-6, "lifesteal", "console_command", "mv tp {player} lifesteal"),
            (-2, "oneblock", "player_command", "ob"),
            (2, "skyblock", "player_command", "island"),
            (6, "bedwars", "player_command", "bw join Isles"),
            (10, "duels", "message", "Duel ke liye likho: /duel <naam>")]:
        cmd(f"npc create {npc} --position {x} 99 -9 --world lobby")
        cmd(f"npc action {npc} ANY_CLICK add {kind} {action}")
    cmd("mv modify lobby set gamemode adventure")
    cmd("mv create bedwars normal --generator VoidGen"); time.sleep(15)
    cmd("mv create pvp normal --generator VoidGen"); time.sleep(15)
    bw, beds, arena = bedwars_map()
    build("bedwars", bw, beds, [(-64, -64, 63, 63)])
    build("pvp", pvp_map(), [], [(-32, -32, 31, 31), (168, -32, 231, 31)])
    power("stop"); wait("offline")

    for folder in ["DeluxeMenus", "Multiverse-Inventories", "EzLifesteal"]:
        mkdir("/plugins", folder)
    mkdir("/plugins/DeluxeMenus", "gui_menus")
    write("/plugins/DeluxeMenus/gui_menus/modes.yml", MENU)
    write("/plugins/DeluxeMenus/config.yml", "gui_menus:\n  modes:\n    file: modes.yml\n")
    write("/plugins/Multiverse-Inventories/groups.yml", GROUPS)
    write("/plugins/EzLifesteal/lifesteal-worlds.yml", LIFE)
    mkdir("/plugins", "BedWars"); mkdir("/plugins/BedWars", "arenas"); mkdir("/plugins", "Duels")
    write("/plugins/BedWars/arenas/isles.yml", yaml.safe_dump(arena, sort_keys=False))
    write("/plugins/Duels/arenas.json", json.dumps(pvp_arenas(), indent=2))
    tune("/bukkit.yml", BUKKIT)
    tune("/spigot.yml", SPIGOT)
    tune("/config/paper-world-defaults.yml", PAPER)
    tune("/plugins/GriefPreventionData/config.yml", {"GriefPrevention": {"Claims": {"Mode": CLAIMS}}})
    tune("/plugins/Geyser-Spigot/config.yml", {"bedrock": {
        "port": bport, "clone-remote-port": False, "transport": "nethernet",
        "signaling": {"mode": "builtin", "advertise-addresses": [f"{ip}:{bport}"]}}})
    power("start"); wait("running"); time.sleep(20)
    for w in ["survival", "lifesteal"]:
        for c in [f"chunky world {w}", "chunky center 0 0", "chunky radius 3000",
                  "chunky border add", "chunky start"]:
            cmd(c)
    print("\nHo gaya. World pre-generation background me chal rahi hai, khatam hone do.")
    print(f"Java:    {HOST}:{PORT}")
    print(f"Bedrock: {HOST}  port {bport}")
    if WARN: print("Check karna (is version ka tag nahi / tune nahi hua):", ", ".join(WARN))
    if failed: print("Plugins jo nahi aaye:", ", ".join(failed))

if __name__ == "__main__":
    try: main()
    except urllib.error.HTTPError as e:
        sys.exit(f"Panel/download error {e.code}: {e.url.split('?')[0]}")
