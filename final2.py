import os, sys, json, time, re
import sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
plan = json.load(open("plan.json")); c = sf.connect()
def log():
    with c.open("/logs/latest.log") as f: return f.read().decode("utf8", "replace")
def cmd(x, wait=4):
    print("  >", x, flush=True); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(wait)
M.power("start"); t = time.time()
while time.time() - t < 420:
    time.sleep(8)
    try:
        if re.search(r"Done \(", log()) and M.state() == "running": break
    except Exception: pass
time.sleep(20); mark = len(log()); print("server up", flush=True)
for x in ["mv import bw_solo normal -g VoidGen", "mv import bw_duo normal -g VoidGen", "mv import bw_squad normal -g VoidGen",
          "mv import smp_nether nether", "mv import smp_the_end end"]: cmd(x, 10)
cmd("datapack enable \"file/lendi\"", 6)
cmd("gamerule max_command_sequence_length 2000000", 3)
for f in plan["forceloads"]: pass
for tag, area in (("bundle", plan["forceloads"][:1]), ("nature", plan["forceloads"][1:])):
    for (x0, z0, x1, z1) in area: cmd(f"execute in minecraft:pvp run forceload add {x0} {z0} {x1} {z1}", 12)
    for fn in [f for f in plan["chunkfiles"] if f.startswith(tag)]: cmd(f"execute in minecraft:pvp run function lendi:{fn}", 25)
    cmd("execute in minecraft:pvp run forceload remove all", 5)
for w in ("bw_solo", "bw_duo", "bw_squad"):
    cmd(f"execute in minecraft:{w} run forceload add 0 0", 6)
    cmd(f"execute in minecraft:{w} run fill -4 150 -4 4 150 4 minecraft:white_stained_glass", 4)
    cmd(f"execute in minecraft:{w} run fill -5 151 -5 5 153 5 minecraft:glass hollow", 3)
    cmd(f"execute in minecraft:{w} run fill -4 151 -4 4 152 4 minecraft:air", 3)
for x in ["execute in minecraft:lobby run time set day", "execute in minecraft:lobby run gamerule advance_time false",
          "execute in minecraft:lobby run gamerule spawn_mobs false", "execute in minecraft:lobby run weather clear",
          "execute in minecraft:lobby run kill @e[type=minecraft:cow]",
          "execute in minecraft:smp positioned -13 64 20 positioned over motion_blocking run setworldspawn ~ ~ ~",
          "lp user RedshotOG permission set lendi.smp true", "lp user Spiderxswastik permission set lendi.smp true",
          "lifesteal resetall", "lifesteal resetall confirm", "mv list", "plugins"]: cmd(x, 5)
time.sleep(10); L = log()[mark - 2000:]
keep = [l for l in L.splitlines() if re.search(r"ERROR|WARN|Exception|Unknown|Incorrect|Could not|Imported|import|Done|datapack|Datapack|Failed|rule|spawn|Geyser|Started|PrismSpawn|Duels|Arena|arena|BedWars|NPC|Npc", l)]
print("\n".join(l[:230] for l in keep[-160:]))
