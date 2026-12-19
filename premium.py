import os, re, sf
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8", "replace")
    except Exception: return None
def wr(p, d):
    with c.open(p, "wb") as f: f.set_pipelined(True); f.write(d if isinstance(d, bytes) else d.encode())
def sub(p, pat, rep):
    t = rd(p)
    if t is None: print("MISSING", p); return
    n = re.sub(pat, lambda m: rep.replace('\\1', m.group(1) if m.groups() else ''), t, flags=re.M)
    if n != t: wr(p, n); print("OK", p, pat[:40])
    else: print("nochange", p, pat[:40])
wr("/server-icon.png", open("brand/server-icon.png", "rb").read()); print("OK server-icon.png")
import glob
try: c.mkdir("/plugins/LendiCore")
except Exception: pass
try: c.mkdir("/plugins/LendiCore/icons")
except Exception: pass
for f in sorted(glob.glob("brand/frames/*.png")): wr("/plugins/LendiCore/icons/" + os.path.basename(f), open(f, "rb").read())
print("OK icon frames")
try: c.remove("/plugins/LendiCore/config.yml"); print("OK old config removed (regenerated from jar)")
except Exception as e: print("cfg", e)
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read()); print("OK LendiCore.jar", os.path.getsize("LendiCore.jar"))
# static fallback motd (animated one is set by LendiCore on every ping)
sub("/server.properties", r"^motd=.*$", r"motd=\u2726  \u029f\u1d07\u0274\u1d05\u026a \ua731\u1d0d\u1d18  \u2726")
g = "/plugins/Geyser-Spigot/config.yml"
sub(g, r"^(\s*)passthrough-motd:.*$", r"\1passthrough-motd: true")
sub(g, r"^(\s*)passthrough-player-counts:.*$", r"\1passthrough-player-counts: true")
sub(g, r"^(\s*)primary-motd:.*$", "\\1primary-motd: ✦ ʟᴇɴᴅɪ ꜱᴍᴘ ✦")
sub(g, r"^(\s*)secondary-motd:.*$", r"\1secondary-motd: Duels | BedWars | Lifesteal | OneBlock")
print("DONE")
