import sf, re, json, hashlib, uuid
c = sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read()
    except Exception: return None
def wr(p, b):
    with c.open(p, "w") as f: f.write(b if isinstance(b, bytes) else b.encode())
def off(n):
    h = bytearray(hashlib.md5(("OfflinePlayer:" + n).encode()).digest()); h[6] = (h[6] & 15) | 0x30; h[8] = (h[8] & 0x3f) | 0x80
    return str(uuid.UUID(bytes=bytes(h)))
# 1) smp menu: whitelist by name (no LuckPerms needed), continue-last-location + safe spawn
menu = """menu_title: '&8Lendi SMP (Private)'
open_command: smp
register_command: true
size: 27
items:
  cont:
    material: GRASS_BLOCK
    slot: 11
    display_name: '&a&lContinue'
    lore:
      - '&7Jaha leave kiya tha wahi se'
    left_click_requirement:
      requirements:
        ok:
          type: regex matches
          input: '%player_name%'
          regex: '(?i)redshotog|spiderxswastik|void21738'
      deny_commands:
        - '[message] &cYe world sirf allowed players ke liye hai.'
        - '[close]'
    left_click_commands:
      - '[close]'
      - '[message] &aSMP me ja rahe ho...'
      - '[console] mv tp %player_name% ll:smp'
  spawn:
    material: RED_BED
    slot: 15
    display_name: '&e&lSMP Spawn'
    lore:
      - '&7Pehli baar ya spawn se shuru'
    left_click_requirement:
      requirements:
        ok:
          type: regex matches
          input: '%player_name%'
          regex: '(?i)redshotog|spiderxswastik|void21738'
      deny_commands:
        - '[message] &cYe world sirf allowed players ke liye hai.'
        - '[close]'
    left_click_commands:
      - '[close]'
      - '[console] execute in minecraft:smp run tp %player_name% 1.5 68 -57.5'
      - '[console] effect give %player_name% minecraft:slow_falling 20 0 true'
"""
wr("/plugins/DeluxeMenus/gui_menus/smp_menu.yml", menu)
# 2) MVI: smp group remembers last location + bed spawn
g = rd("/plugins/Multiverse-Inventories/groups.yml").decode()
g2 = re.sub(r"(  smp:\n    worlds:[^\n]*\n(?:    - [^\n]*\n)*    shares:)[^\n]*\n(?:    - [^\n]*\n)*", r"\1 [all, last_location, bed_spawn]\n", g)
if g2 == g: print("groups regex: no change"); print(g[-400:])
else: wr("/plugins/Multiverse-Inventories/groups.yml", g2); print("OK groups smp shares last_location")
# 3) data for void21738 (best guess file) + backups
src = "/world/players/data/9d9c1b36-2205-69ba-95e5-25dab75f81d8.dat"; b = rd(src)
if b:
    dst = f"/world/players/data/{off('void21738')}.dat"; old = rd(dst)
    if old: wr(dst + ".bak", old)
    wr(dst, b); print("OK void21738 ->", off("void21738"))
print("spider", off("Spiderxswastik"), "void", off("void21738"))
# 4) Duels: netherite kit
k = json.loads(rd("/plugins/Duels/kits.json").decode())
def it(t, n=1): return {"item": {"==": "org.bukkit.inventory.ItemStack", "v": 3955, "type": t, "amount": n}}
inv = {0: ("NETHERITE_SWORD",), 1: ("BOW",), 2: ("GOLDEN_APPLE", 8), 3: ("ENDER_PEARL", 4), 4: ("COOKED_BEEF", 16), 5: ("SHIELD",), 9: ("ARROW", 32)}
k["netherite"] = {"name": "netherite", "displayed": {"item": it("NETHERITE_SWORD")["item"]}, "usePermission": False, "arenaSpecific": False, "characteristics": [],
    "items": {"INVENTORY": {str(s): it(*v) for s, v in inv.items()},
              "ARMOR": {str(i + 1): it(x) for i, x in enumerate(["NETHERITE_HELMET", "NETHERITE_CHESTPLATE", "NETHERITE_LEGGINGS", "NETHERITE_BOOTS"])},
              "OFFHAND": {"0": it("SHIELD")}}}
wr("/plugins/Duels/kits.json", json.dumps(k, indent=2)); print("OK kits:", list(k))
