"""Purana /lobby folder hata ke (rename, delete nahi) nayi lobby import + NPCs + verify."""
import glob, json, time, zipfile
import mcsetup as m
from diag import connect, ls, show
import repair as r

def main():
    connect()
    z = zipfile.ZipFile(glob.glob("*Red_Spawn*.zip")[0])
    regions = [(n[len(r.ZIP_PRE):], z.read(n)) for n in z.namelist()
               if n.startswith(r.ZIP_PRE) and n.endswith(".mca")]
    via = None
    try:
        d = json.loads(m.http("https://hangar.papermc.io/api/v1/projects/ViaVersion/versions/5.12.4"))
        via = m.http(d["downloads"]["PAPER"]["downloadUrl"])
    except Exception as e:
        print("ViaVersion 5.12.4 nahi mila:", e)

    r.stop()
    if "lobby" in r.names("/"):
        r.rename("/", "lobby", "old-lobby-backup")
    for name, blob in regions:
        m.upload("/world/dimensions/minecraft/lobby/region", name, blob)
    if via and via[:2] == b"PK":
        r.rename("/plugins", "ViaVersion.jar", "ViaVersion.jar.old")
        m.upload("/plugins", "ViaVersion.jar", via)
    r.start()

    m.cmd("mv import lobby normal --generator VoidGen --no-adjust-spawn"); time.sleep(20)
    if "minecraft:lobby" not in m.read("/plugins/Multiverse-Core/worlds.yml"):
        show("/logs/latest.log", r"lobby|Caused by|ERROR", 25)
        raise SystemExit("LOBBY IMPORT FAIL")
    print("OK   lobby loaded")
    m.cmd("mv setspawn lobby:0.5,101,0.5,180,0 --unsafe")
    for c in ["set pvp false", "set difficulty peaceful", "set gamemode adventure"]:
        m.cmd("mv modify lobby " + c)
    for name, x, title, kind, value in r.NPCS:
        m.cmd(f"npc create {name} --location {x + 0.5} 99 -8.5 --world lobby")
        m.cmd(f"npc displayname {name} {title}")
        m.cmd(f"npc turn_to_player {name} true")
        m.cmd(f"npc action {name} ANY_CLICK add {kind} {value}")
    m.cmd("npc save"); m.cmd("save-all flush"); time.sleep(15)
    r.stop(); r.start(); time.sleep(20)

    print("== VERIFY")
    for world, pos, block in [("bedwars", "0 99 0", "smooth_stone"), ("bedwars", "0 99 -42", "grass_block"),
                              ("pvp", "0 99 5", "stone_bricks"), ("pvp", "200 99 5", "sandstone"),
                              ("lobby", "2 98 -9", "bricks")]:
        x, _, zz = pos.split()
        run = f"execute in minecraft:{world} run "
        m.cmd(run + f"forceload add {x} {zz}")
        m.cmd(f"say CHECK {world} {pos} {block}")
        m.cmd(f"execute in minecraft:{world} if block {pos} minecraft:{block}")
        m.cmd(run + f"forceload remove {x} {zz}")
    for w in ["survival", "lifesteal"]:
        for c in [f"chunky world {w}", "chunky center 0 0", "chunky radius 1500",
                  "chunky border add", "chunky start"]:
            m.cmd(c)
    show("/plugins/FancyNpcs/npcs.yml", r"^  \S|name:|world:|location|x:|ANY_CLICK|value", 80)
    show("/logs/latest.log", r"CHECK|Test (passed|failed)|not loaded|Arena|Loaded \d|Lobby location|"
         r"does not exist|ViaBackwards|Chunky|Task|ERROR|Exception|Done \(|Geyser-Spigot\] Done", 90)

if __name__ == "__main__":
    main()
