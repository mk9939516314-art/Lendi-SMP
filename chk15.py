import sf,re
c=sf.connect()
def rd(p):
    try:
        with c.open(p) as f: return f.read().decode("utf8","replace")
    except Exception as e: return "ERR "+str(e)
L=rd("/logs/latest.log").splitlines()
import os
# older logs too
for e in sorted(c.listdir_attr("/logs"),key=lambda e:e.st_mtime)[-4:]:
    print("LOGFILE",e.filename,e.st_size)
for l in L:
    if re.search(r"spider|admin start|Duels|duel |lendi.*(queue|Match)|Failed|moved wrongly",l,re.I) and "Via" not in l and "Loaded" not in l: print("L",l[:230])
print("=====FEATURES"); print("\n".join(x for x in rd("/plugins/EzLifesteal/features.yml").splitlines() if x.strip() and not x.strip().startswith("#"))[:2500])
print("=====WORLDS"); print("\n".join(x for x in rd("/plugins/EzLifesteal/lifesteal-worlds.yml").splitlines() if x.strip() and not x.strip().startswith("#"))[:1500])
print("=====BW"); t=rd("/plugins/BedWars/arenas/solo.yml"); print(t[:1800])
print("=====BWCFG"); print("\n".join(x for x in rd("/plugins/BedWars/config.yml").splitlines() if re.search(r"store|shop|villager|npc|entity|citizens|type",x,re.I))[:1500])
for e in c.listdir_attr("/plugins/BedWars"): print("BWF",e.filename)
