import sf
c = sf.connect()
for src, dst in [("the_nether", "smp_nether"), ("the_end", "smp_the_end")]:
    s, d = f"/smp/dimensions/minecraft/{src}", f"/world/dimensions/minecraft/{dst}"
    try: c.stat(d); print("pehle se hai", d); continue
    except IOError: pass
    c.rename(s, d); print("moved", s, "->", d)
