import sf, re
c = sf.connect()
L = c.open("/logs/latest.log").read().decode("utf8", "replace").splitlines()
pat = r"Bootstrap|ERROR|Exception|Could not|Unknown|does not exist|failed|Created|Imported|import|npc|NPC|Registered|permission"
out = [l[:190] for l in L if re.search(pat, l) and "FancyAnalytics" not in l]
print("N", len(L)); print("\n".join(out[-90:]))
for p in ("/plugins/LendiCore/.bootstrap-done", "/plugins/LendiCore/.configs-ready"):
    try: c.stat(p); print("EXISTS", p)
    except IOError: print("MISSING", p)
try: print(c.listdir("/world/dimensions/minecraft"))
except Exception as e: print(e)
