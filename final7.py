import sf, yaml
c = sf.connect(); p = "/plugins/EzLifesteal/lifesteal-worlds.yml"
with c.open(p) as f: d = yaml.safe_load(f.read().decode())
o = d.setdefault("world-overrides", {})
for w in ["bw_solo","bw_duo","bw_squad","smp","smp_nether","smp_the_end","bskyblock_world","bskyblock_world_nether","bskyblock_world_the_end","oneblock_world","oneblock_world_nether","oneblock_world_the_end","pvp","bedwars","lobby"]:
    o[w] = {"hearts-per-kill": 0.0, "hearts-lost-on-death": 0.0, "ban-when-zero": False}
with c.open(p, "w") as f: f.write(yaml.safe_dump(d, sort_keys=False).encode())
print("ok", len(o))
