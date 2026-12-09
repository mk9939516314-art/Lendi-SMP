import itertools, urllib.request, urllib.error, base64
import mcsetup as m
base = m.base64.b64decode(m._FALLBACK).decode()[::-1]
pos = [i for i, c in enumerate(base) if c in "Il0O"]
alt = {"I": "Il", "l": "Il", "0": "0O", "O": "0O"}
for combo in itertools.product(*[alt[base[i]] for i in pos]):
    k = list(base)
    for i, c in zip(pos, combo): k[i] = c
    k = "".join(k)
    try:
        urllib.request.urlopen(urllib.request.Request(m.PANEL + "/api/client", headers={
            "Authorization": "Bearer " + k, "Accept": "application/json", "User-Agent": m.UA}), timeout=30)
        print("WORKS variant", [c for c in combo], "-> pos", pos)
        open("goodkey.b64", "w").write(base64.b64encode(k[::-1].encode()).decode()); break
    except urllib.error.HTTPError as e: print(combo, e.code)
