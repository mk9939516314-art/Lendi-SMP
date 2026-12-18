import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception: return None
def cmd(x, w=3): print(" >", x); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
M.power("start"); t = time.time()
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in (rd("/logs/latest.log") or "") and M.state() == "running": break
    except Exception: pass
time.sleep(25)
for x in ("plugins", "mv list", "gamerule keep_inventory"): cmd(x, 4)
L = (rd("/logs/latest.log") or "").splitlines()
print("\n".join(l[:200] for l in L if re.search(r"LendiCore|ERROR|Exception|Floodgate|floodgate|EzLifesteal|Geyser.*(Started|port)|Done \(|Plugins \(|Worlds", l) and "FancyAnalytics" not in l)[-3000:])
print("AOB phases0:", (rd("/plugins/BentoBox/addons/AOneBlock/phases/0_plains.yml") or "")[:900])
try: print("AOB blueprints:", c.listdir("/plugins/BentoBox/addons/AOneBlock/blueprints"))
except Exception as e: print(e)
t = rd("/plugins/BentoBox/addons/AOneBlock/config.yml") or ""
print("AOB cfg grep:", [l for l in t.splitlines() if re.search(r"(?i)cobble|start|block", l) and not l.strip().startswith("#")][:20])
