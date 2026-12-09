import os, io, paramiko
HOST, PORT, USER = "paid34.skilloraclouds.com", 2022, "redshotog.a8cf0a4a"
def connect():
    key = os.environ["SFTP_KEY"].strip().replace("\\n", "\n") + "\n"
    k = paramiko.Ed25519Key.from_private_key(io.StringIO(key))
    t = paramiko.Transport((HOST, PORT)); t.banner_timeout = 60
    t.connect(username=USER, pkey=k)
    return paramiko.SFTPClient.from_transport(t)
