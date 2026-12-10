import os, re, time
import sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def log():
    with c.open("/logs/latest.log") as f: return f.read().decode("utf8", "replace")
M.power("restart"); time.sleep(40); t = time.time()
while time.time() - t < 400:
    time.sleep(8)
    try:
        L = log()
        if "Done (" in L and M.state() == "running": break
    except Exception: pass
time.sleep(25)
for x in ("bw list", "mv list"): M.api(M.s("/command"), "POST", {"command": x}); time.sleep(5)
L = log().splitlines(); print("LINES", len(L))
for l in L:
    if re.search(r"BW\]|\[BedWars\]|rena|Geyser|Started|Done \(|Duels\]|PrismSpawn\]|NPC|Npc|datapack|Exception|ERROR", l) and "FancyLogger" not in l and "Skin" not in l: print(l[:220])
print("---- tail"); print("\n".join(x[:200] for x in L[-25:]))
