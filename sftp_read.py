import sf, re, stat
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception as e: return ""
def tree(p, d=2, pre=""):
    try: items = c.listdir_attr(p)
    except Exception: return
    for a in sorted(items, key=lambda a: a.filename):
        isd = stat.S_ISDIR(a.st_mode)
        print(f"{pre}{p.rstrip('/')}/{a.filename}" + ("/" if isd else f"  {a.st_size}"))
        if isd and d > 1: tree(p.rstrip("/") + "/" + a.filename, d - 1, pre)
tree("/old-lobby-backup/datapacks", 3); tree("/world/datapacks", 3); tree("/old-lobby-backup/data", 3)
tree("/plugins/PrismSpawn/menus", 2); tree("/plugins/PrismSpawn/npc-presets", 2); tree("/plugins/PrismSpawn/lang", 1)
for f in ["hotbar.yml", "npc-life.yml"]:
    print("=====", f); print(rd("/plugins/PrismSpawn/" + f))
print("=====", "config.yml"); print(rd("/plugins/PrismSpawn/config.yml")[:3500])
