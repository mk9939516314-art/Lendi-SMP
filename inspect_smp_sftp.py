"""Read-only SFTP inspection of RedshotOG identity and smp player data."""
import json, re, sys
import sf

NAME = "RedshotOG"
BEDROCK_UUID = "f8847e71-5e87-3398-a509-4846463ebf39"
sftp = sf.connect()

def read(path):
    try:
        with sftp.open(path, "rb") as f:
            return f.read()
    except Exception as e:
        print("READ-UNAVAILABLE", path, type(e).__name__, str(e)[:160])
        return b""

def ls(path):
    try:
        return sftp.listdir_attr(path)
    except Exception as e:
        print("LIST-UNAVAILABLE", path, type(e).__name__, str(e)[:160])
        return []

print("SFTP_CONNECTED")
print("SERVER_ROOT", sorted(x.filename for x in ls("/") )[:100])

cache = read("/usercache.json")
if cache:
    try:
        entries = json.loads(cache.decode("utf-8", "replace"))
        print("\nUSERCACHE_MATCHES")
        for e in entries:
            n = str(e.get("name", ""))
            if n.casefold() in {NAME.casefold(), ("." + NAME).casefold()}:
                print("name=%r uuid=%s expiresOn=%s" % (n, e.get("uuid"), e.get("expiresOn")))
    except Exception as e:
        print("USERCACHE_PARSE_ERROR", type(e).__name__, str(e)[:160])

for p in ["/plugins/Geyser-Spigot/config.yml", "/plugins/floodgate/config.yml",
          "/plugins/Floodgate/config.yml", "/plugins/Multiverse-Core/worlds.yml"]:
    data = read(p)
    if data:
        print("\nCONFIG", p)
        lines = data.decode("utf-8", "replace").splitlines()
        for i, line in enumerate(lines):
            if re.search(r"username-prefix|replace-spaces|auth-type|^worlds:|^  smp:|smp", line, re.I):
                print("%d: %s" % (i+1, line[:300]))

for root in ["/smp", "/world"]:
    print("\nWORLD", root)
    for sub in ["playerdata", "stats", "advancements"]:
        path = root + "/" + sub
        entries = ls(path)
        names = sorted(x.filename for x in entries)
        print(sub, "count=", len(names))
        if sub == "playerdata":
            for n in names:
                if n.lower().endswith(".dat"):
                    print("PLAYERDATA", n)
    for sub in ["level.dat", "uid.dat"]:
        data = read(root + "/" + sub)
        if data:
            print("WORLD_FILE", root + "/" + sub, "bytes=", len(data))

log = read("/logs/latest.log")
if log:
    print("\nLOG_MATCHES")
    lines = log.decode("utf-8", "replace").splitlines()
    hits = [x for x in lines if re.search(r"RedshotOG|UUID of player|Floodgate|Geyser", x, re.I)]
    for line in hits[-100:]:
        print(line[:600])

print("\nREAD_ONLY_COMPLETE - no server files modified")
try:
    sftp.close()
except Exception:
    pass
