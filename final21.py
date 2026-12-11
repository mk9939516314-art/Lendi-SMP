import os, io, gzip, time, uuid, hashlib, sf, mcsetup as M
import nbtlib
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def off(n):
    h=bytearray(hashlib.md5(("OfflinePlayer:"+n).encode()).digest()); h[6]=(h[6]&0x0f)|0x30; h[8]=(h[8]&0x3f)|0x80; return str(uuid.UUID(bytes=bytes(h)))
D="/world/players/data"
import tempfile
def parse(raw):
    p=tempfile.mktemp(); open(p,"wb").write(raw); return nbtlib.load(p)
info={}
for e in c.listdir_attr(D):
    f=e.filename
    if not f.endswith(".dat"): continue
    with c.open(D+"/"+f) as fh: raw=fh.read()
    try:
        r=parse(raw)
        name=None
        try: name=str(r["bukkit"]["lastKnownName"])
        except Exception: pass
        inv=len(r.get("Inventory",[])); xp=int(r.get("XpLevel",0))
        info[f]=(name,inv,xp,e.st_mtime)
    except Exception as ex: info[f]=("ERR "+str(ex)[:30],0,0,0)
for f,(n,i,x,m) in info.items():
    if n and not n.startswith("ERR") and n.lower() in ("void21738","spiderxswastik","redshotog"): print("FOUND",f,n,"inv",i,"xp",x)
tg=off("void21738")+".dat"; print("TARGET",tg,info.get(tg))
src=[f for f,(n,i,x,m) in info.items() if n and n.lower()=="void21738" and f!=tg]
src2=[f for f,(n,i,x,m) in info.items() if n and n.lower()=="spiderxswastik" and f!=off("Spiderxswastik")+".dat"]
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
for s_,tgt in ((src,tg),(src2,off("Spiderxswastik")+".dat")):
    if s_:
        best=max(s_,key=lambda f:info[f][3])
        with c.open(D+"/"+best) as fh: raw=fh.read()
        try:
            with c.open(D+"/"+tgt) as fh: old=fh.read()
            with c.open(D+"/"+tgt+".bak21","wb") as fh: fh.write(old)
        except Exception: pass
        with c.open(D+"/"+tgt,"wb") as fh: fh.write(raw)
        print("COPIED",best,"->",tgt,"inv",info[best][1])
    else: print("NOSRC for",tgt)
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        with c.open("/logs/latest.log") as fh:
            if "Done (" in fh.read().decode("utf8","replace") and M.state()=="running": break
    except Exception: pass
print("started")
print("NAMED", sum(1 for v in info.values() if v[0] and not v[0].startswith("ERR")), "of", len(info))
print("ERRS", [v[0] for v in info.values() if v[0] and v[0].startswith("ERR")][:3])
# files with items and no name, list top
print("WITHINV", [(f[:8],v[1],v[2]) for f,v in info.items() if v[1]>0][:40])
