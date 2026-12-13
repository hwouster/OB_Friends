#!/usr/bin/env python3
"""Call AnkiConnect from WSL.

WSL cannot reach the Windows loopback reliably, and PowerShell's
Invoke-RestMethod mangles the response.  This shells out to python.exe on
the Windows side, which talks to 127.0.0.1:8765 directly.

usage: python3 anki_call.py <action> [json-params]
"""
import json, subprocess, sys, os

# Run through cmd.exe: WSL subprocess cannot exec a Windows .exe by its
# Windows path directly, but cmd.exe can.
PY_EXE = r"C:\Users\23547\AppData\Local\AnkiProgramFiles\python\cpython-3.13.5-windows-x86_64-none\python.exe"
TMP_WIN = r"C:\Users\23547\AppData\Local\Temp\_anki_call.py"

action = sys.argv[1]
params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}

# This AnkiConnect build expects the arguments nested under "params"
# (web.py handler: `params = request.get('params', {})` -> `methodInst(**params)`).
# Newer builds take them at the top level.  Send BOTH shapes so it works
# either way.
payload = {"action": action, "version": 6}
payload.update(params)
payload["params"] = dict(params)
win_script = (
    "import json,urllib.request,sys\n"
    "p=json.dumps(" + repr(payload) + ").encode()\n"
    "r=urllib.request.Request('http://127.0.0.1:8765',data=p,"
    "headers={'Content-Type':'application/json'})\n"
    "sys.stdout.write(urllib.request.urlopen(r,timeout=60).read().decode())\n"
)

# write the script to a temp file on the Windows side (avoid quoting hell)
tmp = os.path.join("/mnt/c/Users/23547/AppData/Local/Temp", "_anki_call.py")
with open(tmp, "w", encoding="utf-8") as f:
    f.write(win_script)

r = subprocess.run(["cmd.exe", "/c", PY_EXE, TMP_WIN],
                   capture_output=True, timeout=120)
# Windows console output is CP950/GBK, not UTF-8
out = (r.stdout or b"").decode("utf-8", "replace").strip()
err = (r.stderr or b"").decode("utf-8", "replace").strip()
if err:
    print("STDERR:", err[:500], file=sys.stderr)
if not out:
    print("EMPTY RESPONSE", file=sys.stderr)
    sys.exit(2)
try:
    d = json.loads(out)
except Exception:
    print("NON-JSON:", out[:500], file=sys.stderr)
    sys.exit(3)
if d.get("error"):
    print("ERROR:", d["error"], file=sys.stderr)
    sys.exit(4)
res = d.get("result")
if isinstance(res, list) and len(res) > 40:
    # print only the count when the list is long, so stdout stays valid JSON
    print(json.dumps({"count": len(res)}))
else:
    print(json.dumps(res, ensure_ascii=False, indent=1))
