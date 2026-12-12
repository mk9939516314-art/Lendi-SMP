import os, socket, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
for h,p in (("paid34.skilloraclouds.com",2022),("paid34.skilloraclouds.com",25589),("panel.skilloraclouds.com",443)):
    s=socket.socket(); s.settimeout(8)
    try: s.connect((h,p)); print("PORT",h,p,"OPEN")
    except Exception as e: print("PORT",h,p,"CLOSED",e)
    s.close()
try: print("API STATE", M.state())
except Exception as e: print("API ERR", str(e)[:200])
