import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
def wr(p,t):
    with c.open(p,"w") as f: f.write(t.encode())
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
p="/plugins/Duels/lang.yml"; s=rd(p); wr(p+".bak17",s)
s=re.sub(r"(?m)^(  add: ).*$", r"\1'{PREFIX} &a&lQUEUE &7» Tum queue me ho (kit &3%kit%&7). &eWaiting for another player... &7Dusra player aate hi match turant shuru hoga! &8(/queue leave = bahar)'", s, count=1)
s=re.sub(r"(?m)^(  remove: ).*$", r"\1'{PREFIX} &cQueue se bahar aa gaye.'", s, count=1)
wr(p,s); print("OK lang add:", re.findall(r"(?m)^  add: .*$", s)[:1])
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
time.sleep(8)
for k in ["classic","diamond","archer","uhc","axe","netherite"]:
    M.api(M.s("/command"),"POST",{"command":f"duels createqueue 0 {k}"}); time.sleep(1)
M.api(M.s("/command"),"POST",{"command":"duels list"}); time.sleep(3)
print("QUEUES.JSON:", rd("/plugins/Duels/queues.json")[:400])
for l in rd("/logs/latest.log").splitlines()[-40:]:
    if re.search(r"queue|Duels|ERROR|Exception",l,re.I) and "Via" not in l: print(l[:200])
