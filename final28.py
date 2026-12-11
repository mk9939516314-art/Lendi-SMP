import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
with c.open("/plugins/LendiCore.jar","wb") as f: f.write(open("LendiCore.jar","rb").read())
print("OK jar")
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
time.sleep(6)
M.api(M.s("/command"),"POST",{"command":"lendiscan"}); time.sleep(15)
for l in rd("/logs/latest.log").splitlines():
    if "SCAN" in l or "LendiCore" in l: print("S",l[:600])
