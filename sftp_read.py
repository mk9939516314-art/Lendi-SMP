import sf, re, zipfile, io
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8", "replace")
for p in ["menus/selector.yml", "npc-presets/smp.yml", "npc-presets/shop.yml"]:
    print("=====", p); print(rd("/plugins/PrismSpawn/" + p)[:5200])
print("=====", "ls"); print(sorted(c.listdir("/plugins/PrismSpawn")))
b = c.open("/plugins/PrismSpawn.jar").read()
z = zipfile.ZipFile(io.BytesIO(b))
print(z.read("plugin.yml").decode()[:3500])
res = [n for n in z.namelist() if not n.endswith(".class")]
print([n for n in res][:40])
