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
    tree("/plugins/PrismSpawn", 3)
    for n, f, sz in ls("/plugins/PrismSpawn"):
        if f and n.endswith((".yml", ".json")) and sz < 30000: show("/plugins/PrismSpawn/" + n, None, 120)
    show("/plugins/Essentials/config.yml", r"spawn|respawn|newbies|teleport-safety|gamemode")
    show("/plugins/Multiverse-Core/config.yml", r"join|spawn")
    show("/plugins/EzLifesteal/lifesteal-core.yml", r"heart|default|max|min", 40)
    tree("/plugins/EzLifesteal", 2)
    show("/logs/latest.log", r"PrismSpawn|Lifesteal\]|join", 25)
