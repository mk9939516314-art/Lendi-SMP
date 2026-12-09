import os, io, re, paramiko
HOST, PORT, USER = "paid34.skilloraclouds.com", 2022, "redshotog.a8cf0a4a"
def load_key():
    raw = os.environ.get("SFTP_KEY", "")
    print("secret length:", len(raw), "| has BEGIN:", "BEGIN" in raw, "| lines:", len(raw.strip().splitlines()))
    m = re.search(r"-----BEGIN ([A-Z ]+)-----(.*?)-----END \1-----", raw.replace("\\n", "\n"), re.S)
    if m: kind, body = m.group(1), re.sub(r"\s+", "", m.group(2))
    elif raw.strip().startswith("b3BlbnNzaC1rZXk"): kind, body = "OPENSSH PRIVATE KEY", re.sub(r"\s+", "", raw)
    else: raise SystemExit("SFTP_KEY secret me private key nahi mili")
    pem = f"-----BEGIN {kind}-----\n" + "\n".join(body[i:i+70] for i in range(0, len(body), 70)) + f"\n-----END {kind}-----\n"
    for cls in (paramiko.Ed25519Key, paramiko.RSAKey, paramiko.ECDSAKey):
        try: return cls.from_private_key(io.StringIO(pem))
        except Exception: pass
    raise SystemExit("Key padh nahi payi (format galat ya passphrase lagi hai)")
def connect():
    t = paramiko.Transport((HOST, PORT)); t.banner_timeout = 60
    t.connect(username=USER, pkey=load_key())
    return paramiko.SFTPClient.from_transport(t)
