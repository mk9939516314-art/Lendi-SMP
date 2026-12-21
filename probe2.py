import sf, re, yaml
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return None
cfg = rd("/plugins/BedWars/config.yml") or ""
print("CFG_LEN", len(cfg))
for i, l in enumerate(cfg.splitlines()):
    if re.search(r"start-items|respawn-items|game-start|rejoin|give-|bed|allow-|destroy|break|armor|sword", l, re.I): print("CFG|%d|%s" % (i, l[:140]))
print("PLUGDIR", c.listdir("/plugins/BedWars")[:30])
ar = c.listdir("/plugins/BedWars/arenas"); print("ARENAS", ar)
a = rd("/plugins/BedWars/arenas/" + ar[0]) or ""
print("ARENA0", ar[0]); print("\n".join("A|" + l[:150] for l in a.splitlines()[:70]))
print("MENUS", c.listdir("/plugins/DeluxeMenus/gui_menus"))
log = rd("/logs/latest.log") or ""
for l in log.splitlines():
    if re.search(r"LobbySetup|Fantasy|BedWars.*(error|Exception)|WARN.*(bed|BedWars)|ERROR", l, re.I): print("LOG|" + l[:220])
