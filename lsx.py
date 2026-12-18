import os, re, mcsetup as M, sf
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return None
def ls(p):
    try: return sorted(c.listdir(p))
    except Exception as e: return "ERR "+str(e)
print("plugins:", ls("/plugins"))
print("floodgate dir:", ls("/plugins/floodgate"))
t = rd("/plugins/floodgate/config.yml"); print("FG cfg:", [l for l in (t or "").splitlines() if re.match(r"\s*(username-prefix|replace-spaces|disconnect|key-file-name)", l)])
t = rd("/plugins/Geyser-Spigot/config.yml"); print("GEYSER:", [l.strip() for l in (t or "").splitlines() if re.match(r"\s*(auth-type|port|address|passthrough|floodgate|command-suggestions)", l)][:12])
print("EzLifesteal:", ls("/plugins/EzLifesteal"))
for g in ("smp","hub","survival","lifesteal"):
    print("MVI", g, ls(f"/plugins/Multiverse-Inventories/groups/{g}"))
print("MVI root:", ls("/plugins/Multiverse-Inventories"))
print("locations.yml:", (rd("/plugins/LendiCore/locations.yml") or "")[:900])
print("usercache:", (rd("/usercache.json") or "")[:600])
print("AOneBlock dir:", ls("/plugins/BentoBox/addons/AOneBlock"))
t = rd("/plugins/BentoBox/addons/AOneBlock/config.yml") or ""
print("AOB cfg:", [l for l in t.splitlines() if re.search(r"(?i)cobble|start|island-height|island-start|default-game-mode|world-name|reset|first-block|blocks", l) and not l.strip().startswith("#")][:20])
print("AOB phases:", ls("/plugins/BentoBox/addons/AOneBlock/phases"))
print("levels:", rd("/world/level.dat") is not None)
