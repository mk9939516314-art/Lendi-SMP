import sf, os, time, gzip, io, re, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return f"<ERR {e}>"
def cmd(x, w=5): M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
n0 = len(rd("/logs/latest.log"))
for x in ("npc list", "npc help", "mv list", "datapack list", "geyser help"): cmd(x, 4)
L = rd("/logs/latest.log")[n0:]; print("---CMD OUTPUT"); print(L[:3500])
print("---archived logs", sorted(e.filename for e in c.listdir_attr("/logs")))
for e in c.listdir_attr("/logs"):
    if e.filename.endswith(".gz"):
        t = gzip.decompress(c.open("/logs/" + e.filename, "rb").read()).decode("utf8", "replace")
        print("==", e.filename, len(t)); 
        for l in t.splitlines():
            if re.search(r"FancyNpcs|npc|Npc|NPC|datapack|function|LendiCore", l) and "Via" not in l: print(l[:230])
