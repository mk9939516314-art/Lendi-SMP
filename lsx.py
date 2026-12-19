import re, sf
c = sf.connect()
def rd(p):
    try: return c.open(p).read().decode("utf8","replace")
    except Exception as e: return "ERR %s" % e
t = rd("/plugins/BedWars/config.yml").splitlines()
i = [k for k, l in enumerate(t) if l.startswith("resources")]
print("CFGRES", "\n".join(t[i[0]:i[0] + 70]) if i else "no resources section")
print("CFGKEYS", [l for l in t if re.match(r"^[a-z\-]+:", l)][:80])
s = rd("/plugins/BedWars/shop.yml"); print("SHOPLEN", len(s)); print("SHOP", s[:3500])
print("FILES", c.listdir("/plugins/BedWars"))
