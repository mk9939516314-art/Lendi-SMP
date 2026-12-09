import sf, re, stat
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return ""
L = rd("/logs/latest.log").splitlines()
keep = [l[:230] for l in L if re.search(r"smp|PrismSpawn|BentoBox\]|AOneBlock|BSkyBlock|ERROR|Exception|Caused by|Floodgate|Geyser-Spigot\] (Done|Disab)|Done \(|issued server command", l) and "Chunky" not in l]
print("\n".join(keep[-70:]))
print("ls /:", sorted(x for x in c.listdir("/") if not x.startswith(".")))
print("smp dirs:", [a.filename for a in c.listdir_attr("/world/dimensions/minecraft")])
print("plugins PrismSpawn:", "PrismSpawn.jar" in c.listdir("/plugins"))
