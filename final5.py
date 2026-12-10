import os, re, time, io, zipfile, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read()
    except Exception as e: return None
def wr(p, b):
    with c.open(p, "w") as f: f.write(b if isinstance(b, bytes) else b.encode())
# read-only info first
import glob
try: print("EZFILES", [a.filename for a in c.listdir_attr("/plugins/EzLifesteal")])
except Exception as e: print(e)
cfg = rd("/plugins/EzLifesteal/config.yml")
if cfg: print("EZ>", [l for l in cfg.decode().splitlines() if re.search(r"world|enabled|lose|death", l, re.I)][:25])
jar = rd("/plugins/PrismSpawn.jar")
if jar:
    z = zipfile.ZipFile(io.BytesIO(jar)); hit = set()
    for n in z.namelist():
        if n.endswith(".class") or n.endswith(".yml"):
            b = z.read(n)
            for m in re.findall(rb"spawn\.[a-z\-]{1,30}|lobby-spawn[a-z\-]*", b): hit.add(m.decode())
    print("PS>", sorted(hit)[:40])
PANEL = False
for i in range(8):
    try: M.state(); PANEL = True; break
    except Exception as e: print("panel", e); time.sleep(15)
print("PANEL", PANEL)
if PANEL:
    M.power("stop"); t = time.time()
    while time.time() - t < 120 and M.state() != "offline": time.sleep(4)
    if M.state() != "offline": M.power("kill"); time.sleep(10)
D = "/world/players/data/"
for src, dst in (("144f8ef5-651a-39ec-8f03-154425c43eb5", "f8847e71-5e87-3398-a509-4846463ebf39"),
                 ("7ee8daa5-47ba-3e78-b1c1-353fe9aeac60", "627b3982-ae39-34e1-b0a8-7aa5c7e8a798")):
    b = rd(D + src + ".dat")
    if b:
        old = rd(D + dst + ".dat")
        if old: wr(D + dst + ".dat.bak", old)
        wr(D + dst + ".dat", b); print("OK old data ->", dst)
# MV inventories: drop existing smp-group profile files for these users (fresh import from .dat)
mvi = "/plugins/Multiverse-Inventories/groups/smp"
try:
    for a in c.listdir_attr(mvi):
        if any(u in a.filename for u in ("f8847e71", "627b3982")): c.remove(mvi + "/" + a.filename); print("rm", a.filename)
except Exception as e: print("mvi", e)
# menu
smp = """menu_title: '&8Lendi SMP (Private)'
open_command: smp
register_command: true
size: 27
items:
  go:
    material: GRASS_BLOCK
    slot: 13
    display_name: '&a&lSMP World'
    lore:
      - '&7Sirf allowed players'
    left_click_requirement:
      requirements:
        perm:
          type: has permission
          permission: lendi.smp
      deny_commands:
        - '[message] &cYe world sirf allowed players ke liye hai.'
        - '[close]'
    left_click_commands:
      - '[close]'
      - '[message] &aSMP me ja rahe ho...'
      - '[console] execute in minecraft:smp run tp %player_name% -13 200 20'
      - '[console] effect give %player_name% minecraft:slow_falling 40 0 true'
"""
wr("/plugins/DeluxeMenus/gui_menus/smp_menu.yml", smp)
if not PANEL: raise SystemExit("panel 403: files updated, restart/console needed (/dm reload)")
M.power("start"); t = time.time()
def log():
    return (rd("/logs/latest.log") or b"").decode("utf8", "replace")
while time.time() - t < 400:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(15)
for x in ["lp user f8847e71-5e87-3398-a509-4846463ebf39 permission set lendi.smp true",
          "lp user 627b3982-ae39-34e1-b0a8-7aa5c7e8a798 permission set lendi.smp true",
          "mv modify lobby set respawn-world lobby", "mv modify pvp set respawn-world lobby", "mv modify bedwars set respawn-world lobby",
          "mv modify bw_solo set respawn-world lobby", "mv modify bw_duo set respawn-world lobby", "mv modify bw_squad set respawn-world lobby",
          "execute in minecraft:lobby run gamerule spawn_mobs false", "execute in minecraft:lobby run time set day",
          "execute in minecraft:lobby run kill @e[type=!minecraft:player,type=!minecraft:villager,type=!minecraft:mannequin]",
          "gamerule", "time query daytime", "execute in minecraft:lobby run time query daytime"]:
    print(">", x); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(3)
print("\n".join(l[:200] for l in log().splitlines()[-30:]))
