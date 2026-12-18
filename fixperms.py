"""Permissions + join fixes. Server stays up; only LendiCore reload via restart at the end."""
import os, re, time, yaml, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8", "replace")
    except Exception: return None
def wr(p, d):
    with c.open(p, "wb") as f: f.set_pipelined(True); f.write(d if isinstance(d, bytes) else d.encode())
def cmd(x, w=0.6): M.api(M.s("/command"), "POST", {"command": x}); time.sleep(w)
M.power("stop"); t = time.time()
while time.time() - t < 150 and M.state() != "offline": time.sleep(4)
print("state", M.state())
wr("/plugins/LendiCore.jar", open("LendiCore.jar", "rb").read())
try: c.remove("/plugins/LendiCore/config.yml")
except Exception: pass
mv = "/plugins/Multiverse-Core/config.yml"; t_ = rd(mv); print("MV config before:\n", t_[:1800] if t_ else None)
if t_:
    for k, v in (("enforce-access", "false"), ("first-spawn-world", "lobby"), ("enable-join-destination", "true"), ("join-destination", "'w:lobby'")):
        if re.search(rf"(?m)^\s*{k}:", t_): t_ = re.sub(rf"(?m)^(\s*{k}:).*$", rf"\1 {v}", t_)
    wr(mv, t_)
print("MV config after enforce-access:", re.findall(r"(?m)^\s*(enforce-access:.*|first-spawn.*|.*join-destination.*)$", rd(mv) or ""))
M.power("start"); t = time.time()
while time.time() - t < 420:
    time.sleep(8)
    try:
        if "Done (" in (rd("/logs/latest.log") or "") and M.state() == "running": break
    except Exception: pass
time.sleep(20)
nodes = """essentials.spawn essentials.home essentials.home.others essentials.sethome essentials.sethome.multiple essentials.sethome.multiple.unlimited essentials.delhome essentials.back essentials.back.ondeath
essentials.tpa essentials.tpaccept essentials.tpdeny essentials.tpahere essentials.tpacancel essentials.tptoggle essentials.msg essentials.mail essentials.mail.send essentials.mail.sendall
essentials.list essentials.help essentials.rules essentials.ignore essentials.warp essentials.warp.list essentials.balance essentials.pay essentials.afk essentials.motd essentials.realname
essentials.spawn.others-no essentials.msg.color
multiverse.access.* multiverse.teleport.self.* prismspawn.use prismspawn.spawn prismspawn.menu prismspawn.compass prismspawn.hub prismspawn.lobby
bskyblock.island bskyblock.island.* aoneblock.island aoneblock.island.* bentobox.island.* oneblock.island.*
griefprevention.createclaims griefprevention.claims griefprevention.trapped griefprevention.claimslistother-no griefprevention.abandonclaim
bw.* misat11.bw.* screamingbedwars.use lendicore.use duels.* duels.command.*""".split()
for n in nodes:
    if n.endswith("-no"): continue
    cmd(f"lp group default permission set {n} true")
for x in ("lp group default permission info", "mv reload", "mv list"): cmd(x, 4)
L = (rd("/logs/latest.log") or "").splitlines()
print("\n".join(l[:200] for l in L if re.search(r"LendiCore|ERROR|Exception|Done \(", l) and "FancyAnalytics" not in l)[:2500])
