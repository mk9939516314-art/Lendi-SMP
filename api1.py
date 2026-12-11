import os, mcsetup as M
M.KEY = os.environ["PANEL_KEY"].strip(); M.SID = "a8cf0a4a"
try: print("STATE", M.state())
except Exception as e: print("APIFAIL", str(e)[:200])
