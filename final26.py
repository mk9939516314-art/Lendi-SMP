import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
def wr(p,t):
    with c.open(p,"w") as f: f.write(t.encode())
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
s=rd("/server.properties"); print("BEFORE", re.findall(r"allow-flight=.*",s))
s=re.sub(r"allow-flight=.*","allow-flight=true",s); wr("/server.properties",s)
for p in ("/paper.yml","/config/paper-global.yml"):
    try:
        y=rd(p); print("PAPER",p,[l for l in y.splitlines() if re.search(r"flight|kick|fly",l,re.I)][:5])
    except Exception: pass
# lines in log about kicks
for l in rd("/logs/latest.log").splitlines():
    if re.search(r"[Ff]lying|kicked|Timed out|timed out|banned|tempban",l) and "Via" not in l: print("LOG",l[:200])
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
print("started")
