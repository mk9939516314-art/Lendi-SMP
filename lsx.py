import os, re, mcsetup as M, sf
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return None
t = rd("/plugins/BentoBox/addons/AOneBlock/phases/0_plains.yml") or ""
print("PH0:", "\n".join(l for l in t.splitlines() if not l.strip().startswith("#") and l.strip())[:1500])
b = rd("/plugins/BentoBox/addons/AOneBlock/blueprints/default.json") or ""
print("BP len", len(b), "cobble" , b.lower().count("cobble"), b[:600])
print("ob in cfg:", [l for l in (rd("/plugins/BentoBox/addons/AOneBlock/config.yml") or "").splitlines() if re.search(r"(?i)cobble|first|start-|island-height|safety|generator", l)][:20])
