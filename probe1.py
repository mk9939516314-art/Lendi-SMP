import sf, re
c=sf.connect()
def ls(p):
    try: return [(a.filename, a.st_size) for a in c.listdir_attr(p)]
    except Exception as e: return str(e)
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return "ERR "+str(e)
print("DIMS", ls("/world/dimensions/minecraft"))
print("SMP", ls("/world/dimensions/minecraft/smp"))
print("PLAYERS", ls("/world/players")[:5])
for f in ["/plugins/Duels/kits.json","/plugins/Duels/arenas.json","/plugins/Duels/lobby.json","/plugins/BedWars/arenas/isles.yml","/ops.json"]:
    print("=====",f); print(rd(f)[:2500])
print(re.findall(r"(?m)^.*(?:auth-type|motd|server-name|port:|clone-remote).*$",rd("/plugins/Geyser-Spigot/config.yml")))
print(rd("/server.properties").replace("\n"," | "))
print(ls("/plugins"))
print(ls("/plugins/DeluxeMenus"), ls("/plugins/DeluxeMenus/gui_menus"))
print(ls("/plugins/PrismSpawn"), ls("/plugins/PrismSpawn/menus"))
print(rd("/plugins/PrismSpawn/config.yml")[:2500])
print(rd("/plugins/Multiverse-Core/worlds.yml")[:1500] if True else "")
print(rd("/plugins/FancyNpcs/npcs.yml")[:1500])
