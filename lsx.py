import sf
c = sf.connect()
for d in ("duels", "lobby", "smp", "bw_solo", "survival"):
    p = f"/world/dimensions/minecraft/{d}/region"
    try: fs = c.listdir_attr(p); print(d, len(fs), "regions,", sum(e.st_size for e in fs) // 1024, "KB")
    except Exception as e: print(d, "ERR", e)
try: print("players/data:", len(c.listdir("/world/players/data")), "files")
except Exception as e: print("pd ERR", e)
print("plugins:", len([e for e in c.listdir("/plugins") if e.endswith(".jar")]), "jars")
