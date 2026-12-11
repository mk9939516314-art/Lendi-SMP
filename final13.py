import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, t):
    with c.open(p, "w") as f: f.write(t if isinstance(t, bytes) else t.encode())
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
if M.state() != "offline": M.power("kill"); time.sleep(10)
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("OK jar uploaded")
h = rd("/plugins/DeluxeMenus/gui_menus/hub.yml")
h = re.sub(r"(?s)open_command:.*?register_command: true", "open_command: lendi_unused_hub\nregister_command: false", h, count=1); wr("/plugins/DeluxeMenus/gui_menus/hub.yml", h)
for p in ("/plugins/DeluxeMenus/gui_menus/smp_menu.yml", "/plugins/DeluxeMenus/gui_menus/go_survival.yml", "/plugins/DeluxeMenus/gui_menus/go_lifesteal.yml",
          "/plugins/DeluxeMenus/gui_menus/modes.yml", "/plugins/PrismSpawn/menus/selector.yml"):
    t0 = rd(p)
    if t0 is None: continue
    t1 = re.sub(r"mv tp (%player%|%player_name%) ll:(\w+)", r"lendigo \1 \2", t0)
    t1 = re.sub(r"mv tp (%player%|%player_name%) w:(survival|lifesteal)\b", r"lendigo \1 \2", t1)
    if t1 != t0: wr(p, t1); print("OK lendigo in", p)
M.power("start"); t = time.time()
def log(): return rd("/logs/latest.log") or ""
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(20)
for x in ("plugins",): M.api(M.s("/command"), "POST", {"command": x}); time.sleep(4)
for l in log().splitlines():
    if re.search(r"LendiCore|lendi|ERROR|Exception|Could not load|Done \(", l) and "FancyLogger" not in l and "Via" not in l: print(l[:220])
