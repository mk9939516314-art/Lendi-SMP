#!/usr/bin/env python3
"""Read-only UUID/playerdata inspection for the Lendi SMP server."""
import json, os, re, sys, urllib.parse, urllib.request

PANEL = "https://panel.skilloraclouds.com"
HOST = "paid34.skilloraclouds.com"
JAVA_PORT = int(os.environ.get("JAVA_PORT", "25589"))
KEY = os.environ.get("PANEL_KEY", "").strip()
BEDROCK_UUID = "f8847e71-5e87-3398-a509-4846463ebf39"
JAVA_OFFLINE_UUID = "2cd54235-5ae6-3d65-9e35-f981fbb0599b"

if not KEY:
    sys.exit("PANEL_KEY secret is missing.")

def request(path):
    req = urllib.request.Request(
        PANEL + "/api/client" + path,
        headers={"Authorization": "Bearer " + KEY, "Accept": "application/json",
                 "User-Agent": "Lendi-SMP-UUID-Inspector/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return response.read()

def server_path(sid, suffix):
    return "/servers/" + sid + suffix

def list_dir(sid, directory):
    q = urllib.parse.quote(directory, safe="")
    data = json.loads(request(server_path(sid, "/files/list?directory=" + q)))
    return [x.get("attributes", {}).get("name", "") for x in data.get("data", [])]

def read_file(sid, path):
    q = urllib.parse.quote(path, safe="")
    return request(server_path(sid, "/files/contents?file=" + q)).decode("utf-8", "replace")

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
        sys.exit("Expected exactly one server allocation on Java port %s; found %s." %
                 (JAVA_PORT, len(matches)))
    attrs, ports = matches[0]
    sid = attrs["identifier"]
    print("Server:", attrs.get("name", "(unnamed)"))
    print("State:", attrs.get("current_state", "unknown"))
    print("Java port:", JAVA_PORT, "| allocations:", ports)

    try:
        props = read_file(sid, "/server.properties")
    except Exception as exc:
        print("Could not read server.properties:", type(exc).__name__)
        props = ""
    level = "world"
    for line in props.splitlines():
        if line.strip().startswith("level-name="):
            level = line.split("=", 1)[1].strip()
    print("server.properties level-name:", level or "(empty)")

    print("\nUUID targets:")
    print("Bedrock/conversion UUID:", BEDROCK_UUID)
    print("Calculated Java offline UUID for RedshotOG:", JAVA_OFFLINE_UUID)

    dirs = []
    for root in ["/" + level, "/smp", "/"]:
        for sub in ["playerdata", "stats", "advancements"]:
            p = root.rstrip("/") + "/" + sub
            if p not in dirs:
                dirs.append(p)
    for directory in dirs:
        try:
            names = list_dir(sid, directory)
            wanted = [n for n in names if BEDROCK_UUID in n.lower() or JAVA_OFFLINE_UUID in n.lower()]
            print("\n" + directory + ":")
            if wanted:
                for n in wanted:
                    print("  MATCH", n)
            else:
                print("  No matching UUID filenames; entries:", len(names))
        except Exception as exc:
            print("\n" + directory + ": unavailable (" + type(exc).__name__ + ")")

    try:
        log = read_file(sid, "/logs/latest.log")
        lines = log.splitlines()
        hits = [line for line in lines if "RedshotOG" in line or
                BEDROCK_UUID in line or JAVA_OFFLINE_UUID in line]
        print("\nLatest log matching lines (last 25):")
        if hits:
            for line in hits[-25:]:
                print(line[:500])
        else:
            print("No matching player/UUID lines found in latest.log.")
    except Exception as exc:
        print("\nCould not read latest.log:", type(exc).__name__)

    print("\nREAD-ONLY INSPECTION COMPLETE. No server files were changed.")
    
if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.exit("Inspection failed: " + type(exc).__name__ + ": " + str(exc))
