import os, re, time, urllib.request, sf, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"; c = sf.connect()
def rd(p):
    with c.open(p) as f: return f.read().decode("utf8","replace")
url="https://hangar.papermc.io/api/v1/projects/ScreamingBedWars/versions/0.2.45/PAPER/download"
data=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=90).read()
print("downloaded",len(data),data[:2])
assert data[:2]==b"PK" and len(data)>500000
M.power("stop"); t=time.time()
while time.time()-t<150 and M.state()!="offline": time.sleep(4)
if M.state()!="offline": M.power("kill"); time.sleep(10)
with c.open("/plugins/BedWars.jar") as f: old=f.read()
with c.open("/plugins/BedWars.jar.bak-0.2.44","wb") as f: f.write(old)
with c.open("/plugins/BedWars.jar","wb") as f: f.write(data)
print("OK jar replaced")
M.power("start"); t=time.time()
while time.time()-t<420:
    time.sleep(8)
    try:
        if "Done (" in rd("/logs/latest.log") and M.state()=="running": break
    except Exception: pass
time.sleep(8)
for l in rd("/logs/latest.log").splitlines():
    if re.search(r"BedWars|\[BW\]|ERROR|Exception|Done \(",l) and "Via" not in l: print(l[:200])
