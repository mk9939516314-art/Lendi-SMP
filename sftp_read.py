import sf, json, re, hashlib, uuid, stat
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception as e: return ""
def ls(p):
    try: return [(a.filename, stat.S_ISDIR(a.st_mode), a.st_size) for a in c.listdir_attr(p)]
    except Exception: return []
def off(name): 
    h = bytearray(hashlib.md5(("OfflinePlayer:" + name).encode()).digest()); h[6] = h[6] & 0x0f | 0x30; h[8] = h[8] & 0x3f | 0x80
    return str(uuid.UUID(bytes=bytes(h)))
uc = json.loads(rd("/usercache.json") or "[]")
print("usercache:", len(uc))
data = set(n[:-4] for n, d, s in ls("/world/dimensions/minecraft") if False)
import io, zipfile
z = zipfile.ZipFile("world2.zip")
w2 = {n.split("/")[-1][:-4] for n in z.namelist() if "/players/data/" in n and n.endswith(".dat")}
print("world2 players:", len(w2))
for e in uc:
    n = e["name"]; base = n.lstrip(".")
    print(f"{n:20} uuid={e['uuid']} match_offline_of_name={off(n) in w2} match_offline_of_base={off(base) in w2}")
print("== floodgate cfg"); print("\n".join(l for l in rd("/plugins/floodgate/config.yml").splitlines() if re.match(r"\s*(username-prefix|replace-spaces|disconnect|player-link|enable-global|allow-)", l)))
print("== MVI"); print(rd("/plugins/Multiverse-Inventories/groups.yml")); print("\n".join(l for l in rd("/plugins/Multiverse-Inventories/config.yml").splitlines() if not l.strip().startswith("#"))[:900])
print("== LP"); print([n for n, d, s in ls("/plugins/LuckPerms")])
print("== prism"); print(ls("/plugins/PrismSpawn"))
print("== world players dir"); print(len(ls("/world/players/data")))
print("== old-lobby-backup"); print([n for n, d, s in ls("/old-lobby-backup")])
