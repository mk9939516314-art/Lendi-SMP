import sf, yaml
c = sf.connect()
with c.open("/plugins/FancyNpcs/npcs.yml") as f: d = yaml.safe_load(f.read().decode())
for k, v in d["npcs"].items():
    print(v["name"], "actions=", v.get("actions"), "| interactionCooldown=", v.get("interactionCooldown"), "| collidable", v.get("collidable"), "| keys", [x for x in v.keys() if x not in ("skin","location","scale","displayName")][:25])
with c.open("/plugins/FancyNpcs/config.yml") as f: t = f.read().decode()
print("\n".join(l for l in t.splitlines() if not l.strip().startswith("#") and l.strip())[:900])
