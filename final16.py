import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
def wr(p,t):
    with c.open(p,"w") as f: f.write(t.encode())
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
p="/plugins/EzLifesteal/features.yml"; s=rd(p); wr(p+".bak",s)
s=s.replace("enabled-worlds: []","enabled-worlds: [lifesteal, lifesteal_nether, lifesteal_the_end]",1)
wr(p,s); print("OK action-bar limited\n", s[:500])
# duels inspection
def walk(d,depth=0):
    for e in c.listdir_attr(d):
        print("D"+d.replace("/plugins/Duels","")+"/"+e.filename, e.st_size)
walk("/plugins/Duels")
for fn in ["config.yml"]:
    try:
        t1=rd("/plugins/Duels/"+fn); print("\n".join(l for l in t1.splitlines() if re.search(r"queue|bot|countdown|match",l,re.I))[:1500])
    except Exception as e: print(fn,e)
try:
    for l in rd("/plugins/Duels/lang.yml").splitlines():
        if re.search(r"queue",l,re.I): print("LANG",l[:200])
except Exception as e: print("lang",e)
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
