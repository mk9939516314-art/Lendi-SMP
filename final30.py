import os, re, json, time, yaml, zipfile, socket, traceback
import numpy as np
import sf, maps, mapboxes, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
T0 = time.time(); LIMIT = 335 * 60
def port(h, p):
    s = socket.socket(); s.settimeout(8)
    try: s.connect((h, p)); return True
    except Exception: return False
    finally: s.close()
n = 0
print("=== WAIT: node reachable hone tak poll (SFTP 2022 + panel API) ===", flush=True)
while True:
    n += 1; ok_sftp = port("paid34.skilloraclouds.com", 2022); st = None
    try: st = M.state()
    except Exception as e: st = "ERR " + str(e)[:60]
    if n % 3 == 1 or (ok_sftp and not st.startswith("ERR")): print(f"poll#{n} +{int(time.time()-T0)}s sftp={ok_sftp} api={st}", flush=True)
    if ok_sftp and not st.startswith("ERR"):
        try: c = sf.connect(); break
        except Exception as e: print("sftp connect fail, retry:", str(e)[:100], flush=True)
    if time.time() - T0 > LIMIT: raise SystemExit("TIMEOUT: node poore time me reachable nahi hua. Dobara dispatch karna.")
    time.sleep(90)
print("=== REACHABLE ===  deploy start", flush=True)
RESULT = {}
def stage(name):
    def deco(f):
        print(f"\n##### STAGE {name} #####", flush=True)
        try: f(); RESULT[name] = "OK"; print(f"##### {name}: OK", flush=True)
        except Exception: RESULT[name] = "FAIL"; print(f"##### {name}: FAIL\n" + traceback.format_exc(), flush=True)
        return f
    return deco
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, t):
    with c.open(p, "wb") as f: f.write(t if isinstance(t, bytes) else t.encode())
def log(): return rd("/logs/latest.log") or ""
def cmd(x, w=3):
    print("  >", x, flush=True); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
if M.state() != "offline": M.power("kill"); time.sleep(10)
# --- LendiCore + arena data
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read())
try: c.mkdir("/plugins/LendiCore")
except Exception: pass
wr("/plugins/LendiCore/duel-arenas.json", open("duel-arenas.json", "rb").read())
# keep old config values: replace LendiCore config so new keys apply
try: c.remove("/plugins/LendiCore/config.yml")
except Exception: pass
print("OK jar + arenas")
# --- retire Duels plugin
for e in c.listdir_attr("/plugins"):
    if re.match(r"^Duels.*\.jar$", e.filename):
        c.rename("/plugins/" + e.filename, "/plugins/" + e.filename + ".off"); print("OK Duels disabled:", e.filename)
# --- smp menu: let LendiCore own /smp
p = "/plugins/DeluxeMenus/gui_menus/smp_menu.yml"; t0 = rd(p)
if t0:
    t0 = re.sub(r"(?m)^open_command:.*$", "open_command: lendi_unused_smp", t0); t0 = re.sub(r"(?m)^register_command:.*$", "register_command: false", t0); wr(p, t0); print("OK smp menu detached")
# --- duels menu (no uhc, uses /lq)
kits = [("classic", "IRON_SWORD", 10), ("diamond", "DIAMOND_SWORD", 11), ("archer", "BOW", 12), ("axe", "DIAMOND_AXE", 13), ("netherite", "NETHERITE_CHESTPLATE", 14)]
m = "menu_title: '&8PvP Duels - Kit chuno'\nopen_command: duelsmenu\nregister_command: true\nsize: 36\nitems:\n"
for k, mat, sl in kits:
    m += f"  {k}:\n    material: {mat}\n    slot: {sl}\n    display_name: '&b&l{k.upper()} Queue'\n    lore:\n      - '&7Click = queue join'\n    left_click_commands:\n      - '[close]'\n      - '[console] lendirun %player_name% lq {k}'\n"
m += "  bot:\n    material: NETHERITE_HELMET\n    slot: 20\n    display_name: '&c&lPractice Mode'\n    lore:\n      - '&7Random arena + full netherite kit'\n      - '&7Khade dummies pe practice karo'\n    left_click_commands:\n      - '[close]'\n      - '[console] lendirun %player_name% bot 2'\n"
m += "  leave:\n    material: BARRIER\n    slot: 24\n    display_name: '&cQueue/Practice se bahar'\n    left_click_commands:\n      - '[close]'\n      - '[console] lendirun %player_name% leave'\n"
m += "  ch:\n    material: PLAYER_HEAD\n    slot: 31\n    display_name: '&e&lChallenge Friend'\n    lore:\n      - '&7Command: &f/duel <naam> [kit]'\n    left_click_commands:\n      - '[close]'\n      - '[message] &eType: &f/duel <friend ka naam> [kit]'\n"
wr("/plugins/DeluxeMenus/gui_menus/duels_menu.yml", m); print("OK duels menu")
# --- MVI hub group + EzLifesteal override for duels
p = "/plugins/Multiverse-Inventories/groups.yml"; g = yaml.safe_load(rd(p))
for k, v in g.get("groups", g).items():
    if k == "hub":
        ws = v.get("worlds", []); 
        if "duels" not in ws: ws.append("duels")
        v["worlds"] = ws; print("MVI hub worlds:", ws)
wr(p, yaml.safe_dump(g, sort_keys=False))

@stage("lifesteal-only-in-lifesteal-worlds")
def _():
    LW = ["lifesteal", "lifesteal_nether", "lifesteal_the_end"]
    def fix(o, path=""):
        ch = 0
        if isinstance(o, dict):
            for k in list(o):
                if k == "enabled-worlds" and isinstance(o[k], list) and not o[k]: o[k] = list(LW); ch += 1; print("  set", path + "/" + k)
                else: ch += fix(o[k], path + "/" + str(k))
        elif isinstance(o, list):
            for x in o: ch += fix(x, path)
        return ch
    for e in c.listdir_attr("/plugins/EzLifesteal"):
        if not e.filename.endswith(".yml"): continue
        p = "/plugins/EzLifesteal/" + e.filename; t = rd(p)
        try: d = yaml.safe_load(t)
        except Exception as ex: print("  yaml fail", e.filename, ex); continue
        if not isinstance(d, dict): continue
        ch = fix(d)
        if e.filename == "lifesteal-worlds.yml":
            d["enabled-worlds"] = list(LW); d["disabled-worlds"] = []
            wo = d.get("world-overrides") or {}
            if isinstance(wo, dict): wo.pop("duels", None); d["world-overrides"] = wo
            ch += 1
        if e.filename in ("lifesteal-core.yml", "lifesteal.yml"): d["global-enabled"] = True; ch += 1
        if ch:
            wr(p + ".bak30", t); wr(p, yaml.safe_dump(d, sort_keys=False, allow_unicode=True)); print("  OK wrote", e.filename)
    for fn in ("lifesteal-worlds.yml", "lifesteal-core.yml", "features.yml"):
        t = rd("/plugins/EzLifesteal/" + fn)
        print("  ---", fn, "---"); print((t or "")[:1800])

@stage("bedwars-hypixel-shop")
def _():
    def it(price, typ, amt=1, color=False, ench=None):
        s = f"   - price: {price}\n"
        if color: s += '     properties: "applycolorbyteam"\n'
        s += f"     stack:\n      type: {typ}\n      amount: {amt}\n"
        if ench: s += "      enchants:\n" + "".join(f"        {k}: {v}\n" for k, v in ench.items())
        return s
    def cat(icon, name, lore, items): return f' - stack: "{icon};1;{name};{lore}"\n   items:\n' + "".join(x.replace("\n   ", "\n     ", 0) for x in items)
    def cat2(icon, name, lore, items):
        out = f'  - stack: "{icon};1;{name};{lore}"\n    items:\n'
        for x in items:
            out += "".join("    " + l + "\n" for l in x.rstrip("\n").split("\n"))
        return out
    W = lambda: it("4 of iron", "white_wool", 16, True)
    cats = [
     cat2("nether_star", "&6Quick Buy", "Sabse zaroori items", [W(), it("10 of iron", "stone_sword"), it("12 of iron", "chainmail_boots"), it("20 of iron", "shears"), it("4 of gold", "oak_planks", 16), it("24 of iron", "end_stone", 12), it("12 of gold", "bow"), it("3 of gold", "golden_apple"), it("4 of gold", "tnt"), it("4 of emerald", "ender_pearl"), it("3 of gold", "water_bucket"), it("4 of emerald", "obsidian", 4)]),
     cat2("terracotta", "&aBlocks", "Bed bachane ke liye blocks", [W(), it("12 of iron", "white_terracotta", 16, True), it("12 of iron", "white_stained_glass", 4, True), it("24 of iron", "end_stone", 12), it("4 of gold", "oak_planks", 16), it("4 of iron", "ladder", 16), it("4 of emerald", "obsidian", 4)]),
     cat2("golden_sword", "&aMelee", "Talwaar aur knockback", [it("10 of iron", "stone_sword"), it("7 of gold", "iron_sword"), it("4 of emerald", "diamond_sword"), it("5 of gold", "stick", 1, False, {"knockback": 1})]),
     cat2("iron_boots", "&aArmor", "Armor permanent hai", [it("24 of iron", "chainmail_boots"), it("12 of gold", "iron_boots"), it("6 of emerald", "diamond_boots")]),
     cat2("stone_pickaxe", "&aTools", "Pickaxe, axe aur shears", [it("20 of iron", "shears"), it("10 of iron", "iron_pickaxe"), it("3 of gold", "golden_pickaxe", 1, False, {"efficiency": 2}), it("6 of gold", "diamond_pickaxe"), it("10 of iron", "iron_axe"), it("3 of gold", "diamond_axe")]),
     cat2("bow", "&aRanged", "Bow aur arrows", [it("2 of gold", "arrow", 8), it("12 of gold", "bow"), it("24 of gold", "bow", 1, False, {"power": 1}), it("6 of emerald", "bow", 1, False, {"power": 1, "punch": 1})]),
     cat2("tnt", "&aUtility", "Golden apple, TNT, pearl", [it("3 of gold", "golden_apple"), it("4 of gold", "tnt"), it("3 of gold", "water_bucket"), it("4 of emerald", "ender_pearl"), it("8 of iron", "cobweb")]),
    ]
    shop = "options:\n  rows: 3\n  render-actual-rows: 6\n  render-offset: 18\n  render-header-start: 0\n  render-footer-start: 45\n  items-on-row: 9\n  show-page-numbers: false\n  inventory-type: CHEST\ndata:\n" + "".join(cats)
    d = yaml.safe_load(shop); assert len(d["data"]) == 7, "shop yaml invalid"
    old = rd("/plugins/BedWars/shop.yml")
    if old: wr("/plugins/BedWars/shop.yml.before-final30", old)
    wr("/plugins/BedWars/shop.yml", shop); print("  OK shop.yml written, categories:", len(d["data"]))
    for fn in ("solo", "duo", "squad"):
        a = yaml.safe_load(rd(f"/plugins/BedWars/arenas/{fn}.yml") or "{}")
        print("  arena", fn, "stores:", [st.get("loc") for st in a.get("stores", [])], "spawners:", len(a.get("spawners", [])))
# --- map functions for world 'duels'
FUN = "/world/datapacks/lendi/data/lendi/function/"
for e in c.listdir_attr(FUN):
    if e.filename.startswith("duelsb") or e.filename.startswith("duelsn"):
        c.remove(FUN + e.filename)
names = []
def emit(tag, lines):
    for i in range(0, len(lines), 30000):
        n = f"{tag}{i//30000}"; wr(FUN + n + ".mcfunction", "\n".join(lines[i:i+30000]) + "\n"); names.append(n)
a, pal = maps.sponge("assets/arena.schem"); emit("duelsb", mapboxes.boxes(a, pal, 0, 64, 0))
zf = zipfile.ZipFile("assets/ffa.zip"); open("/tmp/ffa.litematic", "wb").write(zf.read([n for n in zf.namelist() if n.endswith(".litematic")][0]))
arr, pl, pos = next(iter(maps.litematic("/tmp/ffa.litematic"))); emit("duelsn", mapboxes.boxes(arr, pl, 400, 64, 0))
print("functions:", names)
M.power("start"); t = time.time()
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(25); mark = len(log())
cmd("mv delete duels", 4); cmd("mv confirm", 6)
cmd("mv create duels normal -g VoidGen", 15)
cmd("gamerule max_command_sequence_length 2000000", 3)
def slices(x0, z0, x1, z1):
    for cx in range(x0 >> 4, (x1 >> 4) + 1, 8): yield (cx * 16, z0, min(cx + 7, x1 >> 4) * 16 + 15, z1)
for tag, area in (("duelsb", (0, 0, 255, 207)), ("duelsn", (400, 0, 703, 303))):
    for (x0, z0, x1, z1) in slices(*area): cmd(f"execute in minecraft:duels run forceload add {x0} {z0} {x1} {z1}", 12)
    for n in [x for x in names if x.startswith(tag)]: cmd(f"execute in minecraft:duels run function lendi:{n}", 30)
    cmd("execute in minecraft:duels run forceload remove all", 5)
for x in ["execute in minecraft:duels run time set day", "execute in minecraft:duels run gamerule advance_time false", "execute in minecraft:duels run gamerule spawn_mobs false",
          "execute in minecraft:duels run weather clear", "execute in minecraft:duels run gamerule advance_weather false",
          "execute in minecraft:duels run setworldspawn 100 90 100", "mv modify duels set difficulty normal"]: cmd(x, 3)
# verify spawns: block under feet must be solid (test failed on 'air')
ar = json.load(open("duel-arenas.json"))["arenas"]; mk = len(log())
for r in ar:
    for k in ("a", "b"):
        x, y, z = (int(np.floor(v)) for v in r[k]); cmd(f"execute in minecraft:duels if block {x} {y-1} {z} minecraft:air", 1.2)
time.sleep(3); L = log()[mk:]
res = [l for l in L.splitlines() if "Test" in l]
print("VERIFY air-below results:", len(res), "passed(bad)=", sum("passed" in l for l in res), "failed(good)=", sum("failed" in l for l in res))
for l in L.splitlines():
    if re.search(r"ERROR|Exception|Unknown|Incorrect|Could not", l) and "Via" not in l: print("E", l[:200])
for l in log().splitlines():
    if re.search(r"LendiCore|DuelEngine", l): print("S", l[:200])

print("\n================ FINAL SUMMARY ================")
for k, v in RESULT.items(): print(v, k)
try: print("spider dat:", [(e.filename, e.st_size) for e in c.listdir_attr("/world/players/data") if e.filename.startswith("8d7aead2")])
except Exception as e: print("dat check fail", e)
for l in log().splitlines():
    if re.search(r"BedWars|Screaming|EzLifesteal", l) and re.search(r"ERROR|WARN|Exception|Could not|Failed", l): print("W", l[:220])
# final restart so everything is saved
M.power("restart"); time.sleep(10); print("restart sent")
