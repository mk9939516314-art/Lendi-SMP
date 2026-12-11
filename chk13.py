import sf,re
c=sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
print("ARENAS",rd("/plugins/Duels/arenas.json"))
for l in rd("/plugins/Duels/lang.yml").splitlines():
    if re.search(r"/%command%ñ| /%command% <|/%command% (accept|deny|<player>|\[)|\{PREFIX\}.*(kit.*select|select.*kit)",l,re.I) and "queue" not in l.lower(): print("U",l[:170])
for l in rd("/logs/latest.log").splitlines():
    if re.search(r"form send|Duels.*(queue|match)|LendiCore|void21738|RedshotOG.*issued|issued.*queue",l,re.I) and "Via" not in l: print("LOG",l[:190])
