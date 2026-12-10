import sf
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8", "replace")
print("HUB:\n" + rd("/plugins/DeluxeMenus/gui_menus/hub.yml"))
print("CFG:\n" + rd("/plugins/DeluxeMenus/config.yml"))
print("ESS hub?", [l for l in rd("/commands.yml").splitlines()][:30])
import re
for p in ("/plugins/PrismSpawn/hotbar.yml",):
    t = rd(p); print(p, re.findall(r"(?m).*(hub|spawn|command).*", t)[:15])
