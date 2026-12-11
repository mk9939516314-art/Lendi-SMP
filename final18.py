import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
def cmd(x):
    M.api(M.s("/command"),"POST",{"command":x}); time.sleep(1.5)
print("state", M.state())
for k in ["classic","diamond","archer","uhc","axe","netherite"]:
    cmd(f"duels createqueue {k} 0 1 {k}")
cmd("duels list"); time.sleep(3)
print("QUEUES.JSON:", rd("/plugins/Duels/queues.json")[:600])
for l in rd("/logs/latest.log").splitlines()[-25:]:
    if re.search(r"queue|Duels|ERROR|Exception",l,re.I) and "Via" not in l: print(l[:220])
