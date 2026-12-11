import sf
c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
for fn in ["config.yml","features.yml","smurf.yml","lifesteal-mobs.yml"]:
    print("====",fn); print("\n".join(l for l in rd("/plugins/EzLifesteal/"+fn).splitlines() if l.strip() and not l.strip().startswith("#"))[:1100])
for e in c.listdir_attr("/plugins/EzLifesteal/languages"): print("LANG",e.filename,e.st_size)
import re
for e in c.listdir_attr("/plugins/EzLifesteal/languages")[:1]:
    t=rd("/plugins/EzLifesteal/languages/"+e.filename)
    print("\n".join(l for l in t.splitlines() if re.search(r"heart|world|lost|gain",l,re.I))[:2500])
