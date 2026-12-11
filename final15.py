import os, re, json, time, yaml, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
if M.state() != "offline": M.power("kill"); time.sleep(10)
p = "/plugins/FancyNpcs/npcs.yml"; t0 = rd(p); wr(p + ".before-final15", t0)
d = yaml.safe_load(t0)
for k, v in d["npcs"].items():
    cmd = {"survival": "go_survival", "lifesteal": "go_lifesteal"}.get(v["name"])
    if cmd:
        a = {"1": {"action": "player_command", "value": cmd}}
        v["actions"] = {"ANY_CLICK": dict(a), "RIGHT_CLICK": dict(a), "LEFT_CLICK": dict(a)}
        v["interactionCooldown"] = 1.0
wr(p, yaml.safe_dump(d, sort_keys=False, allow_unicode=True))
print("OK npc actions -> player_command")
# read-only EzLifesteal inspection
for root in ["/plugins/EzLifesteal"]:
    for e in c.listdir_attr(root):
        print("EZ", e.filename, e.st_size)
for fn in ["lifesteal-core.yml", "lifesteal-worlds.yml", "admin.yml"]:
    t1 = rd("/plugins/EzLifesteal/" + fn) or ""
    print("====", fn); print("\n".join(l for l in t1.splitlines() if l.strip() and not l.strip().startswith("#"))[:1800])
M.power("start"); t = time.time()
def log(): return rd("/logs/latest.log") or ""
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(10)
for l in log().splitlines():
    if re.search(r"FancyNpcs|ERROR|Exception|Done \(", l) and "Via" not in l: print(l[:200])
