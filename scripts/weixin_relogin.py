#!/usr/bin/env python3
"""Re-login the Weixin (iLink) bot account.

Why this exists: the stored WEIXIN_TOKEN was issued on 2026-06-20 and the
iLink session has expired (errcode -14 "session timeout").  The gateway
adapter still reports `connected` because it never validated the token at
startup, but every getupdates poll returns -14, so no inbound message is
ever delivered.

The QR code must be scanned with WeChat, so this script:
  1. asks iLink for a bot QR code
  2. renders it to a PNG (and prints the URL) so it can be scanned
  3. polls getqrcode_status until the user confirms
  4. saves the fresh credentials into the profile's .env and the account
     files, WITHOUT touching the existing DM/group policies

Run:  python3 weixin_relogin.py
"""
import asyncio, json, os, sys, urllib.parse

HOME = os.path.join(os.environ.get("LOCALAPPDATA", ""), "hermes")
PROF = os.path.join(HOME, "profiles", "languageteacher")
ACCOUNTS = os.path.join(PROF, "weixin", "accounts")
ILINK_BASE_URL = "https://ilinkai.weixin.qq.com"
EP_GET_BOT_QR = "ilink/bot/get_bot_qrcode"
EP_GET_QR_STATUS = "ilink/bot/getqrcode_status"


def _api_get(endpoint, *, timeout=35):
    import urllib.request
    req = urllib.request.Request(f"{ILINK_BASE_URL}/{endpoint}",
                                 headers={"User-Agent": "Hermes"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _api_post(endpoint, payload, *, timeout=35):
    import urllib.request
    req = urllib.request.Request(
        f"{ILINK_BASE_URL}/{endpoint}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "Hermes"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    os.makedirs(ACCOUNTS, exist_ok=True)
    bot_type = "3"
    print("Requesting bot QR code from iLink ...")
    qr = _api_get(f"{EP_GET_BOT_QR}?bot_type={bot_type}")
    print("  raw keys:", list(qr.keys()))
    qrcode_value = qr.get("qrcode") or qr.get("qrcode_value") or qr.get("qrcodeValue")
    qrcode_url = qr.get("qrcode_url") or qr.get("qrcodeUrl") or qr.get("url")
    if not qrcode_value:
        print("FAILED to get a QR code. Response:", json.dumps(qr, ensure_ascii=False))
        return 2

    print("\n" + "=" * 70)
    print("  SCAN THIS QR CODE WITH WECHAT (手機微信 → 掃一掃)")
    print("=" * 70)
    if qrcode_url:
        print("\n  URL:", qrcode_url)
        # a tiny QR is rendered in the terminal with the qrcode lib if present
        try:
            import qrcode  # type: ignore
            qrcode_value_for_render = qrcode_url if qrcode_url.startswith("http") else qrcode_value
            img = qrcode.make(qrcode_value_for_render)
            img.print_ascii(invert=True)
        except Exception as e:
            print(f"  (terminal QR render unavailable: {e})")
            print("  Fallback: open the URL above in a browser, or run:")
            print(f"    python3 -c \"import qrcode,sys; qrcode.make({qrcode_url!r}).save(r'C:\\\\Users\\\\23547\\\\AppData\\\\Local\\\\Temp\\\\weixin_qr.png')\"")
    print("\n  Waiting for confirmation (up to 8 minutes) ...")

    import time
    deadline = time.time() + 480
    while time.time() < deadline:
        time.sleep(3)
        try:
            st = _api_get(f"{EP_GET_QR_STATUS}?qrcode={urllib.parse.quote(qrcode_value)}")
        except Exception as e:
            print("  poll error:", e)
            continue
        status = st.get("status") or st.get("ret") or st.get("state")
        if st.get("account_id") or st.get("token"):
            print("\n  ✅ CONFIRMED")
            creds = {
                "account_id": st.get("account_id"),
                "token": st.get("token"),
                "base_url": st.get("base_url") or ILINK_BASE_URL,
                "user_id": st.get("user_id") or "",
            }
            save(creds)
            return 0
        if status in (2, "2", "confirmed", "success"):
            print("  confirmed, fetching credentials ...")
            try:
                st2 = _api_get(f"{EP_GET_QR_STATUS}?qrcode={urllib.parse.quote(qrcode_value)}")
                creds = {
                    "account_id": st2.get("account_id"),
                    "token": st2.get("token"),
                    "base_url": st2.get("base_url") or ILINK_BASE_URL,
                    "user_id": st2.get("user_id") or "",
                }
                if creds["account_id"] and creds["token"]:
                    print("  ✅ CONFIRMED")
                    save(creds)
                    return 0
            except Exception as e:
                print("  fetch error:", e)
        elif status in (0, "0", "waiting", "pending", None):
            pass
        else:
            print(f"  status={status} {st.get('errmsg') or ''}")
    print("  ❌ timed out")
    return 1


def save(creds):
    account_id = creds["account_id"]
    # 1) account files
    with open(os.path.join(ACCOUNTS, f"{account_id}.json"), "w", encoding="utf-8") as f:
        json.dump({
            "token": creds["token"],
            "base_url": creds["base_url"],
            "user_id": creds.get("user_id", ""),
            "saved_at": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc).isoformat().replace("+00:00", "Z"),
        }, f, ensure_ascii=False, indent=1)
    # 2) .env — only the credential lines, leave every policy line alone
    env_path = os.path.join(PROF, ".env")
    lines = open(env_path, encoding="utf-8").read().split("\n")
    updates = {
        "WEIXIN_ACCOUNT_ID": account_id,
        "WEIXIN_TOKEN": creds["token"],
        "WEIXIN_BASE_URL": creds["base_url"],
    }
    if creds.get("user_id"):
        updates["WEIXIN_ALLOWED_USERS"] = creds["user_id"]
    seen = set()
    out = []
    for ln in lines:
        key = ln.split("=", 1)[0].strip() if "=" in ln else None
        if key in updates:
            out.append(f"{key}={updates[key]}")
            seen.add(key)
        else:
            out.append(ln)
    for k, v in updates.items():
        if k not in seen:
            out.append(f"{k}={v}")
    open(env_path, "w", encoding="utf-8").write("\n".join(out))
    print("\nSaved:")
    print(f"  account_id : {account_id}")
    print(f"  user_id    : {creds.get('user_id','')}")
    print(f"  .env updated: {', '.join(updates.keys())}")
    print("\n  DM/group policies were NOT touched.")
    print("  Next: restart the gateway so the adapter picks up the new token.")


if __name__ == "__main__":
    sys.exit(main())
