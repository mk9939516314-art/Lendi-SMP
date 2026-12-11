import sf,re
c=sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
for l in rd("/logs/latest.log").splitlines():
    if re.search(r"update|outdated|new version|download",l,re.I) and "Via" not in l: print("LOG",l[:220])
t=rd("/plugins/BedWars/config.yml")
for i,l in enumerate(t.splitlines()):
    if re.search(r"update|version",l,re.I): print("CFG",i,l[:200])
for e in c.listdir_attr("/plugins"):
    if re.search(r"bedwars",e.filename,re.I): print("PL",e.filename,e.st_size)
