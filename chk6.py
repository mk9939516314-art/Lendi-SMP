import sf, re, gzip, io
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read()
txt = rd("/logs/latest.log").decode("utf8", "replace")
names = sorted(a.filename for a in c.listdir_attr("/logs") if a.filename.endswith(".gz"))[-3:]
for n in names: txt = gzip.decompress(rd("/logs/" + n)).decode("utf8", "replace") + "\n" + txt
for l in txt.splitlines():
    if re.search(r"logged in with entity|lost connection|Teleported|issued server command|left the game|Disconnect|Multiverse-Inventories\]", l) and re.search(r"RedshotOG|Multiverse-Inv", l): print(l[:200])
