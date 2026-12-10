import sf, re
c = sf.connect(); p = "/plugins/PrismSpawn/config.yml"
with c.open(p) as f: t = f.read().decode()
t2 = re.sub(r"(?m)^(\s*)void-teleport:.*$", r"\1void-teleport: false", t)
with c.open(p + ".before-void", "w") as f: f.write(t.encode())
with c.open(p, "w") as f: f.write(t2.encode())
print("OK void-teleport off:", t2 != t)
