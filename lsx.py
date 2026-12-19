import os, re, mcsetup as M, sf
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
t = c.open("/logs/latest.log").read().decode("utf8","replace").splitlines(); print("STATE", M.state()); print("\n".join(t[-12:]))
print("LINES", len(t))
print("\n".join(l[:200] for l in t if re.search(r"ERROR|Exception|joined|left the game|lost connection|LendiCore|BedWars.*(arena|Arena)|Yodha", l) and "Essentials] You are" not in l)[-3500:])
