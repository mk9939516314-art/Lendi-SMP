import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
with c.open("/plugins/LendiCore.jar","wb") as f: f.write(open("LendiCore.jar","rb").read())
print("OK jar")
kits=[("classic","IRON_SWORD",10),("diamond","DIAMOND_SWORD",11),("archer","BOW",12),("uhc","GOLDEN_APPLE",13),("axe","DIAMOND_AXE",14),("netherite","NETHERITE_CHESTPLATE",15)]
m="menu_title: '&8PvP Duels - Kit chuno'\nopen_command: duelsmenu\nregister_command: true\nsize: 36\nitems:\n"
for k,mat,sl in kits:
    m+=f"  {k}:\n    material: {mat}\n    slot: {sl}\n    display_name: '&b&l{k.upper()} Queue'\n    lore:\n      - '&7Click karo = queue join'\n    left_click_commands:\n      - '[close]'\n      - '[console] lendirun %player_name% lq {k}'\n"
m+="  bot:\n    material: NETHERITE_HELMET\n    slot: 21\n    display_name: '&c&lPractice Bot'\n    lore:\n      - '&7Arena me jaake bots se ladho'\n    left_click_commands:\n      - '[close]'\n      - '[console] lendirun %player_name% bot 2'\n"
m+="  leave:\n    material: BARRIER\n    slot: 23\n    display_name: '&cQueue se bahar'\n    left_click_commands:\n      - '[close]'\n      - '[console] lendirun %player_name% lq leave'\n"
m+="  ch:\n    material: PLAYER_HEAD\n    slot: 31\n    display_name: '&e&lChallenge Friend'\n    lore:\n      - '&7Command: &f/duel <naam>'\n    left_click_commands:\n      - '[close]'\n      - '[message] &eType: &f/duel <friend ka naam>'\n"
p="/plugins/DeluxeMenus/gui_menus/duels_menu.yml"
with c.open(p,"w") as fh: fh.write(m.encode())
t=m
print("OK menu", "lendirun" in t)
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
for l in rd("/logs/latest.log").splitlines():
    if re.search(r"LendiCore|Done \(",l): print(l[:160])
