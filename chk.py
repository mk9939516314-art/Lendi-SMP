import sf, re, collections
c = sf.connect()
with c.open("/logs/latest.log") as f: L = f.read().decode("utf8", "replace").splitlines()
print("lines", len(L))
seen = collections.Counter()
for l in L:
    if re.search(r"Grim|grim|WARN|ERROR|Exception|kicked|Kicked|setback|Can't keep up|overloaded", l) and "FancyLogger" not in l:
        k = re.sub(r"\d+", "#", l[11:])[:160]; seen[k] += 1
for k, n in seen.most_common(45): print(n, k)
print("---- last hub/lobby related")
for l in L[-400:]:
    if re.search(r"hub|spawn|Teleported|logged in|lost connection|left the game|Grim", l, re.I): print(l[:200])
