import sf, gzip, re
c = sf.connect()
t = gzip.decompress(c.open("/logs/2026-12-18-2.log.gz", "rb").read()).decode("utf8", "replace")
ls = t.splitlines(); out = []
for i, l in enumerate(ls):
    if re.search(r"lobby|Lobby|VoidGen|import", l) and "issued" not in l: out.append(l[:260])
print("\n".join(out[:40]))
print("--- dims dir listing")
for d in ("/world/dimensions/minecraft/lobby", "/world/dimensions/minecraft/lobby/region"):
    try: print(d, [(e.filename, e.st_size) for e in c.listdir_attr(d)])
    except Exception as e: print(d, "ERR", e)
