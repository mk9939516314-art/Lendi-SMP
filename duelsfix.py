import os, re, time, sf, mcsetup as M
M.KEY = os.environ.get("PANEL_KEY", "").strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8", "replace")
    except Exception: return None
def wr(p, d):
    with c.open(p, "wb") as f: f.set_pipelined(True); f.write(d if isinstance(d, bytes) else d.encode())
# 1) detach DeluxeMenus duels menu (LendiCore owns /duelsmenu now)
p = "/plugins/DeluxeMenus/gui_menus/duels_menu.yml"; t = rd(p)
if t:
    t = re.sub(r"(?m)^open_command:.*$", "open_command: lendi_unused_duels", t); t = re.sub(r"(?m)^register_command:.*$", "register_command: false", t); wr(p, t); print("OK deluxemenus duels_menu detached")
# 2) fresh LendiCore jar + config regenerated from jar defaults (keeps locations.yml / stats / snaps)
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("OK LendiCore.jar uploaded", os.path.getsize("LendiCore.jar"))
try: c.remove("/plugins/LendiCore/config.yml"); print("OK old LendiCore config removed")
except Exception as e: print("config remove:", e)
wr("/plugins/LendiCore/duel-arenas.json", open("duel-arenas.json", "rb").read()); print("OK arenas json uploaded")
# 3) restart through panel if the API answers; otherwise tell the user
try:
    M.power("restart"); print("RESTART_REQUESTED via panel")
except Exception as e:
    print("RESTART_FAILED (panel API):", repr(e)[:200], "-> user must press Restart in the panel")
