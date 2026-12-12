import os, re, json, time, yaml, zipfile
import numpy as np
import sf, maps, mapboxes, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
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
p = "/plugins/EzLifesteal/lifesteal-worlds.yml"; t1 = rd(p)
if t1 and "  duels:" not in t1:
    t1 = t1.rstrip("\n") + "\n  duels:\n    hearts-per-kill: 0.0\n    hearts-lost-on-death: 0.0\n    ban-when-zero: false\n"; wr(p, t1); print("OK ezl duels override")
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
