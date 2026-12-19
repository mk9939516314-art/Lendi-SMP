"""Auto deploy: runs on schedule. Exits quietly if SFTP unavailable; deploys once per commit when it works."""
import os, sys, glob, re, subprocess
import sf
sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode().strip()
try:
    c = sf.connect()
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
mark = "/plugins/LendiCore/.deployed-" + sha
if rd(mark) is not None and not os.environ.get("FORCE"): print("already deployed", sha); sys.exit(0)
mk("/plugins/LendiCore"); mk("/plugins/LendiCore/icons")
wr("/server-icon.png", open("brand/server-icon.png", "rb").read()); print("OK server-icon.png")
for f in sorted(glob.glob("brand/frames/*.png")): wr("/plugins/LendiCore/icons/" + os.path.basename(f), open(f, "rb").read())
print("OK icon frames")
wr("/plugins/LendiCore/bedwars-pack.zip", open("pack/bedwars-pack.zip", "rb").read()); print("OK bedwars pack zip")
try: c.remove("/plugins/LendiCore/config.yml")
except Exception: pass
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("OK LendiCore.jar")
t = (rd("/server.properties") or b"").decode()
if t:
    t = re.sub(r"(?m)^motd=.*$", r"motd=\\u2726  \\u029f\\u1d07\\u0274\\u1d05\\u026a \\ua731\\u1d0d\\u1d18  \\u2726", t); wr("/server.properties", t); print("OK motd")
g = "/plugins/Geyser-Spigot/config.yml"; t = (rd(g) or b"").decode()
if t:
    for k, v in (("passthrough-motd", "true"), ("passthrough-player-counts", "true")):
        t = re.sub(r"(?m)^(\s*)%s:.*$" % k, r"\g<1>%s: %s" % (k, v), t)
    wr(g, t); print("OK geyser motd passthrough")
wr(mark, sha); print("DEPLOYED", sha, "- restart server from panel to apply")
try:
    import mcsetup as M
    M.KEY = os.environ.get("PANEL_KEY", "").strip(); M.SID = "a8cf0a4a"; M.power("restart"); print("RESTART_REQUESTED")
except Exception as e: print("restart via panel not possible:", repr(e)[:120])
