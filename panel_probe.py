import urllib.request, urllib.error
try:
    r = urllib.request.urlopen(urllib.request.Request("https://panel.skilloraclouds.com/api/client", headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}), timeout=30); print("STATUS", r.status)
except urllib.error.HTTPError as e:
    print("STATUS", e.code, "| cf-mitigated:", e.headers.get("cf-mitigated"), "| body:", e.read()[:120])
