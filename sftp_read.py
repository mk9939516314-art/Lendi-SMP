import sf, re, zlib, gzip, io
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return ""
print("PLUGINS:", sorted(n for n in c.listdir("/plugins") if n.endswith(".jar")))
L = rd("/logs/latest.log").splitlines()
print("\n".join(l[:240] for l in L if re.search(r"PrismSpawn|Geyser-Spigot\]|floodgate\]|FancyNpcs\]|DeluxeMenus\]|ScreamingBedWars|BedWars\]|Duels\]|\[Lifesteal|EzLifesteal\]|ERROR|Disabling|Could not load", l) and "issued" not in l)[:60])
print("== bw/duels data"); print(sorted(c.listdir("/plugins/BedWars"))[:12], sorted(c.listdir("/plugins/Duels"))[:14])
print("== geyser auth"); print("\n".join(l for l in rd("/plugins/Geyser-Spigot/config.yml").splitlines() if re.search(r"auth-type|motd|server-name|port:|address:|passthrough", l)))
print("== server.properties"); print("\n".join(l for l in rd("/server.properties").splitlines() if re.match(r"(motd|server-name|white-list|enforce-whitelist|online-mode|max-players|view-distance|simulation|level-name)", l)))
lv = gzip.open(io.BytesIO(c.open("/smp/level.dat").read())).read() if False else b""
print("== npc cfg"); print("\n".join(l for l in rd("/plugins/FancyNpcs/config.yml").splitlines() if re.search(r"visibility|distance|turn|mute", l)))
print("== bw version"); print(rd("/plugins/BedWars/config.yml")[:0])
