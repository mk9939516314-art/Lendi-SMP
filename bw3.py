import sf, re
c = sf.connect()
with c.open("/commands.yml") as f: t = f.read().decode()
print(t[-300:])
if "accept:" not in t:
    t = re.sub(r"(?m)^aliases:\s*\n", "aliases:\n  accept:\n  - duel accept $1\n  deny:\n  - duel deny $1\n", t, count=1)
    with c.open("/commands.yml", "w") as f: f.write(t.encode())
print("OK" if "duel accept" in t else "NO aliases key")
