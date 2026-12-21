import os, re, yaml, sf
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8", "replace")
    except Exception: return None
def wr(p, d):
    with c.open(p, "wb") as f: f.set_pipelined(True); f.write(d if isinstance(d, bytes) else d.encode())
# ---- resources: Hypixel style (iron / gold / diamond / emerald)
p = "/plugins/BedWars/config.yml"; t = rd(p)
new = """resources:
  iron:
    material: IRON_INGOT
    color: GRAY
    name: Iron
    interval: 1.5
    spread: 1.0
  gold:
    material: GOLD_INGOT
    color: GOLD
    name: Gold
    interval: 7.5
    spread: 1.0
  diamond:
    material: DIAMOND
    color: AQUA
    name: Diamond
    interval: 30
    spread: 1.0
  emerald:
    material: EMERALD
    color: GREEN
    name: Emerald
    interval: 65
    spread: 1.0
"""
t2 = re.sub(r"(?ms)^resources:\n.*?(?=^respawn:)", new, t); assert t2 != t or "diamond:" in t
wr(p + ".before-hypixel", t); wr(p, t2); print("OK config resources -> iron/gold/diamond/emerald")
# ---- shop
def st(typ, amt=1, name=None, lore=None, ench=None, potion=None):
    d = {"type": typ, "amount": amt}
    if name: d["display-name"] = name
    if lore: d["lore"] = lore
    if ench: d["enchants"] = ench
    if potion: d["potion-type"] = potion
    return d
def it(price, stack, props=None):
    d = {"price": price, "stack": stack}
    if props: d["properties"] = props
    return d
def cat(icon, name, lore, items): return {"stack": f"{icon};1;{name};{lore}", "items": items}
TEAM = "applycolorbyteam"
wool = it("4 of iron", st("white_wool", 16, "&fWool"), TEAM); clay = it("12 of iron", st("white_terracotta", 16, "&fHardened Clay"), TEAM)
glass = it("12 of iron", st("white_stained_glass", 4, "&fBlast-Proof Glass"), TEAM); endst = it("24 of iron", st("end_stone", 12, "&fEnd Stone"))
ladder = it("4 of iron", st("ladder", 16, "&fLadder")); planks = it("4 of gold", st("oak_planks", 16, "&fOak Wood Planks")); obs = it("4 of emerald", st("obsidian", 4, "&fObsidian"))
ssword = it("10 of iron", st("stone_sword", 1, "&fStone Sword")); isword = it("7 of gold", st("iron_sword", 1, "&fIron Sword")); dsword = it("4 of emerald", st("diamond_sword", 1, "&fDiamond Sword"))
kb = it("5 of gold", st("stick", 1, "&fKnockback Stick", None, {"knockback": 1}))
cl_b = it("24 of iron", st("chainmail_boots", 1, "&fChainmail Armor", ["Permanent: leggings + boots", "Auto equip hota hai"]))
ir_b = it("12 of gold", st("iron_boots", 1, "&fIron Armor", ["Permanent: leggings + boots", "Auto equip hota hai"]))
di_b = it("6 of emerald", st("diamond_boots", 1, "&fDiamond Armor", ["Permanent: leggings + boots", "Auto equip hota hai"]))
shears = it("20 of iron", st("shears", 1, "&fShears"))
wpick = it("10 of iron", st("wooden_pickaxe", 1, "&fWooden Pickaxe", None, {"efficiency": 1})); ipick = it("10 of iron", st("iron_pickaxe", 1, "&fIron Pickaxe", None, {"efficiency": 2}))
gpick = it("3 of gold", st("golden_pickaxe", 1, "&fGolden Pickaxe", None, {"efficiency": 2, "sharpness": 2})); dpick = it("6 of gold", st("diamond_pickaxe", 1, "&fDiamond Pickaxe", None, {"efficiency": 3}))
waxe = it("10 of iron", st("wooden_axe", 1, "&fWooden Axe", None, {"efficiency": 1})); saxe = it("10 of iron", st("stone_axe", 1, "&fStone Axe", None, {"efficiency": 1}))
iaxe = it("3 of gold", st("iron_axe", 1, "&fIron Axe", None, {"efficiency": 2})); daxe = it("6 of gold", st("diamond_axe", 1, "&fDiamond Axe", None, {"efficiency": 3}))
arrow = it("2 of gold", st("arrow", 6, "&fArrow")); bow1 = it("12 of gold", st("bow", 1, "&fBow")); bow2 = it("24 of gold", st("bow", 1, "&fBow (Power I)", None, {"power": 1})); bow3 = it("6 of emerald", st("bow", 1, "&fBow (Power I, Punch I)", None, {"power": 1, "punch": 1}))
speed = it("1 of emerald", st("potion", 1, "&fSpeed II Potion (45s)", None, None, "strong_swiftness")); jump = it("1 of emerald", st("potion", 1, "&fJump V Potion (45s)", None, None, "strong_leaping")); invis = it("2 of emerald", st("potion", 1, "&fInvisibility Potion (30s)", None, None, "invisibility"))
gapple = it("3 of gold", st("golden_apple", 1, "&fGolden Apple"))
fireball = it("40 of iron", st("fire_charge", 1, "&fFireball", ["Right-click to launch!", "Knocks back anything it hits."]), "ThrowableFireball")
tnt = it("8 of gold", st("tnt", 1, "&fTNT"), [{"name": "AutoIgniteableTnt", "explosion-time": 4, "damage-placer": True}])
pearl = it("4 of emerald", st("ender_pearl", 1, "&fEnder Pearl")); water = it("3 of gold", st("water_bucket", 1, "&fWater Bucket")); milk = it("4 of gold", st("milk_bucket", 1, "&fMagic Milk"))
sponge = it("3 of gold", st("sponge", 4, "&fSponge")); golem = it("120 of iron", st("ghast_spawn_egg", 1, "&fDream Defender", ["Iron golem that defends your base."]), [{"name": "Golem", "speed": 0.25, "follow-range": 16.0}])
cats = [
 cat("nether_star", "&6Quick Buy", "Sabse zaroori items", [wool, ssword, cl_b, wpick, bow1, speed, tnt, planks, isword, shears, gapple, water]),
 cat("terracotta", "&aBlocks", "Bed bachane ke liye blocks", [wool, clay, glass, endst, ladder, planks, obs]),
 cat("golden_sword", "&aMelee", "Swords aur knockback", [ssword, isword, dsword, kb]),
 cat("iron_boots", "&aArmor", "Permanent armor (leggings + boots, auto equip)", [cl_b, ir_b, di_b]),
 cat("stone_pickaxe", "&aTools", "Shears, pickaxe, axe", [shears, wpick, ipick, gpick, dpick, waxe, saxe, iaxe, daxe]),
 cat("bow", "&aRanged", "Bow aur arrows", [arrow, bow1, bow2, bow3]),
 cat("brewing_stand", "&aPotions", "Speed, jump, invisibility", [speed, jump, invis]),
 cat("tnt", "&aUtility", "Fireball, TNT, pearl & more", [gapple, fireball, tnt, pearl, water, milk, sponge, golem]),
]
doc = {"options": {"rows": 3, "render-actual-rows": 6, "render-offset": 18, "render-header-start": 0, "render-footer-start": 45, "items-on-row": 9, "show-page-numbers": False, "inventory-type": "CHEST"}, "data": cats}
old = rd("/plugins/BedWars/shop.yml")
if old: wr("/plugins/BedWars/shop.yml.before-hypixel", old)
wr("/plugins/BedWars/shop.yml", yaml.safe_dump(doc, sort_keys=False, allow_unicode=True)); print("OK shop.yml written, categories:", len(cats), "items:", sum(len(x["items"]) for x in cats))

# ---- BedWars menu: rejoin pearl
mp = "/plugins/DeluxeMenus/gui_menus/bedwars_menu.yml"; m = rd(mp)
if m:
    y = yaml.safe_load(m); items = y.setdefault("items", {})
    items["rejoin"] = {"material": "ENDER_PEARL", "slot": 22, "display_name": "&d&lREJOIN GAME",
        "lore": ["&7Agar tumne chalte hue match se", "&7leave kar diya ho to wapas jao", "&8(click karo)"], "left_click_commands": ["[close]", "[player] bw rejoin"]}
    wr(mp, yaml.safe_dump(y, sort_keys=False, allow_unicode=True)); print("OK bedwars menu rejoin pearl")
else: print("bedwars_menu.yml missing")
