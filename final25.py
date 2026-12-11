import os, re, time, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8", "replace")
    except Exception: return None
def wr(p, t):
    with c.open(p, "w") as f: f.write(t if isinstance(t, bytes) else t.encode())
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
if M.state() != "offline": M.power("kill"); time.sleep(10)
import tempfile, nbtlib
D="/world/players/data"
def ld(p):
    with c.open(p) as fh: raw=fh.read()
    t=tempfile.mktemp(); open(t,"wb").write(raw); return nbtlib.load(t), raw
try:
    cur,raw=ld(D+"/8d7aead2-9fc0-382b-a7e7-77c1b687514f.dat"); src,_=ld(D+"/7ee8daa5-47ba-3e78-b1c1-353fe9aeac60.dat")
    for k in ("Dimension","Pos","Rotation"):
        if k in cur: src[k]=cur[k]
    o=tempfile.mktemp(); src.save(o,gzipped=True); wr(D+"/8d7aead2-9fc0-382b-a7e7-77c1b687514f.dat",open(o,"rb").read())
    print("OK spider inv restored:",len(src["Inventory"]))
except Exception as e: print("spider ERR",e)
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("OK jar uploaded")
wr("/plugins/DeluxeMenus/gui_menus/duels_menu.yml", """menu_title: '&8PvP Duels'
open_command: duelsmenu
register_command: true
size: 27
items:
  q:
    material: DIAMOND_SWORD
    slot: 10
    display_name: '&b&l1v1 Queue'
    lore:
      - '&7Kit chuno, random opponent'
      - '&7Dusra aate hi match shuru'
    left_click_commands:
      - '[close]'
      - '[player] <delay=4> queue'
  b:
    material: NETHERITE_CHESTPLATE
    slot: 12
    display_name: '&c&lPractice Bot'
    lore:
      - '&7Netherite bot se practice'
      - '&7Marta nahi, player jaisa ladta hai'
    left_click_commands:
      - '[close]'
      - '[player] <delay=4> bot 2'
  k:
    material: BOOK
    slot: 14
    display_name: '&6&lKit Preview'
    left_click_commands:
      - '[close]'
      - '[player] <delay=4> kit'
  c:
    material: PLAYER_HEAD
    slot: 16
    display_name: '&e&lChallenge Friend'
    lore:
      - '&7Command: &f/duel <naam>'
    left_click_commands:
      - '[close]'
      - '[message] &eType: &f/duel <friend ka naam>'
""")
print("OK duels menu")
M.power("start"); t = time.time()
def log(): return rd("/logs/latest.log") or ""
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in log() and M.state() == "running": break
    except Exception: pass
time.sleep(10)
for n in ["queue","duel","kit","party","spectate","use","stats","accept"]:
    for pre in ("duels.","duels.command."):
        M.api(M.s("/command"), "POST", {"command": f"lp group default permission set {pre}{n} true"}); time.sleep(0.4)
for l in log().splitlines():
    if re.search(r"LendiCore|Bedrock forms|form|ERROR|Exception|Could not load|Done \(", l) and "FancyLogger" not in l and "Via" not in l: print(l[:220])
