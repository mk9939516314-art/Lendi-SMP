import os, time, tempfile, sf, mcsetup as M
import nbtlib
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
D="/world/players/data"; TG=D+"/b18297a0-3895-388b-84df-42b1f813b4f5.dat"
def rd(p):
    with c.open(p) as fh: return fh.read()
def wr(p,b):
    with c.open(p,"wb") as fh: fh.write(b)
def load(raw):
    p=tempfile.mktemp(); open(p,"wb").write(raw); return nbtlib.load(p)
cands=[]
for e in c.listdir_attr(D):
    f=e.filename
    if not f.endswith(".dat") or f.startswith(("144f8ef5","f8847e71","b18297a0","00000000")): continue
    try: n=load(rd(D+"/"+f))
    except Exception: continue
    ids=lambda k:[str(i.get("id","")) for i in n.get(k,[])]
    ec=ids("EnderItems"); inv=ids("Inventory")
    if any("totem" in x for x in ec):
        cands.append((f,len(inv),len(ec),sum("diamond" in x or "netherite" in x for x in inv+ec)))
        print("CAND",f[:8],"inv",len(inv),"ender",len(ec),"totem_in_ender", sum("totem" in x for x in ec),"dia/neth",cands[-1][3])
if not cands: print("NO CANDIDATE"); raise SystemExit
pick=max(cands,key=lambda x:(x[3],x[1]+x[2]))[0]; print("PICK",pick)
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
cur=rd(TG); wr(TG+".bak23",cur); cn=load(cur); sn=load(rd(D+"/"+pick))
for k in ("Dimension","Pos","Rotation"):
    if k in cn: sn[k]=cn[k]
out=tempfile.mktemp(); sn.save(out,gzipped=True); wr(TG,open(out,"rb").read())
print("OK applied inv",len(sn["Inventory"]),"ender",len(sn.get("EnderItems",[])))
for g in ("smp",):
    try: p=f"/plugins/Multiverse-Inventories/groups/{g}/void21738.json"; wr(p+".bak23",rd(p)); c.remove(p); print("OK mvi smp removed")
    except Exception as e: print("mvi none")
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log").decode("utf8","replace") and M.state()=="running": break
    except Exception: pass
print("started")
