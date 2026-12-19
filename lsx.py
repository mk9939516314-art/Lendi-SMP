import os, re, sf
c = sf.connect()
print("LOGS", sorted(c.listdir("/logs"))[-6:])
t = c.open("/logs/latest.log").read().decode("utf8","replace").splitlines()
print("LINES", len(t)); print("\n".join(l[:220] for l in t[-40:]))
