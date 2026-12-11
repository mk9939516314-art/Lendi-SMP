import sf,re
c=sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
t=rd("/plugins/Duels/lang.yml")
for l in t.splitlines():
    if re.search(r"queue|createqueue|waiting|searching",l,re.I): print(l[:230])
print("----CFG")
t=rd("/plugins/Duels/config.yml"); i=t.find("\nqueue:"); print(t[i:i+2600])
