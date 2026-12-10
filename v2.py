import sf, re
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode()
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
p = "/plugins/PrismSpawn/config.yml"; t = rd(p)
print("void-teleport lines:", re.findall(r"(?m)^\s*void-teleport:.*$", t))
t2 = re.sub(r"(?m)^(\s*)void-teleport:.*$", r"\1void-teleport: false", t)
if t2 != t: wr(p, t2); print("OK void-teleport off")
menu = """menu_title: '&8Lendi SMP'
open_command: smp
register_command: true
size: 27
items:
  go:
    material: GRASS_BLOCK
    slot: 13
    display_name: '&a&lLendi SMP'
    lore:
      - '&7Seedha apne SMP world me jao'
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
      - '[console] mv tp %player_name% ll:smp'
      - '[delay] 30'
      - '[console] execute as %player_name% unless dimension minecraft:smp in minecraft:smp run tp @s 1.5 68 -57.5'
      - '[console] execute as %player_name% unless dimension minecraft:smp run effect give @s minecraft:slow_falling 15 0 true'
"""
wr("/plugins/DeluxeMenus/gui_menus/smp_menu.yml", menu); print("OK smp menu single button")
