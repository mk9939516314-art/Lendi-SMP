"""Live server repair. Purana /lobby folder backup ke liye jaisa hai waisa rehta hai.
Geyser/Floodgate ki config ko haath nahi lagata."""
import glob, json, re, time, zipfile
import yaml
import mcsetup as m
from diag import connect, ls

BW_URL = ("https://hangarcdn.papermc.io/plugins/ScreamingSandals/ScreamingBedWars/"
          "versions/0.2.44/PAPER/BedWars-0.2.44.jar")
ZIP_PRE = "files for 1.21.11+/world/region/"
NOT_LIFESTEAL = ["world", "world_nether", "world_the_end", "lobby", "bedwars", "pvp"] + [
    w + s for w in ("survival", "oneblock_world", "bskyblock_world") for s in ("", "_nether", "_the_end")]

def names(d): return [n for n, _, _ in ls(d)]

def rename(root, a, b):
    m.api(m.s("/files/rename"), "PUT", {"root": root, "files": [{"from": a, "to": b}]})
    print("renamed", root, a, "->", b)

def stop():
    m.power("stop"); m.wait("offline", 240)

def start():
    m.power("start"); m.wait("running", 900); time.sleep(40)

def slot(mat, n=1):
    return {"item": {"==": "org.bukkit.inventory.ItemStack", "v": 3955, "type": mat, "amount": n}}

KIT = {"pvp": {"name": "pvp", "displayed": slot("DIAMOND_SWORD"), "usePermission": False,
    "arenaSpecific": False, "characteristics": [], "items": {
        "INVENTORY": {"0": slot("DIAMOND_SWORD"), "1": slot("BOW"), "2": slot("GOLDEN_APPLE", 6),
                      "3": slot("COOKED_BEEF", 16), "9": slot("ARROW", 32)},
        "ARMOR": {"1": slot("IRON_HELMET"), "2": slot("DIAMOND_CHESTPLATE"),
                  "3": slot("IRON_LEGGINGS"), "4": slot("IRON_BOOTS")},
        "OFFHAND": {"0": slot("SHIELD")}}}}

NPCS = [  # naam, x, title, action type, value
    ("survival", -10, "<green><bold>Survival", "console_command", "mv tp {player} w:survival"),
    ("lifesteal", -6, "<red><bold>Lifesteal", "console_command", "mv tp {player} w:lifesteal"),
    ("oneblock", -2, "<yellow><bold>OneBlock", "player_command", "ob"),
    ("skyblock", 2, "<aqua><bold>SkyBlock", "player_command", "island"),
    ("bedwars", 6, "<dark_red><bold>BedWars", "player_command", "bw join Isles"),
    ("duels", 10, "<gold><bold>PvP Duel", "message", "Duel ke liye likho: /duel <player ka naam>")]

MENU = (m.MENU.replace("mv tp %player_name% survival", "mv tp %player_name% w:survival")
        .replace("mv tp %player_name% lifesteal", "mv tp %player_name% w:lifesteal")
        + m.item("lobby", "NETHER_STAR", 22, "&fLobby", "[console] mv tp %player_name% w:lobby"))
HUB = ("menu_title: '&8Lobby'\nopen_command:\n  - hub\n  - lobby\nregister_command: true\nsize: 9\n"
       "open_commands:\n  - '[console] mv tp %player_name% w:lobby'\n  - '[close]'\nitems:\n"
       + m.item("lobby", "NETHER_STAR", 4, "&fLobby", "[console] mv tp %player_name% w:lobby"))

def main():
    connect()
    jar = m.http(BW_URL)
    assert jar[:2] == b"PK" and len(jar) > 500_000, "BedWars jar sahi nahi aaya"
    z = zipfile.ZipFile(glob.glob("*Red_Spawn*.zip")[0])
    regions = [(n[len(ZIP_PRE):], z.read(n)) for n in z.namelist()
               if n.startswith(ZIP_PRE) and n.endswith(".mca")]
    assert len(regions) == 4
    if "world" in names("/"):
        raise SystemExit("'world' folder pehle se hai - repair dobara mat chalao")

    print("== 1. stop, plugins, nayi main world")
    stop()
    m.upload("/plugins", "BedWars.jar", jar)
    plugins = names("/plugins")
    if "CoreProtect.jar" in plugins:
        rename("/plugins", "CoreProtect.jar", "CoreProtect.jar.disabled")
    if "Floodgate.jar" in plugins and "floodgate-spigot.jar" in plugins:
        rename("/plugins", "Floodgate.jar", "Floodgate.jar.duplicate")
    if "worlds.yml" in names("/plugins/Multiverse-Core"):
        rename("/plugins/Multiverse-Core", "worlds.yml", "worlds.yml.before-repair")
    props = m.read("/server.properties")
    for k, v in [("level-name", "world"), ("level-type", "minecraft\\:normal")]:
        props = m.setprop(props, k, v)
    m.write("/server.properties", props)
    start()
    stop()

    print("== 2. lobby files aur configs")
    for root, name in [("/world", "dimensions"), ("/world/dimensions", "minecraft"),
                       ("/world/dimensions/minecraft", "lobby"),
                       ("/world/dimensions/minecraft/lobby", "region")]:
        m.mkdir(root, name)
    for name, blob in regions:
        m.upload("/world/dimensions/minecraft/lobby/region", name, blob)
    m.tune("/plugins/Multiverse-Core/config.yml",
           {"spawn": {"enable-join-destination": True, "join-destination": "w:lobby"}})
    m.write("/plugins/DeluxeMenus/gui_menus/modes.yml", MENU)
    m.write("/plugins/DeluxeMenus/gui_menus/hub.yml", HUB)
    m.tune("/plugins/DeluxeMenus/config.yml",
           {"gui_menus": {"modes": {"file": "modes.yml"}, "hub": {"file": "hub.yml"}}})
    m.write("/plugins/Multiverse-Inventories/groups.yml",
            m.GROUPS.replace("[lobby, bedwars, pvp]", "[world, lobby, bedwars, pvp]"))
    off = {"hearts-per-kill": 0.0, "hearts-lost-on-death": 0.0, "ban-when-zero": False}
    m.write("/plugins/EzLifesteal/lifesteal-worlds.yml", yaml.safe_dump(
        {"enabled-worlds": [], "disabled-worlds": [],
         "world-overrides": {w: dict(off) for w in NOT_LIFESTEAL}}, sort_keys=False))
    try:
        p = "/plugins/EzLifesteal/revive-beacon.yml"
        m.write(p, re.sub(r"(?m)^(\s*)world: world\s*$", r"\1world: lifesteal", m.read(p)))
    except Exception as e:
        print("revive-beacon skip:", e)
    _, _, arena = m.bedwars_map()
    m.write("/plugins/BedWars/arenas/isles.yml", yaml.safe_dump(arena, sort_keys=False))
    m.write("/plugins/Duels/arenas.json", json.dumps(m.pvp_arenas(), indent=2))
    m.write("/plugins/Duels/kits.json", json.dumps(KIT, indent=2))
    m.write("/plugins/Duels/lobby.json", json.dumps(
        {"world": "lobby", "x": 0.5, "y": 101.0, "z": 0.5, "pitch": 0.0, "yaw": 180.0}))
    start()

    print("== 3. worlds, maps, NPCs")
    m.cmd("mv import lobby normal --generator VoidGen --no-adjust-spawn"); time.sleep(15)
    m.cmd("mv setspawn lobby:0.5,101,0.5,180,0 --unsafe")
    for c in ["set pvp false", "set difficulty peaceful", "set gamemode adventure"]:
        m.cmd("mv modify lobby " + c)
    for w in ["survival", "lifesteal"]:
        for suffix, env in [("", "normal"), ("_nether", "nether"), ("_the_end", "the_end")]:
            m.cmd(f"mv create {w}{suffix} {env}"); time.sleep(25)
            m.cmd(f"mv modify {w}{suffix} set difficulty " + ("hard" if w == "lifesteal" else "normal"))
    for w in ["bedwars", "pvp"]:
        m.cmd(f"mv create {w} normal --generator VoidGen"); time.sleep(20)
    bw, beds, _ = m.bedwars_map()
    m.build("bedwars", bw, beds, [(-64, -64, 63, 63)])
    m.build("pvp", m.pvp_map(), [], [(-32, -32, 31, 31), (168, -32, 231, 31)])
    for name, x, title, kind, value in NPCS:
        m.cmd(f"npc create {name} --location {x + 0.5} 99 -8.5 --world lobby")
        m.cmd(f"npc displayname {name} {title}")
        m.cmd(f"npc turn_to_player {name} true")
        m.cmd(f"npc action {name} ANY_CLICK add {kind} {value}")
    m.cmd("save-all flush"); time.sleep(20)

    print("== 4. aakhri restart")
    stop(); start()
    for w in ["survival", "lifesteal"]:
        for c in [f"chunky world {w}", "chunky center 0 0", "chunky radius 1500",
                  "chunky border add", "chunky start"]:
            m.cmd(c)
    print("REPAIR DONE")

if __name__ == "__main__":
    main()
