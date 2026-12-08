#!/usr/bin/env python3
"""Safely install the latest STABLE Paper build for Minecraft 26.3 via Pterodactyl."""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
import io
from datetime import datetime, timezone

PANEL = "https://panel.skilloraclouds.com"
SERVER_PORT = 25589
MC_VERSION = "26.3"
TARGET_JAR = os.environ.get("SERVER_JARFILE", "server.jar").strip()
UA = "Lendi-SMP-Paper-Installer/2.0 (https://github.com/mk9939516314-art/Lendi-SMP)"
KEY = os.environ.get("PANEL_KEY", "").strip()


def request(url, method="GET", data=None, headers=None, timeout=300):
    req = urllib.request.Request(url, data=data, method=method,
        headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def api(path, method="GET", body=None):
    if not KEY:
        raise RuntimeError("Missing GitHub Actions secret PANEL_KEY.")
    headers = {"Authorization": "Bearer " + KEY, "Accept": "application/json",
               "Content-Type": "application/json"}
    payload = json.dumps(body).encode("utf-8") if body is not None else None
    raw = request(PANEL + "/api/client" + path, method, payload, headers)
    return json.loads(raw.decode("utf-8"))


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def validate_jar(blob, label):
    if len(blob) < 1_000_000:
        raise RuntimeError(f"{label} is unexpectedly small ({len(blob)} bytes); refusing.")
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as jar:
            bad = jar.testzip()
            if bad:
                raise RuntimeError(f"{label} ZIP integrity failed at {bad}.")
            names = set(jar.namelist())
            if not any(n.startswith("META-INF/") for n in names):
                raise RuntimeError(f"{label} does not look like a Java archive.")
    except zipfile.BadZipFile as exc:
        raise RuntimeError(f"{label} is not a valid JAR/ZIP archive.") from exc


def paper_download():
    base = "https://fill.papermc.io/v3/projects/paper/versions/" + MC_VERSION + "/builds"
    builds = json.loads(request(base, headers={"Accept": "application/json"}).decode("utf-8"))
    if isinstance(builds, dict) and builds.get("ok") is False:
        raise RuntimeError("PaperMC API: " + str(builds.get("message", "unknown error")))
    stable = [b for b in builds if b.get("channel") == "STABLE"
              and b.get("downloads", {}).get("server:default", {}).get("url")]
    if not stable:
        raise RuntimeError(f"No STABLE Paper build exists for Minecraft {MC_VERSION}; nothing changed.")
    build = max(stable, key=lambda b: int(b["id"]))
    download = build["downloads"]["server:default"]
    filename = download.get("name") or f"paper-{MC_VERSION}-{build['id']}.jar"
    expected = download.get("checksums", {}).get("sha256")
    if not expected or len(expected) != 64:
        raise RuntimeError("PaperMC did not provide a valid SHA-256 checksum; refusing download.")
    print(f"Downloading Paper {MC_VERSION}, build {build['id']} (STABLE)...")
    jar = request(download["url"], timeout=600)
    actual = sha256(jar)
    if actual.lower() != expected.lower():
        raise RuntimeError(f"Paper JAR checksum mismatch: expected {expected}, got {actual}.")
    validate_jar(jar, "Downloaded Paper JAR")
    return filename, jar, actual


def find_server():
    data = api("?include=allocations&per_page=100")
    matches = []
    for item in data.get("data", []):
        attrs = item.get("attributes", {})
        allocations = attrs.get("relationships", {}).get("allocations", {}).get("data", [])
        if any(a.get("attributes", {}).get("port") == SERVER_PORT for a in allocations):
            matches.append(attrs)
    if len(matches) != 1:
        raise RuntimeError(
            f"Expected exactly one server with allocation port {SERVER_PORT}; found {len(matches)}. "
            "No server has been changed. Check the port and API account access."
        )
    return matches[0]


def state(server_id):
    return api(f"/servers/{server_id}/resources").get("attributes", {}).get("current_state")


def wait_offline(server_id):
    deadline = time.time() + 240
    while time.time() < deadline:
        current = state(server_id)
        if current == "offline":
            return
        time.sleep(5)
    raise RuntimeError("Server did not reach OFFLINE within 240 seconds; no JAR was replaced.")


def signed_file_url(server_id, endpoint, file_name=None):
    path = f"/servers/{server_id}/files/{endpoint}"
    if file_name is not None:
        path += "?file=" + urllib.parse.quote(file_name, safe="")
    result = api(path)
    url = result.get("attributes", {}).get("url")
    if not url or not url.startswith("https://"):
        raise RuntimeError(f"Pterodactyl did not return a valid HTTPS URL for files/{endpoint}.")
    return url


def download_server_file(server_id, file_name):
    url = signed_file_url(server_id, "download", "/" + file_name.lstrip("/"))
    return request(url, timeout=600)


def upload_server_file(server_id, file_name, content):
    url = signed_file_url(server_id, "upload")
    separator = "&" if "?" in url else "?"
    url += separator + urllib.parse.urlencode({"directory": "/"})
    boundary = uuid.uuid4().hex
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="files"; filename="{file_name}"\r\n'
        "Content-Type: application/java-archive\r\n\r\n"
    ).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")
    request(url, "POST", body, {
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    }, timeout=600)


def main():
    if not KEY:
        raise RuntimeError("Set PANEL_KEY in GitHub Actions repository secrets.")
    if TARGET_JAR != "server.jar":
        print(f"Using configured SERVER_JARFILE={TARGET_JAR!r}.")
    if not TARGET_JAR or "/" in TARGET_JAR or "\\" in TARGET_JAR:
        raise RuntimeError("SERVER_JARFILE must be a filename in the server root, not a path.")

    # Download and validate Paper BEFORE touching the server.
    filename, paper_jar, paper_hash = paper_download()
    print(f"Verified download: {filename} ({len(paper_jar):,} bytes, SHA-256 {paper_hash}).")

    server = find_server()
    server_id = server["identifier"]
    print(f"Target server: {server.get('name', server_id)} (allocation port {SERVER_PORT}).")

    # Ensure the current server.jar is readable and valid before stopping anything.
    old_jar = download_server_file(server_id, TARGET_JAR)
    validate_jar(old_jar, f"Existing {TARGET_JAR}")
    old_hash = sha256(old_jar)
    backup_name = TARGET_JAR + ".backup-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    print(f"Existing JAR verified ({len(old_jar):,} bytes, SHA-256 {old_hash}).")

    current = state(server_id)
    if current != "offline":
        print(f"Server state is {current}; sending stop signal...")
        api(f"/servers/{server_id}/power", "POST", {"signal": "stop"})
        wait_offline(server_id)

    # Keep a timestamped backup, then read it back and verify before replacing anything.
    upload_server_file(server_id, backup_name, old_jar)
    backup_check = download_server_file(server_id, backup_name)
    if sha256(backup_check) != old_hash:
        raise RuntimeError("Backup verification failed. Original server JAR was not replaced.")
    print(f"Verified backup: {backup_name}")

    try:
        upload_server_file(server_id, TARGET_JAR, paper_jar)
        installed = download_server_file(server_id, TARGET_JAR)
        if sha256(installed) != paper_hash:
            raise RuntimeError("Uploaded Paper JAR failed read-back checksum verification.")
        validate_jar(installed, "Installed Paper JAR")
    except Exception as install_error:
        print("Install verification failed; attempting automatic rollback from verified backup...")
        try:
            upload_server_file(server_id, TARGET_JAR, backup_check)
            restored = download_server_file(server_id, TARGET_JAR)
            if sha256(restored) != old_hash:
                raise RuntimeError("Rollback read-back checksum mismatch.")
            print("Rollback verified: original JAR restored.")
        except Exception as rollback_error:
            raise RuntimeError(
                f"INSTALL FAILED: {install_error}. AUTOMATIC ROLLBACK ALSO FAILED: {rollback_error}. "
                f"Keep the server OFFLINE; verified backup is {backup_name}."
            ) from rollback_error
        raise RuntimeError(f"Install failed; original JAR was restored and verified: {install_error}") from install_error

    print(f"SUCCESS: Paper {MC_VERSION} build {filename} installed as {TARGET_JAR}.")
    print(f"Original JAR backup: {backup_name} (SHA-256 {old_hash}).")
    print("Server remains OFFLINE. Review startup JAR setting, then start manually from the panel.")
    print("Do not start until you have confirmed a full world backup and plugin compatibility.")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1200]
        sys.exit(f"HTTP {exc.code}: {detail}")
    except (urllib.error.URLError, TimeoutError) as exc:
        sys.exit(f"Network error: {exc}")
    except (RuntimeError, ValueError, KeyError, TypeError) as exc:
        sys.exit(str(exc))
