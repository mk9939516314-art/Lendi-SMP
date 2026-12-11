import io, tempfile, json, sf, nbtlib
c=sf.connect(); D="/world/players/data"
def items(f):
    with c.open(D+"/"+f) as fh: raw=fh.read()
    p=tempfile.mktemp(); open(p,"wb").write(raw); r=nbtlib.load(p)
    return [(str(i.get("id","?")).replace("minecraft:",""),int(i.get("count",i.get("Count",1)))) for i in r.get("Inventory",[])], [round(float(x)) for x in r.get("Pos",[])], str(r.get("Dimension",""))
for f in ["b18297a0-3895-388b-84df-42b1f813b4f5.dat","9d9c1b36-2205-69ba-95e5-25dab75f81d8.dat","7ee8daa5-47ba-3e78-b1c1-353fe9aeac60.dat"]:
    try: print("ITEMS",f[:8],items(f))
    except Exception as e: print("ITEMS",f[:8],"ERR",e)
for g in ["smp","hub","survival","lifesteal"]:
    try:
        for e in c.listdir_attr("/plugins/Multiverse-Inventories/groups/"+g):
            if "void" in e.filename.lower() or "redshot" in e.filename.lower(): print("MVI",g,e.filename,e.st_size)
    except Exception as ex: print("MVI",g,"ERR",ex)
try:
    with c.open("/plugins/Multiverse-Inventories/groups/smp/void21738.json") as fh: t=fh.read().decode()
    print("MVIJSON",t[:900])
except Exception as ex: print("MVIJSON ERR",ex)
