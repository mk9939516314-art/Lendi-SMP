import sf
c = sf.connect()
def wr(p, t):
    with c.open(p, "w") as f: f.write(t.encode())
wr("/plugins/DeluxeMenus/gui_menus/hub.yml", """menu_title: '&8Lobby'
open_command:
  - hub
  - lobby
register_command: true
size: 9
open_requirement:
  requirements:
    never:
      type: has permission
      permission: lendi.never.open.this
  deny_commands:
    - '[console] mv tp %player_name% w:lobby'
items:
  lobby:
    material: NETHER_STAR
    slot: 4
    display_name: '&fLobby'
""")
wr("/plugins/DeluxeMenus/gui_menus/smp_menu.yml", """menu_title: '&8Lendi SMP'
open_command: smp
register_command: true
size: 9
open_requirement:
  requirements:
    allowed:
      type: regex matches
      input: '%player_name%'
      regex: '(?i)redshotog|spiderxswastik|void21738'
  deny_commands:
    - '[message] &cYe world sirf allowed players ke liye hai.'
items:
  go:
    material: GRASS_BLOCK
    slot: 4
    display_name: '&a&lLendi SMP'
    left_click_commands:
      - '[close]'
      - '[console] mv tp %player_name% ll:smp'
""")
print("OK hub = direct teleport (no menu), smp menu = single button, no forced fallback")
