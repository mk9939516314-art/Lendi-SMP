#!/usr/bin/env python3
"""Install latest official STABLE Paper 26.3 using the same Pterodactyl API flow as mcsetup.py."""
import hashlib, io, json, os, sys, time, uuid, zipfile
import urllib.request, urllib.parse, urllib.error
from datetime import datetime, timezone

PANEL = "https://panel.skilloraclouds.com"
PORT = 25589
MC = "26.3"
HOST = "paid34.skilloraclouds.com"
UA = "redshot-mcsetup/1.0"
KEY = os.environ.get("PANEL_KEY", "").strip()
TARGET_JAR = os.environ.get("SERVER_JARFILE", "server.jar").strip()
SID = ""

def http(url, method="GET", data=None, headers=None, timeout=300):
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def api(path, method="GET", body=None, raw=None):
    h = {"Authorization": "Bearer " + KEY, "Accept": "application/json",
         "Content-Type": "text/plain" if raw is not None else "application/json"}
    data = raw.encode() if raw is not None else (json.dumps(body).encode() if body is not None else None)
    for attempt in range(6):
        try:
            return http(PANEL + "/api/client" + path, method, data, h)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            print(f"Panel rate limit (429), retry {attempt + 1}/5 in 20 sec...", flush=True)
            time.sleep(20)

def s(path):
    return f"/servers/{SID}{path}"

def q(path):
    return urllib.parse.quote(path, safe="")

def state():
    return json.loads(api(s("/resources")))["attributes"]["current_state"]

def wait(want, secs=600):
    end = time.time() + secs
    while time.time() < end:
        current = state()
        print(f"Panel server state: {current}", flush=True)
        if current == want:
            return
        time.sleep(5)
    raise RuntimeError(f"Server '{want}' nahi hua. Panel console/logs check karo.")

def power(signal):
    print(f"Panel power signal: {signal}", flush=True)
    api(s("/power"), "POST", {"signal": signal})

def cmd(command):
    print("  > " + command, flush=True)
    api(s("/command"), "POST", {"command": command})
    time.sleep(2)

def upload(folder, name, blob):
    url = json.loads(api(s("/files/upload")))["attributes"]["url"]
    boundary = uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="{name}"\r\n'
            "Content-Type: application/java-archive\r\n\r\n").encode() + blob + f"\r\n--{boundary}--\r\n".encode()
    http(url + "&directory=" + q(folder), "POST", body,
         {"Content-Type": "multipart/form-data; boundary=" + boundary}, timeout=600)

def download_file(name):
    result = json.loads(api(s("/files/download?file=" + q("/" + name))))
    url = result["attributes"]["url"]
    return http(url, timeout=600)

def checksum(blob):
    return hashlib.sha256(blob).hexdigest()

def validate_jar(blob, label):
    if len(blob) < 1_000_000:
        raise RuntimeError(f"{label} bahut chhoti hai ({len(blob)} bytes), isliye reject ki.")
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as jar:
            bad = jar.testzip()
            if bad:
                raise RuntimeError(f"{label} ZIP integrity failed: {bad}")
            if not any(n.startswith("META-INF/") for n in jar.namelist()):
                raise RuntimeError(f"{label} valid Java JAR nahi lagti.")
    except zipfile.BadZipFile as e:
        raise RuntimeError(f"{label} valid JAR/ZIP nahi hai.") from e

def official_paper():
    url = f"https://fill.papermc.io/v3/projects/paper/versions/{MC}/builds"
    builds = json.loads(http(url, headers={"Accept": "application/json"}).decode())
    if not isinstance(builds, list):
        raise RuntimeError(f"PaperMC API unexpected response: {builds!r}")
    stable = [b for b in builds if b.get("channel") == "STABLE"
              and b.get("downloads", {}).get("server:default", {}).get("url")]
    if not stable:
        raise RuntimeError(f"Minecraft {MC} ke liye official STABLE Paper build nahi mila.")
    build = max(stable, key=lambda b: int(b["id"]))
    info = build["downloads"]["server:default"]
    expected = info.get("checksums", {}).get("sha256")
    if not expected or len(expected) != 64:
        raise RuntimeError("PaperMC SHA-256 checksum nahi de raha; download reject ki.")
    filename = info.get("name") or f"paper-{MC}-{build['id']}.jar"
    print(f"Official PaperMC: Paper {MC}, STABLE build {build['id']}", flush=True)
    jar = http(info["url"], timeout=600)
    actual = checksum(jar)
    if actual.lower() != expected.lower():
        raise RuntimeError(f"SHA-256 mismatch: expected {expected}, got {actual}")
    validate_jar(jar, "Downloaded Paper JAR")
    print(f"Download verified: {filename}, {len(jar):,} bytes, SHA-256 {actual}", flush=True)
    return filename, jar, actual, build["id"]

def main():
    global SID
    if not KEY:
        raise RuntimeError("GitHub repository secret PANEL_KEY missing hai.")
    if not TARGET_JAR or "/" in TARGET_JAR or "\\" in TARGET_JAR:
        raise RuntimeError("SERVER_JARFILE sirf root filename hona chahiye.")
    print(f"=== Lendi SMP: Official Paper {MC} installer ===", flush=True)
    print("Step 1/6: PaperMC se latest stable build download aur verify...", flush=True)
    filename, paper, paper_hash, build_id = official_paper()

    print(f"Step 2/6: Panel me port {PORT} wala server dhoondh rahe hain...", flush=True)
    servers = [x["attributes"] for x in json.loads(api(""))["data"]]
    matches = [x for x in servers if any(
        a["attributes"]["port"] == PORT
        for a in x["relationships"]["allocations"]["data"])]
    if len(matches) != 1:
        raise RuntimeError(f"Port {PORT} ka exactly ek server chahiye; mila {len(matches)}. Kuch change nahi hua.")
    server = matches[0]
    SID = server["identifier"]
    print(f"Server mil gaya: {server['name']} ({SID})", flush=True)

    print(f"Step 3/6: Existing {TARGET_JAR} ka backup banane se pehle read/validate...", flush=True)
    old = download_file(TARGET_JAR)
    validate_jar(old, "Existing server JAR")
    old_hash = checksum(old)
    backup = TARGET_JAR + ".backup-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    print(f"Existing JAR verified: {len(old):,} bytes, SHA-256 {old_hash}", flush=True)

    current = state()
    if current != "offline":
        if current == "running":
            try:
                cmd("say [Lendi SMP] Paper 26.3 upgrade shuru ho raha hai; server restart hoga.")
            except Exception as e:
                print(f"Console notice nahi bhej paye: {e}", flush=True)
        power("stop")
        wait("offline", 300)

    print("Step 4/6: Original JAR ka backup upload + read-back verification...", flush=True)
    upload("/", backup, old)
    backup_check = download_file(backup)
    if checksum(backup_check) != old_hash:
        raise RuntimeError("Backup verification fail. Original server JAR ko replace nahi kiya.")
    print(f"Backup safe aur verified: {backup}", flush=True)

    print("Step 5/6: Official Paper JAR upload...", flush=True)
    try:
        upload("/", TARGET_JAR, paper)
        installed = download_file(TARGET_JAR)
        if checksum(installed) != paper_hash:
            raise RuntimeError("Uploaded JAR ka read-back SHA-256 match nahi hua.")
        validate_jar(installed, "Installed Paper JAR")
    except Exception as install_error:
        print("Install verify fail. Verified backup se rollback try kar rahe hain...", flush=True)
        try:
            upload("/", TARGET_JAR, backup_check)
            restored = download_file(TARGET_JAR)
            if checksum(restored) != old_hash:
                raise RuntimeError("Rollback checksum mismatch.")
            print("ROLLBACK VERIFIED: original JAR restore ho gayi.", flush=True)
        except Exception as rollback_error:
            raise RuntimeError(f"INSTALL AUR ROLLBACK DONO FAIL. Server OFFLINE rakho. Backup: {backup}. Error: {rollback_error}") from rollback_error
        raise RuntimeError(f"Install fail hui; original JAR restore kar di: {install_error}") from install_error

    print(f"SUCCESS: Paper {MC} build {build_id} installed as {TARGET_JAR}.", flush=True)
    print(f"Original JAR backup: {backup}", flush=True)
    print("Step 6/6: Server ko start kar rahe hain, taaki startup result panel console me aaye...", flush=True)
    power("start")
    wait("running", 600)
    time.sleep(10)
    try:
        cmd("say [Lendi SMP] Official Paper 26.3 installation complete.")
    except Exception as e:
        print(f"Server running hai, lekin console confirmation command nahi bhej paye: {e}", flush=True)
    print("INSTALLATION COMPLETE. Panel console me Paper startup/version logs verify karo.", flush=True)
    print("Note: Java 25+ hona chahiye aur plugins ko 26.3 support karna hoga.", flush=True)

if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:1200]
        sys.exit(f"Panel/Paper HTTP {e.code}: {detail}")
    except (urllib.error.URLError, TimeoutError) as e:
        sys.exit(f"Network error: {e}")
    except (RuntimeError, ValueError, KeyError, TypeError) as e:
        sys.exit(str(e))
