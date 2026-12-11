import os, re, time, yaml, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
if M.state() != "offline": M.power("kill"); time.sleep(10)
print("stopped", M.state())
# groups: last_location for survival/lifesteal too
gp = "/plugins/Multiverse-Inventories/groups.yml"; d = yaml.safe_load(rd(gp))
for g in ("survival", "lifesteal", "smp"):
    sh = d["groups"][g].get("shares") or ["all"]
    for x in ("all", "last_location"):
        if x not in sh: sh.append(x)
    d["groups"][g]["shares"] = sh
wr(gp, yaml.safe_dump(d, sort_keys=False)); print("OK groups last_location survival/lifesteal/smp")
# menus: survival/lifesteal -> last location
n = 0
for p in ("/plugins/PrismSpawn/menus/selector.yml", "/plugins/DeluxeMenus/gui_menus/modes.yml"):
    t0 = rd(p)
    if t0:
        t1 = re.sub(r"mv tp (%player%|%player_name%) (survival|lifesteal)\b", r"mv tp \1 ll:\2", t0)
        if t1 != t0: wr(p, t1); n += 1; print("OK ll: in", p)
npcs = rd("/plugins/FancyNpcs/npcs.yml"); print("NPC actions:", re.findall(r"value: (.*)", npcs))
M.power("start"); t = time.time()
def log(): return rd("/logs/latest.log") or ""
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(20); mark = len(log())
def cmd(x, w=4): print(">", x, flush=True); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
for x in ["mv import smp_the_end the_end", "execute in minecraft:lobby run time set day", "execute in minecraft:lobby run weather clear",
          "execute in minecraft:lobby run gamerule advance_time false", "execute in minecraft:lobby run gamerule spawn_mobs false",
          "execute in minecraft:lobby run kill @e[type=minecraft:cow]", "execute in minecraft:lobby run kill @e[type=minecraft:pig]",
          "execute in minecraft:lobby run kill @e[type=minecraft:sheep]", "execute in minecraft:lobby run kill @e[type=minecraft:chicken]"]: cmd(x, 4)
for w in ("lobby", "pvp", "bedwars", "bw_solo", "bw_duo", "bw_squad"): cmd(f"mv modify {w} set respawn-world lobby", 3)
for w in ("bw_solo", "bw_duo", "bw_squad"):
    cmd(f"execute in minecraft:{w} run forceload add 0 0", 5)
    cmd(f"execute in minecraft:{w} run fill -4 150 -4 4 150 4 minecraft:white_stained_glass", 3)
    cmd(f"execute in minecraft:{w} run fill -4 151 -4 4 153 4 minecraft:air", 3)
for x in ["lp user RedshotOG permission set lendi.smp true", "datapack list", "gamerule", "bw list", "plugins", "mv list"]: cmd(x, 4)
time.sleep(6); L = log()
print("==== LOG ====")
for l in L[mark - 3000:].splitlines():
    if re.search(r"ERROR|WARN|Exception|Unknown|Incorrect|Could not|Failed|rule|Datapack|datapack|arena|Arena|Done|Imported|imported|Grim|NPC|Npc|\[BW\]", l) and "FancyLogger" not in l: print(l[:210])
