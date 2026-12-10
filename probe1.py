import sf, re
c=sf.connect(); t=c.open("/logs/latest.log").read().decode("utf8","replace").splitlines()
i=[k for k,l in enumerate(t) if "Starting import of world 'bw_solo'" in l][0]
print("\n".join(l[:260] for l in t[i:i+25]))
print("-----")
for l in t[i:]:
    if re.search(r"pvp|bundle|nature|function|forceload|datapack|Forceload|commands|Executed|Unable|Duels|Lobby|BedWars|Arena|Bento|Geyser|lifesteal|Lifesteal|LuckPerms|lp ", l, re.I): print(l[:260])
