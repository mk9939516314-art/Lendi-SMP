"""Server STOPPED hone par chalao. Sab kuch SFTP se; purani files backup ho jati hain."""
import sf, io, re, zipfile, yaml, posixpath, time
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, text):
    with c.open(p, "w") as f: f.write(text.encode() if isinstance(text, str) else text)
def mk(p):
    cur = ""
    for part in p.strip("/").split("/"):
        cur += "/" + part
        try: c.stat(cur)
        except IOError: c.mkdir(cur)
def backup(p):
    t = rd(p)
    if t is not None: wr(p + ".before-fix", t)
    return t

# ---- 0. server band hai? (latest.log ka aakhri hissa)
log = rd("/logs/latest.log") or ""
if not re.search(r"Closing Server|Stopping server|ThreadedAnvil|Saving worlds|All chunks are saved", log[-4000:]) and "Done (" in log[-4000:]:
    raise SystemExit("Server abhi chal raha lagta hai - pehle Stop karo")

# ---- 1. world2 -> /smp
z = zipfile.ZipFile("world2.zip"); n = 0
for name in z.namelist():
    if name.endswith("/") or name.endswith("session.lock"): continue
    dst = "/smp/" + name.split("/", 1)[1]
    mk(posixpath.dirname(dst)); wr(dst, z.read(name)); n += 1
print("OK   /smp me", n, "files upload")

# ---- 2. PrismSpawn config: lobby world, double jump, compass menu
t = backup("/plugins/PrismSpawn/config.yml")
t = re.sub(r"(?m)^worlds: \[\]\s*$", "worlds:\n- lobby", t)
wr("/plugins/PrismSpawn/config.yml", t); print("OK   PrismSpawn worlds: lobby")

def item(slot, mat, name, color, lore, actions):
    a = "\n".join(f"    - {x}" for x in actions)
    return (f"  '{slot}':\n    item:\n      ==: org.bukkit.inventory.ItemStack\n      DataVersion: 5023\n"
            f"      id: minecraft:{mat}\n      count: 1\n      components:\n"
            f"        minecraft:lore: '[{{color:\"gray\",italic:0b,text:\"{lore}\"}},{{italic:0b,text:\"\"}},"
            f"{{color:\"yellow\",italic:0b,text:\"» Click to join\"}}]'\n"
            f"        minecraft:custom_name: '{{bold:1b,color:\"{color}\",italic:0b,text:\"{name}\"}}'\n"
            f"      schema_version: 1\n    actions:\n{a}\n    player-head: false\n")
modes = [(10, "grass_block", "Survival", "green", "Classic survival.", ["close", "console:mv tp %player% survival"]),
         (11, "redstone", "Lifesteal", "red", "Steal hearts, survive.", ["close", "console:mv tp %player% lifesteal"]),
         (12, "oak_log", "OneBlock", "yellow", "One block, endless.", ["close", "command:ob"]),
         (14, "oak_sapling", "SkyBlock", "aqua", "Your own sky island.", ["close", "command:island"]),
         (15, "red_bed", "BedWars", "dark_red", "Break beds, win.", ["close", "command:bw join Isles"]),
         (16, "iron_sword", "PvP Duels", "gold", "1v1, 2v2 and queue.", ["close", "command:queue"]),
         (22, "ender_pearl", "Spawn", "white", "Back to the lobby spawn.", ["close", "spawn"])]
old = rd("/plugins/PrismSpawn/menus/selector.yml"); backup("/plugins/PrismSpawn/menus/selector.yml")
head = old.split("items:")[0]
wr("/plugins/PrismSpawn/menus/selector.yml", head + "items:\n" + "".join(item(*m) for m in modes))
print("OK   compass menu: 6 modes + spawn")

# ---- 3. FancyNpcs: bade NPCs, skins, poses
SK = {"survival": "Notch", "lifesteal": "Dinnerbone", "oneblock": "jeb_", "skyblock": "Grumm",
      "bedwars": "CaptainSparklez", "duels": "Technoblade"}
raw = backup("/plugins/FancyNpcs/npcs.yml"); data = yaml.safe_load(raw)
def walk(d):
    for k, v in d.items():
        if isinstance(v, dict):
            if "name" in v and "location" in v: yield v
            else: yield from walk(v)
cnt = 0
for npc in walk(data):
    n = npc["name"]
    if n in SK:
        npc["scale"] = 1.8; npc["turnToPlayer"] = True; npc["turnToPlayerDistance"] = 12
        npc["skin"] = {"identifier": SK[n], "variant": "AUTO", "mirrorSkin": False}
        npc["glowing"] = False; cnt += 1
wr("/plugins/FancyNpcs/npcs.yml", yaml.safe_dump(data, sort_keys=False, allow_unicode=True)); print("OK   NPCs updated:", cnt)

# ---- 4. Floodgate: naam ke aage dot nahi
f = backup("/plugins/floodgate/config.yml")
if f: wr("/plugins/floodgate/config.yml", re.sub(r'(?m)^username-prefix:.*$', 'username-prefix: ""', f)); print('OK   Floodgate prefix hata diya')

# ---- 5. Multiverse: access enforce, Inventories group
m = backup("/plugins/Multiverse-Core/config.yml")
m = re.sub(r"(?m)^(\s*)enforce-access:.*$", r"\1enforce-access: true", m)
wr("/plugins/Multiverse-Core/config.yml", m)
g = backup("/plugins/Multiverse-Inventories/groups.yml")
if "  smp:" not in g:
    g = g.replace("groups:\n", "groups:\n  smp:\n    worlds:\n    - smp\n    - smp_nether\n    - smp_the_end\n    shares:\n    - all\n", 1)
    wr("/plugins/Multiverse-Inventories/groups.yml", g)
print("OK   Multiverse access + smp group")
print("DONE")
