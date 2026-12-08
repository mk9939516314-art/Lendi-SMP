#!/usr/bin/env python3
"""Install the latest stable Paper build for Minecraft 26.3 on the configured Pterodactyl server.
This is deliberately standalone: it does not import or modify mcsetup.py.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

PANEL = "https://panel.skilloraclouds.com"
SERVER_PORT = 25589
MC_VERSION = "26.3"
TARGET_JAR = "server.jar"
UA = "lendi-paper-installer/1.0"
KEY = os.environ.get("PANEL_KEY", "").strip()


def request(url, method="GET", data=None, headers=None, timeout=180):
    req = urllib.request.Request(
        url, data=data, method=method,
        headers={"User-Agent": UA, **(headers or {})}
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def api(path, method="GET", body=None):
    if not KEY:
        sys.exit("Missing GitHub Actions secret: PANEL_KEY")
    headers = {
        "Authorization": "Bearer " + KEY,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    payload = json.dumps(body).encode() if body is not None else None
    return json.loads(request(PANEL + "/api/client" + path, method, payload, headers))


def paper_download():
    base = "https://api.papermc.io/v2/projects/paper"
    versions = json.loads(request(base + "/versions"))
    if MC_VERSION not in versions.get("versions", []):
        sys.exit(f"PaperMC does not list Minecraft {MC_VERSION}; refusing to install a different version.")

    builds = json.loads(request(f"{base}/versions/{MC_VERSION}/builds"))
    stable = [b for b in builds.get("builds", []) if b.get("channel", "default") == "default"]
    if not stable:
        sys.exit(f"No stable Paper builds found for Minecraft {MC_VERSION}; refusing prereleases.")
    build = max(stable, key=lambda b: int(b["build"]))
    number = int(build["build"])
    filename = f"paper-{MC_VERSION}-{number}.jar"
    url = f"{base}/versions/{MC_VERSION}/builds/{number}/downloads/{filename}"
    print(f"Downloading Paper {MC_VERSION}, build {number} (stable)...")
    return filename, request(url, timeout=300)


def find_server():
    data = api("")
    matches = []
    for item in data.get("data", []):
        attrs = item.get("attributes", {})
        allocations = item.get("relationships", {}).get("allocations", {}).get("data", [])
        if any(a.get("attributes", {}).get("port") == SERVER_PORT for a in allocations):
            matches.append(attrs)
    if len(matches) != 1:
        sys.exit(f"Expected exactly one server using port {SERVER_PORT}; found {len(matches)}.")
    return matches[0]


def state(server_id):
    return api(f"/servers/{server_id}/resources").get("attributes", {}).get("current_state")


def wait_offline(server_id):
    deadline = time.time() + 180
    while time.time() < deadline:
        current = state(server_id)
        if current == "offline":
            return
        time.sleep(5)
    sys.exit("Server did not stop within 180 seconds. No JAR was replaced.")


def get_file_url(server_id, endpoint, file_name):
    path = f"/servers/{server_id}/files/{endpoint}"
    if endpoint != "upload":
        path += "?file=" + urllib.parse.quote(file_name, safe="")
    result = api(path)
    return result.get("attributes", {}).get("url")


def upload(server_id, file_name, content):
    upload_url = get_file_url(server_id, "upload", "/")
    if not upload_url:
        sys.exit("Panel did not provide a file-upload URL.")
    boundary = uuid.uuid4().hex
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="files"; filename="{file_name}"\r\n'
        "Content-Type: application/java-archive\r\n\r\n"
    ).encode() + content + f"\r\n--{boundary}--\r\n".encode()
    request(upload_url, "POST", body, {
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    }, timeout=300)


def main():
    if not KEY:
        sys.exit("Set PANEL_KEY in GitHub Actions repository secrets.")
    filename, jar = paper_download()
    print(f"Downloaded {filename} ({len(jar):,} bytes).")

    server = find_server()
    server_id = server["identifier"]
    print(f"Target server: {server.get('name', server_id)} (allocation port {SERVER_PORT})")

    current = state(server_id)
    if current != "offline":
        print(f"Server state is {current}; sending stop signal...")
        api(f"/servers/{server_id}/power", "POST", {"signal": "stop"})
        wait_offline(server_id)

    # Keep a copy of the current server.jar in the server root before replacement.
    try:
        old_url = get_file_url(server_id, "download", TARGET_JAR)
        if old_url:
            old_jar = request(old_url, timeout=180)
            if old_jar:
                upload(server_id, TARGET_JAR + ".backup", old_jar)
                print("Backed up existing server.jar as server.jar.backup.")
    except urllib.error.HTTPError as exc:
        if exc.code not in (404,):
            raise
        print("No existing server.jar found; skipping backup.")

    upload(server_id, TARGET_JAR, jar)
    print(f"Installed Paper {MC_VERSION} build {filename} as {TARGET_JAR}.")
    print("Server remains OFFLINE. Start it from your hosting panel and verify the console version.")
    print("If your panel startup command uses a different JAR filename, update its SERVER_JARFILE setting to server.jar before starting.")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1000]
        sys.exit(f"HTTP {exc.code}: {detail}")
