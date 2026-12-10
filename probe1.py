import sf, zipfile, io, re, json
c=sf.connect()
def ls(p):
    try: return [(a.filename, a.st_size) for a in c.listdir_attr(p)]
    except Exception as e: return str(e)
print(ls("/"))
print(ls("/plugins/BedWars")[:20]); print(ls("/plugins/BedWars/arenas"))
print(ls("/plugins/Duels")); print(ls("/world/datapacks"))
print(ls("/plugins/FancyNpcs"))
for jar in ["/server.jar","/paper.jar"]:
    try:
        b=c.open(jar).read(); z=zipfile.ZipFile(io.BytesIO(b)); print(jar,len(b),[n for n in z.namelist() if 'version' in n.lower()][:10])
        for n in z.namelist():
            if n.endswith('.jar') and 'versions/' in n:
                zz=zipfile.ZipFile(io.BytesIO(z.read(n)))
                if 'version.json' in zz.namelist(): print(zz.read('version.json').decode()[:600])
        if 'version.json' in z.namelist(): print(z.read('version.json').decode()[:600])
    except Exception as e: print(jar,e)
for f in ["/plugins/FancyNpcs/config.yml"]:
    t=c.open(f).read().decode(); print(f,[l for l in t.splitlines() if 'distance' in l or 'visib' in l])
t=c.open("/plugins/BedWars/arenas/Isles.yml").read().decode(); print(t[:300])
for g in ["/plugins/Geyser-Spigot/config.yml"]:
    t=c.open(g).read().decode(); print(re.findall(r"(?m)^.*(?:auth-type|motd|server-name|port:).*$",t))
print(c.open("/server.properties").read().decode()[:900].replace("\n"," | "))
print(ls("/plugins")); print(ls("/world/players"))
t=c.open("/plugins/PrismSpawn/config.yml").read().decode(); print(t[:1500])
