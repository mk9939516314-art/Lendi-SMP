import os, io, gzip, time, uuid, hashlib, sf, mcsetup as M
import nbtlib
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def off(n):
    h=bytearray(hashlib.md5(("OfflinePlayer:"+n).encode()).digest()); h[6]=(h[6]&0x0f)|0x30; h[8]=(h[8]&0x3f)|0x80; return str(uuid.UUID(bytes=bytes(h)))
D="/world/players/data"
def parse(raw):
    return nbtlib.File.parse(io.BytesIO(raw))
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
print("NAMED", sum(1 for v in info.values() if v[0] and not v[0].startswith("ERR")), "of", len(info))
print("ERRS", [v[0] for v in info.values() if v[0] and v[0].startswith("ERR")][:3])
# files with items and no name, list top
print("WITHINV", [(f[:8],v[1],v[2]) for f,v in info.items() if v[1]>0][:40])
