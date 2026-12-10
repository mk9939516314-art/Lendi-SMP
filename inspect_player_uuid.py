#!/usr/bin/env python3
"""Read-only live inspection of RedshotOG Java/Floodgate UUIDs and SMP playerdata."""
import hashlib, json, os, sys, time, urllib.parse, urllib.request, urllib.error, uuid

PANEL = "https://panel.skilloraclouds.com"
JAVA_PORT = int(os.environ.get("JAVA_PORT", "25589"))
PLAYER = "RedshotOG"
SUPPLIED_UUID = "f8847e71-5e87-3398-a509-4846463ebf39"
KEY = os.environ.get("PANEL_KEY", "").strip()

if not KEY:
    sys.exit("PANEL_KEY secret is missing.")

def request(path):
    req = urllib.request.Request(
        PANEL + "/api/client" + path,
        headers={"Authorization": "Bearer " + KEY, "Accept": "application/json",
                 "User-Agent": "Lendi-SMP-UUID-Inspector/2.1"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise
            print("Panel HTTP %s on %s; retry %s/5..." %
                  (exc.code, path.split("?")[0], attempt + 1), flush=True)
        except urllib.error.URLError:
            if attempt == 5:
                raise
            print("Panel connection issue on %s; retry %s/5..." %
                  (path.split("?")[0], attempt + 1), flush=True)
        time.sleep(min(8 * (attempt + 1), 40))

def sp(sid, suffix):
    return "/servers/" + sid + suffix

def read_file(sid, path):
    q = urllib.parse.quote(path, safe="")
    return request(sp(sid, "/files/contents?file=" + q)).decode("utf-8", "replace")

def list_dir(sid, directory):
    q = urllib.parse.quote(directory, safe="")
    data = json.loads(request(sp(sid, "/files/list?directory=" + q)))
    return [x.get("attributes", {}) for x in data.get("data", [])]

def offline_uuid(name):
    raw = bytearray(hashlib.md5(("OfflinePlayer:" + name).encode("utf-8")).digest())
    raw[6] = (raw[6] & 0x0f) | 0x30
    raw[8] = (raw[8] & 0x3f) | 0x80
    return str(uuid.UUID(bytes=bytes(raw)))

def main():
    servers = json.loads(request("/servers")).get("data", [])
    matches = []
    for item in servers:
        attrs = item.get("attributes", {})
        allocations = attrs.get("relationships", {}).get("allocations", {}).get("data", [])
        ports = [a.get("attributes", {}).get("port") for a in allocations]
        if JAVA_PORT in ports:
            matches.append((attrs, ports))
    if len(matches) != 1:
        sys.exit("Expected exactly one server on Java port %s; found %s." %
                 (JAVA_PORT, len(matches)))
    attrs, ports = matches[0]
    sid = attrs["identifier"]
    print("Server:", attrs.get("name", "(unnamed)"))
    print("State:", attrs.get("current_state", "unknown"))
    print("Java port:", JAVA_PORT, "| allocations:", ports)

    props = read_file(sid, "/server.properties")
    level = "world"
    online_mode = "(not found)"
    for line in props.splitlines():
        if line.strip().startswith("level-name="):
            level = line.split("=", 1)[1].strip()
        if line.strip().startswith("online-mode="):
            online_mode = line.split("=", 1)[1].strip()
    print("server.properties level-name:", level)
    print("server.properties online-mode:", online_mode)

    calculated = offline_uuid(PLAYER)
    print("\nUUID cross-check:")
    print("Supplied UUID:                 ", SUPPLIED_UUID)
    print("Calculated OfflinePlayer UUID:", calculated)
    print("Supplied equals offline UUID: ", str(SUPPLIED_UUID == calculated).lower())

    try:
        cache = json.loads(read_file(sid, "/usercache.json"))
        print("\nusercache.json entries for RedshotOG:")
        found = False
        for entry in cache:
            name = str(entry.get("name", ""))
            if name.casefold() in (PLAYER.casefold(), ("." + PLAYER).casefold()):
                found = True
                print("  name=%r uuid=%s expiresOn=%s" %
                      (name, entry.get("uuid"), entry.get("expiresOn")))
        if not found:
            print("  No exact RedshotOG or .RedshotOG entry.")
    except Exception as exc:
        print("\nusercache.json unavailable:", type(exc).__name__, str(exc)[:180])

    roots = []
    for root in ["/smp", "/" + level, "/world"]:
        if root not in roots:
            roots.append(root)
    print("\nWorld player-data file inventory (read-only):")
    for root in roots:
        for sub in ["playerdata", "stats", "advancements"]:
            directory = root.rstrip("/") + "/" + sub
            try:
                entries = list_dir(sid, directory)
                files = [e.get("name", "") for e in entries if e.get("is_file")]
                print("  %s: %d files" % (directory, len(files)))
                if sub == "playerdata":
                    for filename in sorted(files):
                        if filename.lower().endswith(".dat"):
                            print("    " + filename)
            except Exception as exc:
                print("  %s: unavailable (%s)" % (directory, type(exc).__name__))

    try:
        lines = read_file(sid, "/logs/latest.log").splitlines()
        hits = [line for line in lines if PLAYER.casefold() in line.casefold()
                or SUPPLIED_UUID in line.casefold()
                or "UUID of player" in line
                or "Floodgate" in line]
        print("\nLatest log matches (last 50):")
        if hits:
            for line in hits[-50:]:
                print("  " + line[:700])
        else:
            print("  No matching lines in latest.log.")
    except Exception as exc:
        print("\nlatest.log unavailable:", type(exc).__name__, str(exc)[:180])

    print("\nREAD-ONLY INSPECTION COMPLETE. No files, player data, or configs were changed.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.exit("Inspection failed: " + type(exc).__name__ + ": " + str(exc))
