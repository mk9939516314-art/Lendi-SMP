import sf, os, time, re, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return f"<ERR {e}>"
def cmd(x, w=3):
    n = len(rd("/logs/latest.log")); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
    out = [l[l.find("]: ")+3:][:160] for l in rd("/logs/latest.log")[n:].splitlines() if "Chunky" not in l and l.strip()]
    print(">", x, "=>", " | ".join(out[:14]))
cmd("chunky pause", 2)
for x in ("npc list", "mv list"): cmd(x, 4)
for p in ("147 73 155", "123 64 47", "232 71 125", "687 65 161", "0 100 0"):
    cmd(f"execute in minecraft:duels if block {p} minecraft:air", 2)
cmd("execute in minecraft:lobby if block 0 99 0 minecraft:air", 2)
cmd("execute in minecraft:smp if block -13 63 20 minecraft:air", 2)
cmd("worldborder get", 2)
cmd("chunky continue", 2)
L = rd("/logs/latest.log").splitlines()
print("--- errors since boot"); print("\n".join(l[:220] for l in L if re.search(r"ERROR|Exception|Disabling|Could not", l) and "FancyAnalytics" not in l)[:2500])
print("--- geyser"); print("\n".join(l[:200] for l in L if "Geyser" in l and re.search(r"Started|port|Done|ERROR|WARN", l))[:1200])
