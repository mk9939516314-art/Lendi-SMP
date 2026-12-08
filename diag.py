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
    tree("/plugins/FancyNpcs", 2); tree("/plugins/EzLifesteal", 2); tree("/plugins/BedWars", 3); tree("/plugins/BentoBox", 2)
    show("/plugins/FancyNpcs/npcs.yml", limit=150)
    for n, isfile, _ in ls("/plugins/EzLifesteal"):
        if isfile and n.endswith(".yml") and "world" in n: show("/plugins/EzLifesteal/" + n)
    show("/plugins/EzLifesteal/config.yml", r"world|^\S")
    show("/plugins/Multiverse-Core/config.yml", r"spawn|join|destination")
    import urllib.request
    for u in ["https://api.github.com/repos/ScreamingSandals/BedWars/releases?per_page=3",
              "https://hangar.papermc.io/api/v1/projects/ScreamingBedWars/versions?limit=3&platform=PAPER",
              "https://api.modrinth.com/v2/project/viabackwards/version?loaders=%5B%22paper%22%5D"]:
        try:
            d = json.loads(m.http(u))
            if "github" in u: print([(r["tag_name"], [a["browser_download_url"] for a in r["assets"]]) for r in d])
            elif "hangar" in u: print([(r["name"], r["downloads"].get("PAPER")) for r in d["result"]])
            else: print("viabackwards", d[0]["version_number"])
        except Exception as e: print(u, e)
