import sf, re, io, zipfile
c = sf.connect()
with c.open("/plugins/Multiverse-Inventories.jar") as f: z = zipfile.ZipFile(io.BytesIO(f.read()))
for n in z.namelist():
    if "LastLocationDestination" in n or "LastLocation" in n and n.endswith(".class"):
        b = z.read(n); print(n, sorted(set(m.decode() for m in re.findall(rb"[ -~]{2,40}", b) if re.search(rb"^[a-z:]{1,12}$|ll|last", m)))[:25])
y = z.read("plugin.yml").decode(); print("\n".join(l for l in y.splitlines() if re.search("last|destination", l, re.I)))
with c.open("/plugins/Multiverse-Inventories/config.yml") as f: t = f.read().decode()
print("\n".join(l for l in t.splitlines() if not l.startswith("#") and l.strip())[:900])
