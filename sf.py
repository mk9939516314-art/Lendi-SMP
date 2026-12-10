import os, io, re, time, paramiko
HOST, PORT, USER = "paid34.skilloraclouds.com", 2022, "redshotog.a8cf0a4a"
def load_key():
    raw = os.environ.get("SFTP_KEY", "")
    m = re.search(r"-----BEGIN ([A-Z ]+)-----(.*?)-----END \\1-----", raw.replace("\\n", "\n"), re.S)
    if m: kind, body = m.group(1), re.sub(r"\\s+", "", m.group(2))
    elif raw.strip().startswith("b3BlbnNzaC1rZXk"): kind, body = "OPENSSH PRIVATE KEY", re.sub(r"\\s+", "", raw)
    else: raise SystemExit("SFTP_KEY secret format unrecognized")
    pem = f"-----BEGIN {kind}-----\n" + "\n".join(body[i:i+70] for i in range(0, len(body), 70)) + f"\n-----END {kind}-----\n"
    errors=[]
    for cls in (paramiko.Ed25519Key, paramiko.RSAKey, paramiko.ECDSAKey):
        try: return cls.from_private_key(io.StringIO(pem))
        except Exception as e: errors.append(type(e).__name__)
    raise SystemExit("Private key could not be parsed; format/passphrase issue: " + ",".join(errors))
def connect():
    last=None
    for attempt in range(1,5):
        t=None
        try:
            t=paramiko.Transport((HOST, PORT))
            t.banner_timeout=45
            t.auth_timeout=90
            t.channel_timeout=45
            t.connect(username=USER, pkey=load_key())
            print("SFTP_AUTH_OK attempt", attempt, flush=True)
            return paramiko.SFTPClient.from_transport(t)
        except Exception as e:
            last=e
            print("SFTP_CONNECT_RETRY", attempt, type(e).__name__, str(e)[:140], flush=True)
            if t:
                try: t.close()
                except Exception: pass
            if attempt < 4: time.sleep(5*attempt)
    raise last
