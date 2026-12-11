import os, time, json, tempfile, uuid, hashlib, sf, mcsetup as M
import nbtlib
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
D="/world/players/data"; SRC=D+"/8d7aead2-9fc0-382b-a7e7-77c1b687514f.dat"
def rd(p):
    with c.open(p) as fh: return fh.read()
def wr(p,b):
    with c.open(p,"wb") as fh: fh.write(b)
def load(raw):
    p=tempfile.mktemp(); open(p,"wb").write(raw); return nbtlib.load(p)
def off(n):
    h=bytearray(hashlib.md5(("OfflinePlayer:"+n).encode()).digest()); h[6]=(h[6]&0x0f)|0x30; h[8]=(h[8]&0x3f)|0x80; return str(uuid.UUID(bytes=bytes(h)))
names=set()
try:
    for e in json.loads(rd("/usercache.json").decode()):
        if "spider" in e["name"].lower(): names.add(e["name"]); print("CACHE",e["name"],e["uuid"])
except Exception as ex: print("cache",ex)
names|={"spiderxswastik","spiderXswastik","Spiderxswastik","SpiderXSwastik"}
print("OFF",{n:off(n) for n in names})
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
src=load(rd(SRC)); print("SRC inv",len(src["Inventory"]),"ender",len(src.get("EnderItems",[])))
ref=None
for n in names:
    f=D+f"/{off(n)}.dat"
    try: cur=rd(f); ref=load(cur); wr(f+".bak24",cur)
    except Exception: ref=None
    s=load(rd(SRC))
    if ref is not None:
        for k in ("Dimension","Pos","Rotation"):
            if k in ref: s[k]=ref[k]
    else:
        s["Dimension"]=nbtlib.tag.String("minecraft:smp"); s["Pos"]=nbtlib.tag.List[nbtlib.tag.Double]([nbtlib.tag.Double(1.5),nbtlib.tag.Double(68.0),nbtlib.tag.Double(-57.5)])
    out=tempfile.mktemp(); s.save(out,gzipped=True); wr(f,open(out,"rb").read()); print("APPLIED",n,off(n)[:8])
    for g in ("smp","hub","survival","lifesteal"):
        p=f"/plugins/Multiverse-Inventories/groups/{g}/{n}.json"
        try: wr(p+".bak24",rd(p)); c.remove(p); print("MVIDEL",g,n)
        except Exception: pass
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log").decode("utf8","replace") and M.state()=="running": break
    except Exception: pass
print("started")
