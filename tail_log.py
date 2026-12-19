import sf, time
c = sf.connect()
st = c.stat("/logs/latest.log"); print("MTIME_AGE_S", int(time.time() - st.st_mtime), "size", st.st_size)
t = c.open("/logs/latest.log").read().decode("utf8", "replace").splitlines()
for l in t[-25:]: print("L|", l[:200])
