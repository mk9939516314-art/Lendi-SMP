import sf
c=sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
print("=====CONFIG"); print("\n".join(l for l in rd("/plugins/BedWars/config.yml").splitlines() if l.strip() and not l.strip().startswith("#"))[:6000])
print("=====SHOP"); print(rd("/plugins/BedWars/shop.yml")[:3000])
print("=====DUELCFG"); t=rd("/plugins/Duels/config.yml"); print("\n".join(f"{i}:{l}" for i,l in enumerate(t.splitlines()) if any(k in l.lower() for k in ("accept","gui","request","bedrock","form"))) [:1500])
