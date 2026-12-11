import os, re, json, time, sf, mcsetup as M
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
def menu(n, title, mat, world):
    return f"""menu_title: '&8{title}'
open_command: {n}
register_command: true
size: 9
items:
  go:
    material: {mat}
    slot: 4
    display_name: '&a&l{title}'
    left_click_commands:
      - '[close]'
      - '[console] lendigo %player_name% {world}'
"""
wr("/plugins/DeluxeMenus/gui_menus/go_survival.yml", menu("go_survival", "Survival", "GRASS_BLOCK", "survival"))
wr("/plugins/DeluxeMenus/gui_menus/go_lifesteal.yml", menu("go_lifesteal", "Lifesteal", "REDSTONE_BLOCK", "lifesteal"))
print("OK go_survival/go_lifesteal = click button menus")
lb = rd("/plugins/Duels/lobby.json"); print("LOBBY.JSON before:", (lb or "")[:300])
try:
    d = json.loads(lb)
    def fix(o):
        if isinstance(o, dict):
            if "world" in o and "x" in o: o.update({"world": "lobby", "x": 0.5, "y": 100.0, "z": 0.5})
            for v in o.values(): fix(v)
    fix(d); wr("/plugins/Duels/lobby.json", json.dumps(d, indent=2)); print("OK duels lobby set:", json.dumps(d)[:200])
except Exception as e: print("lobby.json parse", e)
M.power("start"); t = time.time()
def log(): return rd("/logs/latest.log") or ""
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(15)
for l in log().splitlines():
    if re.search(r"Duels|ERROR|Exception|Done \(|LendiCore", l) and "FancyLogger" not in l and "Via" not in l: print(l[:200])
