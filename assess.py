import sf, os, mcsetup as M
M.KEY = os.environ.get("PANEL_KEY", "").strip(); M.SID = "a8cf0a4a"
try: print("PANEL_STATE", M.state())
except BaseException as e: print("PANEL_ERR", repr(e)[:100])
c = sf.connect()
def ls(p):
    try: return sorted(c.listdir(p))
    except Exception as e: return "ERR " + str(e)[:40]
print("ROOT", ls("/"))
print("PLUGINS", ls("/plugins"))
print("WORLD", ls("/world")); print("DIMS", ls("/world/dimensions/minecraft"))
for w in ("lobby", "smp", "lifesteal", "oneblock", "bw_solo"): print("REGION", w, len(ls("/world/dimensions/minecraft/%s/region" % w)) if isinstance(ls("/world/dimensions/minecraft/%s/region" % w), list) else "none")
print("LENDICORE", ls("/plugins/LendiCore"))
try: print("LOGHEAD", c.open("/logs/latest.log").read().decode("utf8","replace")[:600])
except Exception as e: print("nolog", e)
