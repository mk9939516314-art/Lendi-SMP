import re, sf, io, zipfile
c = sf.connect()
z = zipfile.ZipFile(io.BytesIO(c.open("/plugins/BedWars.jar").read()))
print("JARFILES", [n for n in z.namelist() if n.endswith((".yml", ".json")) and "/" not in n or "shop" in n.lower()][:20])
for n in ("shop.yml", "config.yml"):
    if n in z.namelist():
        t = z.read(n).decode("utf8", "replace")
        if n == "shop.yml":
            print("SHOPJAR", t[:9000])
        else:
            i = t.find("resources:"); print("CFGJAR", t[i:i+900])
