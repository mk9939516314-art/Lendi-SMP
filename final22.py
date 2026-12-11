import os, re, time, tempfile, sf, mcsetup as M
import nbtlib
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
D="/world/players/data"; TG=D+"/b18297a0-3895-388b-84df-42b1f813b4f5.dat"; SRC=D+"/9d9c1b36-2205-69ba-95e5-25dab75f81d8.dat"
def rd(p):
    with c.open(p) as fh: return fh.read()
def wr(p,b):
    with c.open(p,"wb") as fh: fh.write(b)
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
cur=rd(TG); wr(TG+".bak22",cur)
pc=tempfile.mktemp(); open(pc,"wb").write(cur); cn=nbtlib.load(pc)
ps=tempfile.mktemp(); open(ps,"wb").write(rd(SRC)); sn=nbtlib.load(ps)
for k in ("Dimension","Pos","Rotation","Motion","OnGround","fall_distance","FallDistance"):
    if k in cn: sn[k]=cn[k]
for k in ("XpLevel","XpTotal"): pass
out=tempfile.mktemp(); sn.save(out, gzipped=True); wr(TG, open(out,"rb").read())
print("OK dat replaced: inv", len(sn["Inventory"]), "dim", sn["Dimension"], "pos", [round(float(x)) for x in sn["Pos"]])
mv="/plugins/Multiverse-Inventories/groups/smp/void21738.json"
try:
    wr(mv+".bak22", rd(mv)); c.remove(mv); print("OK mvi smp profile moved to .bak22")
except Exception as e: print("mvi", e)
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log").decode("utf8","replace") and M.state()=="running": break
    except Exception: pass
print("started")
