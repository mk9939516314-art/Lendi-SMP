import sf, re
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8", "replace")
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
p = "/plugins/PrismSpawn/config.yml"; t = rd(p)
t = re.sub(r"(?m)^spawn: \{\}\s*$", "spawn:\n  world: lobby\n  x: 0.5\n  y: 100.0\n  z: 0.5\n  yaw: 180.0\n  pitch: 0.0", t)
wr(p, t); print("spawn set:", "world: lobby" in t)
for f in ("lifesteal-worlds.yml", "lifesteal-core.yml", "hearts.yml"):
    print("==", f); print("\n".join(l for l in rd("/plugins/EzLifesteal/" + f).splitlines() if not l.strip().startswith("#"))[:900])
