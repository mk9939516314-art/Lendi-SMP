import sf, time, stat
c = sf.connect()
def walk(p, d=0):
    try: items = c.listdir_attr(p)
    except Exception: return
    for a in items:
        full = p + "/" + a.filename
        if stat.S_ISDIR(a.st_mode):
            if d < 3: walk(full, d + 1)
        else:
            if any(k in a.filename for k in ("RedshotOG", "redshotog", "f8847e71")) or d == 0:
                print(full, a.st_size, time.strftime("%m-%d %H:%M", time.gmtime(a.st_mtime)))
walk("/plugins/Multiverse-Inventories")
walk("/world/players/data")
print([ (a.filename, a.st_size) for a in c.listdir_attr("/logs")][-8:])
