import sf, zipfile, io, re, json
c=sf.connect()
def ls(p):
    try: return [(a.filename, a.st_size) for a in c.listdir_attr(p)]
    except Exception as e: return str(e)
print(ls("/"))
print(ls("/plugins/BedWars")[:20]); print(ls("/plugins/BedWars/arenas"))
print(ls("/plugins/Duels")); print(ls("/world/datapacks"))
print(ls("/plugins/FancyNpcs"))
import signal
def tmo(*a): raise TimeoutError("jar slow")
signal.signal(signal.SIGALRM,tmo)
for d in ["/cache","/versions","/libraries"]: print(d, ls(d))
try:
    signal.alarm(90)
    import glob
    cand=[n for n,_ in ls("/cache")] if isinstance(ls("/cache"),list) else []
    for n in cand:
        if n.startswith("mojang") and n.endswith(".jar"):
            z=zipfile.ZipFile(c.open("/cache/"+n)); print(z.read("version.json").decode()[:500]); break
    signal.alarm(0)
except Exception as e: print("jar",e)
for f in ["/plugins/FancyNpcs/config.yml"]:
    t=c.open(f).read().decode(); print(f,[l for l in t.splitlines() if 'distance' in l or 'visib' in l])
t=c.open("/plugins/BedWars/arenas/Isles.yml").read().decode(); print(t[:300])
for g in ["/plugins/Geyser-Spigot/config.yml"]:
    t=c.open(g).read().decode(); print(re.findall(r"(?m)^.*(?:auth-type|motd|server-name|port:).*$",t))
print(c.open("/server.properties").read().decode()[:900].replace("\n"," | "))
print(ls("/plugins")); print(ls("/world/players"))
t=c.open("/plugins/PrismSpawn/config.yml").read().decode(); print(t[:1500])
