import os, re, mcsetup as M, sf
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
c = sf.connect()
L = c.open("/logs/latest.log").read().decode("utf8","replace").splitlines()
print("\n".join(l[:190] for l in L if re.search(r"LuckPerms|lp |permission|Set |denied|Unknown", l, re.I))[-3500:])
