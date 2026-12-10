import os, sys, urllib.request, urllib.error
url = "https://panel.skilloraclouds.com/api/client"
key = os.environ.get("PANEL_KEY", "").strip()
if not key:
    print("API_CHECK: cannot test; PANEL_KEY secret is missing.")
    sys.exit(2)
req = urllib.request.Request(url, headers={
    "Authorization": "Bearer " + key,
    "Accept": "application/json",
    "User-Agent": "Lendi-API-Connectivity-Check/1.0",
})
try:
    with urllib.request.urlopen(req, timeout=25) as response:
        body = response.read(2000).decode("utf-8", "replace")
        print("API_REACHABLE: yes")
        print("HTTP_STATUS:", response.status)
        print("AUTHENTICATED:", "yes" if response.status == 200 else "unknown")
        print("RESPONSE_TYPE:", response.headers.get("Content-Type", "unknown"))
        print("BODY_PREVIEW:", body[:300].replace("\\n", " "))
except urllib.error.HTTPError as e:
    print("API_REACHABLE: yes")
    print("HTTP_STATUS:", e.code)
    print("AUTHENTICATED:", "no/unknown (server rejected request)")
    print("ERROR_BODY:", e.read(300).decode("utf-8", "replace"))
    sys.exit(1)
except Exception as e:
    print("API_REACHABLE: no/unknown")
    print("ERROR:", type(e).__name__, str(e)[:200])
    sys.exit(1)
