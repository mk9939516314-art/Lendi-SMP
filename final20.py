import os, re, io, time, uuid, hashlib, json, sf, mcsetup as M
import nbtlib
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def off(n):
    h=bytearray(hashlib.md5(("OfflinePlayer:"+n).encode()).digest()); h[6]=(h[6]&0x0f)|0x30; h[8]=(h[8]&0x3f)|0x80; return str(uuid.UUID(bytes=bytes(h)))
want={n:off(n) for n in ["void21738","Spiderxswastik","RedshotOG"]}
print("OFFLINE", want)
D="/world/players/data"
files=[e.filename for e in c.listdir_attr(D) if e.filename.endswith(".dat")]
info={}
for f in files:
    try:
        with c.open(D+"/"+f) as fh: raw=fh.read()
        n=nbtlib.File.parse(io.BytesIO(raw))
        r=n.root if hasattr(n,"root") else n
        name=None
        try: name=str(r["bukkit"]["lastKnownName"])
        except Exception: pass
        inv=len(r.get("Inventory",[])); pos=[float(x) for x in r.get("Pos",[])]; dim=str(r.get("Dimension",""))
        info[f]=(name,inv,len(raw)); print("DAT",f,name,"inv",inv,"pos",pos[:3],dim)
    except Exception as e: print("DAT",f,"ERR",e)
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
for name,u in want.items():
    tgt=f"{u}.dat"
    src=[f for f,(nm,i,s) in info.items() if nm and nm.lower()==name.lower() and f!=tgt]
    cur=info.get(tgt)
    print("MAP",name,"target",tgt,"existing",cur,"candidates",src)
    if name=="RedshotOG": continue
    if src and (not cur or cur[1]==0):
        with c.open(D+"/"+src[0]) as fh: raw=fh.read()
        if cur:
            with c.open(D+"/"+tgt) as fh: old=fh.read()
            with c.open(D+"/"+tgt+".bak20","wb") as fh: fh.write(old)
        with c.open(D+"/"+tgt,"wb") as fh: fh.write(raw)
        print("COPIED",src[0],"->",tgt)
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        with c.open("/logs/latest.log") as fh:
            if "Done (" in fh.read().decode("utf8","replace") and M.state()=="running": break
    except Exception: pass
print("started")
