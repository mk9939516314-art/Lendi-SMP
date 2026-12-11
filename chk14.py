import sf
c=sf.connect()
for base in ["/world/dimensions/minecraft/pvp","/pvp","/world/dimensions/minecraft/pvp/region"]:
    try:
        for e in c.listdir_attr(base): print("L",base,e.filename,e.st_size)
    except Exception as ex: print("L",base,"ERR",ex)
