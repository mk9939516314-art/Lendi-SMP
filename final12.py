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
def go(name, world):
    return f"""menu_title: '&8{name}'
open_command: {name}
register_command: true
size: 9
open_requirement:
  requirements:
    never:
      type: has permission
      permission: lendi.never.open.this
  deny_commands:
    - '[console] mv tp %player_name% ll:{world}'
items:
  x:
    material: STONE
    slot: 4
"""
for n, w in (("go_survival", "survival"), ("go_lifesteal", "lifesteal")): wr(f"/plugins/DeluxeMenus/gui_menus/{n}.yml", go(n, w))
cp = "/plugins/DeluxeMenus/config.yml"; cfg = yaml.safe_load(rd(cp))
for n in ("go_survival", "go_lifesteal"): cfg["gui_menus"][n] = {"file": n + ".yml"}
wr(cp, yaml.safe_dump(cfg, sort_keys=False))
np_ = "/plugins/FancyNpcs/npcs.yml"; t = rd(np_)
t = t.replace("mv tp {player} w:survival", "go_survival").replace("mv tp {player} w:lifesteal", "go_lifesteal").replace("value: mvtp smp", "value: smp")
wr(np_, t); print("OK npc actions:", re.findall(r"value: (.*)", t))
M.power("start"); t = time.time()
def log(): return rd("/logs/latest.log") or ""
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(25)
for x in ("mv list", "bw list"): M.api(M.s("/command"), "POST", {"command": x}); time.sleep(4)
L = log().splitlines(); print("==== LOG ====")
for l in L:
    if re.search(r"ERROR|Exception|Could not|Failed|DeluxeMenus\]|Done \(|arena|Arena|Registered command", l) and "FancyLogger" not in l and "Via" not in l: print(l[:200])
