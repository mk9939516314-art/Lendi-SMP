"""Auto deploy (scheduled): exits quietly if SFTP unavailable; deploys once per commit when it works."""
import os, sys, glob, re, subprocess, time, io, math, zipfile
import sf
sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode().strip()
try: c = sf.connect()
except BaseException as e:
    print("SFTP_UNAVAILABLE - will retry on next schedule"); sys.exit(0)
def rd(p):
    try: return c.open(p).read()
    except Exception: return None
def wr(p, d):
    with c.open(p, "wb") as f: f.set_pipelined(True); f.write(d if isinstance(d, bytes) else d.encode())
def mk(p):
    try: c.mkdir(p)
    except Exception: pass
mark = "/plugins/LendiCore/.deployed-" + sha; lobbymark = "/plugins/LendiCore/.lobby-fantasy"
force = bool(os.environ.get("FORCE"))
def offline_by_log():
    t = (rd("/logs/latest.log") or b"").decode("utf8", "replace").splitlines()[-80:]
    return any(("Stopping server" in l or "Closing Server" in l or "RegionFile I/O tasks" in l or "Awaiting termination" in l) for l in t)
off_log = offline_by_log()
readymark = "/plugins/LendiCore/.configs-ready"; npcmark = "/plugins/LendiCore/.npcs-done"
need_recover = rd(readymark) is None and rd("/plugins/Geyser-Spigot/config.yml") is not None and rd("/plugins/Multiverse-Core/config.yml") is not None
need_npc = rd(npcmark) is None and rd("/plugins/LendiCore/.bootstrap-done") is not None
if rd(mark) is not None and not force and not (off_log and (need_recover or need_npc)) and (rd(lobbymark) is not None or not off_log): print("already deployed", sha, "(lobby swap waits for server STOP)"); sys.exit(0)

# ---- panel (power) -----------------------------------------------------------
import mcsetup as M
M.KEY = os.environ.get("PANEL_KEY", "").strip(); M.SID = "a8cf0a4a"
panel_ok = False; st = "?"
try: st = M.state(); panel_ok = True; print("PANEL_OK state", st)
except BaseException as e: print("PANEL_UNAVAILABLE", repr(e)[:100])
want_lobby = rd(lobbymark) is None or force
stopped = False
if want_lobby and panel_ok and st != "offline":
    print("STOPPING server for lobby swap"); M.power("stop")
    for _ in range(40):
        time.sleep(5)
        try:
            if M.state() == "offline": stopped = True; break
        except BaseException: pass
elif st == "offline": stopped = True
if not panel_ok and off_log: stopped = True; print("Server looks stopped (log says Stopping server)")
print("SERVER_STOPPED" if stopped else "SERVER_NOT_STOPPED (lobby swap skipped)")

# ---- always: branding, pack, plugin --------------------------------------------
mk("/plugins/LendiCore"); mk("/plugins/LendiCore/icons")
wr("/server-icon.png", open("brand/server-icon.png", "rb").read()); print("OK server-icon.png")
for f in sorted(glob.glob("brand/frames/*.png")): wr("/plugins/LendiCore/icons/" + os.path.basename(f), open(f, "rb").read())
print("OK icon frames")
wr("/plugins/LendiCore/bedwars-pack.zip", open("pack/bedwars-pack.zip", "rb").read()); print("OK bedwars pack zip")
try: c.remove("/plugins/LendiCore/config.yml")
except Exception: pass
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("OK LendiCore.jar")
t = (rd("/server.properties") or b"").decode()
if t: wr("/server.properties", re.sub(r"(?m)^motd=.*$", lambda m: r"motd=\u2726  \u029f\u1d07\u0274\u1d05\u026a \ua731\u1d0d\u1d18  \u2726", t)); print("OK motd")
g = "/plugins/Geyser-Spigot/config.yml"; t = (rd(g) or b"").decode()
if t:
    for k in ("passthrough-motd", "passthrough-player-counts"): t = re.sub(r"(?m)^(\s*)%s:.*$" % k, r"\g<1>%s: true" % k, t)
    wr(g, t); print("OK geyser motd passthrough")

# ---- recovery file stage (needs stopped server + generated configs)
if stopped and need_recover:
    r = subprocess.run([sys.executable, "-u", "recover.py"], capture_output=True, text=True, timeout=900)
    print("RECOVER:", (r.stdout or "")[-2500:], (r.stderr or "")[-600:])
# ---- BedWars shop / generators / menu (Hypixel style)
try:
    r = subprocess.run([sys.executable, "-u", "bwshop.py"], capture_output=True, text=True, timeout=300)
    print("BWSHOP:", (r.stdout or "")[-600:], (r.stderr or "")[-300:])
except BaseException as e: print("bwshop failed:", repr(e)[:150])

# ---- lobby swap (only while stopped) -------------------------------------------
if stopped and want_lobby:
    base = "/world/dimensions/minecraft/lobby/"
    for sub in ("region", "entities", "poi"):
        try:
            for f in c.listdir(base + sub):
                try: c.remove(base + sub + "/" + f)
                except Exception: pass
        except Exception: pass
    mk(base + "region")
    z = zipfile.ZipFile("lobbymap/lobby-regions.zip"); n = 0
    for nm in z.namelist():
        if nm.endswith(".mca"): wr(base + "region/" + nm.rsplit("/", 1)[1], z.read(nm)); n += 1
    print("OK lobby regions uploaded:", n)
    # NPCs: place on pedestals, hypixel-like size, 'CLICK' under the name
    import yaml
    PED = [(0.5, 22.5), (10.5, 28.5), (10.5, 39.5), (0.5, 44.5), (-9.5, 39.5), (-9.5, 28.5)]
    SLOT = {"bedwars": 0, "bw": 0, "duels": 1, "pvp": 1, "lifesteal": 2, "smp": 3, "survival": 3, "skyblock": 4, "island": 4, "oneblock": 5, "ob": 5}
    raw = rd("/plugins/FancyNpcs/npcs.yml")
    if raw:
        y = yaml.safe_load(raw.decode()); npcs = y.get("npcs", y); seen = []
        for uid, d in list(npcs.items()):
            if not isinstance(d, dict): continue
            nm = str(d.get("name", "")).lower(); loc = d.get("location") or {}
            if loc.get("world") != "lobby": continue
            slot = SLOT.get(nm); seen.append((nm, slot))
            if slot is None: continue
            px, pz = PED[slot]; dx, dz = 0.5 - px, 33.5 - pz
            loc.update({"x": px, "y": 64.0, "z": pz, "yaw": float(round(math.degrees(math.atan2(-dx, dz)), 1)), "pitch": 0.0}); d["location"] = loc
            d["scale"] = 1.0
            dn = str(d.get("displayName", ""))
            if "<newline>" not in dn: d["displayName"] = dn + "<newline><yellow><bold>CLICK"
        wr("/plugins/FancyNpcs/npcs.yml", yaml.safe_dump(y, sort_keys=False, allow_unicode=True)); print("OK npcs.yml repositioned:", seen)
    # PrismSpawn + Multiverse spawn point
    p = "/plugins/PrismSpawn/config.yml"; t = (rd(p) or b"").decode()
    if t:
        t = re.sub(r"(?m)^(\s+)x:.*$", r"\g<1>x: 0.5", t, 1); t = re.sub(r"(?m)^(\s+)y:.*$", r"\g<1>y: 64.0", t, 1); t = re.sub(r"(?m)^(\s+)z:.*$", r"\g<1>z: 33.5", t, 1)
        wr(p, t); print("OK PrismSpawn spawn")
    wr(lobbymark, sha); print("OK lobby swap done")
if stopped and need_npc:
    import yaml
    NP = {"smp": ("Skeppy", "smp"), "survival": ("Dream", "go_survival"), "lifesteal": ("Sapnap", "go_lifesteal"), "oneblock": ("jeb_", "ob"),
          "skyblock": ("GeorgeNotFound", "island"), "bedwars": ("CaptainSparklez", "bwmenu"), "duels": ("Technoblade", "duelsmenu")}
    TT = {"smp": "<light_purple><bold>Lendi SMP", "lifesteal": "<red><bold>Lifesteal", "oneblock": "<yellow><bold>OneBlock", "skyblock": "<aqua><bold>SkyBlock", "bedwars": "<dark_red><bold>BedWars", "duels": "<gold><bold>PvP Duels"}
    raw = rd("/plugins/FancyNpcs/npcs.yml")
    if raw:
        y = yaml.safe_load(raw.decode()); npcs = y.get("npcs", y); n_ok = 0
        for uid, d in list(npcs.items()):
            if not isinstance(d, dict) or d.get("name") not in NP: continue
            skin, act = NP[d["name"]]; a = {"1": {"action": "player_command", "value": act}}
            d["skin"] = {"identifier": skin, "variant": "AUTO", "mirrorSkin": False}; d["scale"] = 1.0; d["visibility_distance"] = 200; d["turnToPlayer"] = True
            d["actions"] = {"ANY_CLICK": dict(a), "RIGHT_CLICK": dict(a), "LEFT_CLICK": dict(a)}; d["interactionCooldown"] = 1.0
            if d["name"] in TT: d["displayName"] = TT[d["name"]] + "<newline><yellow><bold>CLICK"
            n_ok += 1
        wr("/plugins/FancyNpcs/npcs.yml", yaml.safe_dump(y, sort_keys=False, allow_unicode=True)); wr(npcmark, "1"); print("OK npcs skins/actions:", n_ok)
wr(mark, sha); print("DEPLOYED", sha)

# ---- start + verify --------------------------------------------------------------
if panel_ok:
    try:
        cur = M.state()
        if cur == "offline": M.power("start")
        elif not stopped: M.power("restart")
        print("START/RESTART requested")
        for _ in range(60):
            time.sleep(5)
            if M.state() == "running": break
        time.sleep(100)
        log = (rd("/logs/latest.log") or b"").decode("utf8", "replace").splitlines()
        keep = [l for l in log if re.search(r"LendiCore|LobbySetup|Premium|PvpFx|ERROR|Exception|Done \(", l)]
        print("LOG_TAIL\n" + "\n".join(l[:220] for l in keep[-40:]))
    except BaseException as e: print("start/verify failed:", repr(e)[:150])
else:
    print("Panel not reachable: server must be Restarted manually; lobby swap needs the server STOPPED first (then re-run autodeploy with force)")
