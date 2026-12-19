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
wr("/plugins/LendiCore/duel-arenas.json", open("duel-arenas2.json", "rb").read()); print("OK arenas json uploaded")
import glob, json, yaml
try: c.mkdir("/plugins/LendiCore/maps")
except Exception: pass
for f in sorted(glob.glob("maps_out/*.boxes")):
    wr("/plugins/LendiCore/maps/" + os.path.basename(f), open(f, "rb").read()); print("OK map uploaded", os.path.basename(f), os.path.getsize(f))
    try: c.remove("/plugins/LendiCore/maps/" + os.path.basename(f)[:-6] + ".done")
    except Exception: pass
# Multiverse-Inventories: new duel worlds belong to the hub group (engine handles inventories itself)
gp = "/plugins/Multiverse-Inventories/groups.yml"; g = yaml.safe_load(rd(gp)); grp = g.get("groups", g)
for k, v in grp.items():
    ws = v.get("worlds") if isinstance(v, dict) else None
    if ws is not None and ("lobby" in ws or "duels" in ws):
        for w in ("duel_colosseum", "duel_octagon", "duel_citadel", "duel_ffa"):
            if w not in ws: ws.append(w)
        print("OK MVI group", k, ws)
wr(gp, yaml.safe_dump(g, sort_keys=False))
# 3) restart through panel if the API answers; otherwise tell the user
try:
    M.power("restart"); print("RESTART_REQUESTED via panel")
except Exception as e:
    print("RESTART_FAILED (panel API):", repr(e)[:200], "-> user must press Restart in the panel")
