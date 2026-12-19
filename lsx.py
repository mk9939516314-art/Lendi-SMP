import re, sf
c = sf.connect()
t = c.open("/logs/latest.log").read().decode("utf8","replace").splitlines()
print("LINES", len(t))
print("\n".join(l[:300] for l in t if re.search(r"Duels|\[DuelsGui\]|Exception|ERROR|at lendi|Caused|WARN.*Lendi|Mannequin|bot|queue", l, re.I) and "Essentials] You are" not in l)[-5500:])
