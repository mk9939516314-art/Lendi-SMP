import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception: return None
def wr(p, d):
    with c.open(p, "wb") as f: f.set_pipelined(True); f.write(d if isinstance(d, bytes) else d.encode())
def ex(p):
    try: c.stat(p); return True
    except IOError: return False
def rm(p):
    try: c.remove(p); return True
    except Exception: return False
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
if M.state() != "offline": M.power("kill"); time.sleep(10)
print("server offline")
for a, b in (("/plugins/floodgate-spigot.jar", "/plugins/floodgate-spigot.jar.off"), ("/plugins/EzLifesteal.jar", "/plugins/EzLifesteal.jar.off")):
    if ex(a):
        if ex(b): rm(b)
        c.rename(a, b); print("disabled", a)
g = "/plugins/Geyser-Spigot/config.yml"; t = rd(g)
if t:
    t2 = re.sub(r"(?m)^(\s*)auth-type:.*$", r"\1auth-type: offline", t); wr(g, t2); print("geyser auth-type offline")
fgd = "/plugins/floodgate/config.yml"; t = rd(fgd)
if t: wr(fgd, re.sub(r'(?m)^(\s*username-prefix:).*$', r'\1 ""', t)); print("floodgate prefix cleared (jar disabled anyway)")
# floodgate-uuid profile out of the way
for f in c.listdir("/world/players/data"):
    if f.startswith("00000000-0000-0000"):
        wr("/world/players/data/" + f + ".bak", c.open("/world/players/data/" + f).read()); rm("/world/players/data/" + f); print("removed floodgate dat", f)
# MVI profiles + LendiCore saved locations reset
n = 0
for grp in c.listdir("/plugins/Multiverse-Inventories/groups"):
    d = "/plugins/Multiverse-Inventories/groups/" + grp
    try:
        for f in c.listdir(d):
            if f.endswith(".json"): rm(d + "/" + f); n += 1
    except Exception: pass
print("MVI profiles removed", n)
rm("/plugins/LendiCore/locations.yml"); rm("/plugins/LendiCore/config.yml")
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("LendiCore uploaded")
# stale cached name->uuid
rm("/usercache.json")
