import sf, re, time
c = sf.connect(); U = "f8847e71"
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8", "replace")
print("GROUPS:\n" + rd("/plugins/Multiverse-Inventories/groups.yml"))
for base in ("/plugins/Multiverse-Inventories/groups", "/plugins/Multiverse-Inventories/worlds", "/plugins/Multiverse-Inventories/players"):
    try:
        for a in c.listdir_attr(base):
            if a.longname and a.longname.startswith("d"):
                try:
                    fs = [(x.filename, x.st_size, time.strftime("%H:%M", time.gmtime(x.st_mtime))) for x in c.listdir_attr(base + "/" + a.filename) if U in x.filename]
                    if fs: print(base.split("/")[-1], a.filename, fs)
                except Exception: pass
            elif U in a.filename: print(base, a.filename, a.st_size)
    except Exception as e: print(base, e)
L = rd("/logs/latest.log").splitlines()
for l in L:
    if re.search(r"RedshotOG|Teleported|MV|Multiverse-Inv", l) and "FancyLogger" not in l: print(l[:190])
