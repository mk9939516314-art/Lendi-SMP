import os, re, time, uuid, hashlib
import sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def log():
    with c.open("/logs/latest.log") as f: return f.read().decode("utf8", "replace")
def cmd(x, w=5):
    print("  >", x, flush=True); M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
def off(n):
    h = bytearray(hashlib.md5(("OfflinePlayer:" + n).encode()).digest()); h[6] = (h[6] & 15) | 0x30; h[8] = (h[8] & 0x3f) | 0x80
    return str(uuid.UUID(bytes=bytes(h)))
full = log(); mark = len(full)
for w in ("bw_solo", "bw_duo", "bw_squad"): cmd(f"mv import {w} normal -g VoidGen --skip-folder-check", 12)
cmd("mv import smp_the_end the_end", 10)
for w in ("bw_solo", "bw_duo", "bw_squad"):
    cmd(f"execute in minecraft:{w} run forceload add 0 0", 6)
    cmd(f"execute in minecraft:{w} run fill -4 150 -4 4 150 4 minecraft:white_stained_glass", 4)
    cmd(f"execute in minecraft:{w} run fill -5 151 -5 5 153 5 minecraft:glass hollow", 3)
    cmd(f"execute in minecraft:{w} run fill -4 151 -4 4 152 4 minecraft:air", 3)
    cmd(f"execute in minecraft:{w} run gamerule spawn_mobs false", 3)
for n in ("Spiderxswastik", "RedshotOG"): cmd(f"lp user {off(n)} permission set lendi.smp true", 4)
cmd("execute in minecraft:smp positioned -13 64 20 positioned over motion_blocking run setworldspawn ~ ~ ~", 5)
cmd("mv list", 4); cmd("bw list", 4)
time.sleep(5); L = log()
print("==== NEW LOG ====")
print("\n".join(l[:250] for l in L[mark:].splitlines() if not l.startswith("[") or re.search(r"imported|valid|ERROR|WARN|Exception|Unknown|Incorrect|arena|Arena|NORMAL|NETHER|THE_END|Set lendi|world", l)))
print("==== STARTUP PROBLEMS ====")
S = full[:mark].splitlines(); k = [i for i, l in enumerate(S) if "Done (" in l]
for l in S[(k[-1] - 1500 if k else 0):]:
    if re.search(r"ERROR|Exception|Could not|Failed|Disabling|disabled|Invalid|invalid|not found|PrismSpawn|BentoBox|Geyser|Duels|BedWars", l) and "FancyLogger" not in l: print(l[:230])
