import sf, os, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
try: print("STATE", M.state())
except Exception as e: print("STATE err", e)
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return f"<ERR {e}>"
for d in ("/", "/world/datapacks", "/plugins/FancyNpcs", "/world/dimensions/minecraft"):
    try: print(d, sorted(e.filename for e in c.listdir_attr(d)))
    except Exception as e: print(d, "ERR", e)
print("---npcs.yml", rd("/plugins/FancyNpcs/npcs.yml")[:1500])
g = rd("/plugins/Geyser-Spigot/config.yml"); i = g.find("bedrock:"); print("---geyser", g[i:i+900])
L = rd("/logs/latest.log").splitlines(); print("---log tail"); print("\n".join(l[:200] for l in L[-40:]))
print("---errors"); print("\n".join(l[:200] for l in L if "ERROR" in l or "Exception" in l)[:3000])
