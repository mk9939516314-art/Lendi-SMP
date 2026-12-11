import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
with c.open("/plugins/LendiCore.jar","wb") as f: f.write(open("LendiCore.jar","rb").read())
print("OK jar")
p="/plugins/DeluxeMenus/gui_menus/duels_menu.yml"
t=rd(p); t=t.replace("[player] <delay=4> queue","[console] lendirun %player_name% queue").replace("[player] <delay=4> bot 2","[console] lendirun %player_name% bot 2").replace("[player] <delay=4> kit","[console] lendirun %player_name% kit")
with c.open(p,"w") as fh: fh.write(t.encode())
print("OK menu", "lendirun" in t)
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
for l in rd("/logs/latest.log").splitlines():
    if re.search(r"LendiCore|Done \(",l): print(l[:160])
