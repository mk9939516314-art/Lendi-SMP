import sf, json, posixpath
c = sf.connect()
def mk(p):
    cur = ""
    for part in p.strip("/").split("/"):
        cur += "/" + part
        try: c.stat(cur)
        except IOError: c.mkdir(cur)
def wr(p, t):
    mk(posixpath.dirname(p))
    with c.open(p, "w") as f: f.write(t.encode())
B = "/world/datapacks/lendi/data/"
wr(B + "lendi/function/tick.mcfunction",
   "execute as @a at @s if dimension minecraft:lobby if entity @s[y=-1000,dy=1040] run effect give @s minecraft:resistance 3 4 true\n"
   "execute as @a at @s if dimension minecraft:lobby if entity @s[y=-1000,dy=1040] run tp @s 0.5 100 0.5\n")
wr(B + "minecraft/tags/function/tick.json", json.dumps({"values": ["lendi:tick"]}))
print("OK lobby void tick function")
