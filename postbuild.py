import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return ""
def cmd(x, w=3):
    print("  >", x, flush=True)
    for i in range(8):
        try: M.api(M.s("/command"), "POST", {"command": x}); break
        except Exception as e: print("   retry", e); time.sleep(15)
    time.sleep(w)
t = time.time()
while time.time() - t < 600:
    if M.state() == "running" and "Done (" in rd("/logs/latest.log"): break
    time.sleep(8)
time.sleep(20); mark = len(rd("/logs/latest.log"))
for w in ("survival", "lifesteal"):
    for x in (f"chunky world {w}", "chunky center 0 0", "chunky radius 1500", "chunky border add", "chunky start"): cmd(x, 3)
for x in ("mv list", "bw list", "plugins", "datapack list"): cmd(x, 4)
time.sleep(10)
L = rd("/logs/latest.log")
print("==== LOG ERRORS ====")
for l in L.splitlines():
    if re.search(r"ERROR|Exception|Could not load|Failed to|Disabling", l) and "Via" not in l: print(l[:220])
print("==== LOG KEY LINES ====")
for l in L[mark - 4000:].splitlines():
    if re.search(r"Chunky|\[Multiverse|Enabled plugin|Done \(|Geyser", l): print(l[:200])
print("ROOT", sorted(c.listdir("/")), "\nWORLD DIMS", sorted(c.listdir("/world/dimensions/minecraft")))
