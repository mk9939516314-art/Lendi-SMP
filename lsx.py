import os, re, sf, gzip
c = sf.connect()
t = c.open("/logs/latest.log").read().decode("utf8","replace").splitlines()
print("\n".join(l[:260] for l in t if re.search(r"(?i)deluxe|duels_menu|WARN|ERROR|Exception|bw |BedWars|arena|teleport", l))[-6000:])
print("=== BW arena file"); 
for n in c.listdir("/plugins/BedWars/arenas")[:5]: print(n)
