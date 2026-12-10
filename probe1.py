import sf, re
c=sf.connect(); t=c.open("/logs/latest.log").read().decode("utf8","replace").splitlines()
print(c.open("/usercache.json").read().decode()[:900])
for l in t:
    if re.search(r"UUID of player|logged in|lost connection|issued server command|Unknown|Incorrect|Could not|DeluxeMenus|Exception|smp|teleport|cancel", l, re.I) and "FancyLogger" not in l and "Skin" not in l: print(l[:240])
