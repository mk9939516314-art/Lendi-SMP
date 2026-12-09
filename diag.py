"""Sirf padhta hai, server pe kuch nahi badalta."""
import json, re
import mcsetup as m

def connect():
    m.KEY = m.CI
    for x in json.loads(m.api(""))["data"]:
        a = x["attributes"]
        if any(p["attributes"]["port"] == m.PORT for p in a["relationships"]["allocations"]["data"]):
            m.SID = a["identifier"]; return
    raise SystemExit("server nahi mila")

def ls(d):
    try:
        return [(f["attributes"]["name"], f["attributes"]["is_file"], f["attributes"]["size"])
                for f in json.loads(m.api(m.s("/files/list?directory=" + m.q(d))))["data"]]
    except Exception as e:
        return []

def tree(d, depth):
    for name, isfile, size in ls(d):
        print(f"{d.rstrip('/')}/{name}" + (f"  {size}" if isfile else "/"))
        if not isfile and depth > 1 and name not in ("libraries", "cache", "versions"):
            tree(f"{d.rstrip('/')}/{name}", depth - 1)

def show(p, grep=None, limit=200):
    print(f"\n===== {p}")
    try: text = m.read(p)
    except Exception as e: print("nahi padh paye:", e); return
    text = re.sub(r"/\d+\.\d+\.\d+\.\d+:\d+", "/<ip>", text)
    lines = [l for l in text.splitlines() if not grep or re.search(grep, l, re.I)]
    print("\n".join(lines[-limit:]))

if __name__ == "__main__":
    connect()
    import gzip
    url = json.loads(m.api(m.s("/files/download?file=" + m.q("/logs/2026-12-09-3.log.gz"))))["attributes"]["url"]
    L = gzip.decompress(m.http(url)).decode("utf8", "replace").splitlines()
    i = next(i for i, l in enumerate(L) if "Starting import of world" in l)
    print("\n".join(l[:300] for l in L[i-2:i+60]))
    j = next((i for i, l in enumerate(L) if "NoClassDefFoundError" in l), None)
    if j: print("-----"); print("\n".join(l[:300] for l in L[j-5:j+3]))
    print("-----"); print("\n".join(l[:300] for l in L if re.search(r"bedwars|duels|deluxemenus|npc|bentobox\].*(error|warn)", l, re.I) and "issued" not in l and "> " not in l)[:6000])
    show("/logs/latest.log", r"bedwars|\[bw|\[duels|deluxemenus|fancynpcs|arena|kit", 40)
    show("/plugins/Duels/lobby.json"); show("/plugins/Multiverse-Core/worlds.yml", r"^\S|environment|generator:")
