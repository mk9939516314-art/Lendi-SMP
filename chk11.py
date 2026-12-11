import sf,re
c=sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
print("=== duels_menu"); print(rd("/plugins/DeluxeMenus/gui_menus/duels_menu.yml")[:1800])
t=rd("/plugins/Duels/lang.yml")
for l in t.splitlines():
    if re.search(r"/%command%.*(queue|join|leave)|/queue|queues:",l,re.I): print("L",l[:200])
print("=== commands.yml"); print(rd("/plugins/Duels/commands.yml"))
for e in c.listdir_attr("/plugins/Duels/GUI"): print("GUI",e.filename)
print("=== shop head"); print(rd("/plugins/BedWars/shop.yml")[:1500])
print("=== cfg shop-ish")
for i,l in enumerate(rd("/plugins/BedWars/config.yml").splitlines()):
    if re.search(r"shop|click|quick|bedrock|geyser|floodgate|confirm",l,re.I): print(i,l[:160])
for e in c.listdir_attr("/plugins"):
    if re.search(r"citizens|sentinel|fancynpc|znpc|bedwars",e.filename,re.I): print("PL",e.filename)
