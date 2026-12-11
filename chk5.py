import sf, json
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8", "replace")
for p in ("/plugins/Multiverse-Inventories/groups/smp/RedshotOG.json",):
    t = rd(p); print("==", p, len(t))
    try:
        d = json.loads(t)
        def walk(o, path=""):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("inventoryContents", "armorContents", "enderChestContents", "offHandItem"): print(path + k, "<items>", str(v)[:60]); continue
                    walk(v, path + k + ".")
            else: print(path[:-1], "=", str(o)[:120])
        walk(d)
    except Exception as e: print(t[:1200], e)
import time
print("MTIME", [(a.filename, time.strftime("%H:%M", time.gmtime(a.st_mtime))) for a in c.listdir_attr("/plugins/Multiverse-Inventories/groups/smp") if a.filename.startswith("RedshotOG")])
print("EZ", [(a.filename, a.st_size) for a in c.listdir_attr("/plugins/EzLifesteal")])
