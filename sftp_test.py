import sf
c = sf.connect()
print("CONNECTED", sorted(c.listdir("/"))[:40])
print("plugins:", len(c.listdir("/plugins")), "| world dir:", "world" in c.listdir("/"))
