import sf, re, io, zipfile, hashlib, uuid
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read()
z = zipfile.ZipFile(io.BytesIO(rd("/plugins/Multiverse-Inventories.jar"))); hit = set()
for n in z.namelist():
    b = z.read(n)
    for m in re.findall(rb"[A-Za-z_\-\.]{0,24}(?:last_?location|last-location|LAST_LOCATION|bed_?spawn|BED_SPAWN)[A-Za-z_\-]{0,20}", b, re.I): hit.add(m.decode())
print("MVI>", sorted(hit)[:20])
for n in z.namelist():
    if n.endswith(".yml") or "shares" in n.lower(): print("F", n)
print(rd("/plugins/Multiverse-Inventories/config.yml").decode()[:1500])
w = rd("/plugins/Multiverse-Core/worlds.yml").decode()
i = w.find("\nsmp:"); print(w[i:i+400] if i >= 0 else [l for l in w.splitlines() if "smp" in l])
print([a.filename for a in c.listdir_attr("/plugins/Multiverse-Inventories")])
