import sf, re
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode()
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
try: c.rename("/plugins/GrimAC.jar", "/plugins/GrimAC.jar.off"); print("OK GrimAC disabled")
except Exception as e: print("grim", e)
m = "/plugins/Multiverse-Core/config.yml"; t = rd(m)
t = re.sub(r"(?m)^(\s*)enable-join-destination:.*$", r"\1enable-join-destination: false", t)
t = re.sub(r"(?m)^(\s*)first-spawn-override:.*$", r"\1first-spawn-override: 'w:lobby'", t)
wr(m, t); print("OK MV join-destination off, first-spawn lobby")
p = "/plugins/PrismSpawn/config.yml"; s = rd(p)
s2 = re.sub(r"(?m)^(\s*)teleport-to-spawn:.*$", r"\1teleport-to-spawn: false", s); wr(p, s2); print("OK PrismSpawn join teleport off", s2 != s)
g = "/plugins/Multiverse-Inventories/groups.yml"; gt = rd(g)
gt2 = re.sub(r"shares: \[all\]", "shares: [all, last_location]", gt); wr(g, gt2); print("OK groups last_location", gt2 != gt)
