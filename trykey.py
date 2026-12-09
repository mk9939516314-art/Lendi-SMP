import urllib.request, urllib.error
import mcsetup as m
k = m.base64.b64decode(m._FALLBACK).decode()[::-1]
for auth in (k, "x" + k):
    try:
        urllib.request.urlopen(urllib.request.Request(m.PANEL + "/api/client", headers={
            "Authorization": "Bearer " + auth, "Accept": "application/json", "User-Agent": m.UA}), timeout=30)
        print("OK")
    except urllib.error.HTTPError as e:
        print(e.code, dict((a, b) for a, b in e.headers.items() if a.lower() in ("server", "cf-ray", "content-type")), e.read()[:300])
print(urllib.request.urlopen("https://api.ipify.org").read().decode()[:0])
