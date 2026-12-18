import sf, time
c = sf.connect()
for d in ("/", "/plugins", "/world", "/world/dimensions/minecraft"):
    try: print(d, [(e.filename, e.st_size) for e in sorted(c.listdir_attr(d), key=lambda e: e.filename)][:60])
    except Exception as e: print(d, "ERR", e)
try:
    print(c.open("/server.properties").read().decode()[:600])
except Exception as e: print("props err", e)
