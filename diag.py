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
    print("state", m.state())
    tree("/world/dimensions", 3); tree("/logs", 1)
    show("/server.properties", r"^(level|server-port)")
    show("/logs/latest.log", r"lobby|mv import|VoidGen|Multiverse|ERROR|Exception|Stopping|Done \(|crash|Failed", 80)
    import gzip
    old = sorted(n for n, f, s in ls("/logs") if n.endswith(".gz"))[-4:]
    for n in old:
        try:
            url = json.loads(m.api(m.s("/files/download?file=" + m.q("/logs/" + n))))["attributes"]["url"]
            t = gzip.decompress(m.http(url)).decode("utf8", "replace")
            print("=====", n)
            print("\n".join([l[:260] for l in t.splitlines() if re.search(r"lobby|issued server command: /mv|\[Multiverse|VoidGen|import|ERROR|Exception|Caused by|Done \(", l, re.I)][:40]))
        except Exception as e: print(n, e)
