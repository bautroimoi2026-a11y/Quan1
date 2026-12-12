#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lay phien dang nhap (cookie vl_phien) cua tai khoan tu file JSON cong khai.
Chay:  python lay-phien.py
Dung:  python lay-phien.py <ten_tai_khoan>     (mac dinh: gameok123)
"""
import json
import sys
import time
import urllib.request
import urllib.error

BASE = "https://jxtuoitho.fun"
ACC = sys.argv[1] if len(sys.argv) > 1 else "gameok123"
ACC_URL = f"{BASE}/du-lieu/tai-khoan/{ACC}.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
INTERVAL = 20      # giay giua 2 lan kiem tra
MAX_TRIES = 0      # 0 = chay mai


def get(url, cookie=None):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    })
    if cookie:
        req.add_header("Cookie", cookie)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read()


def fetch_phien():
    st, body = get(ACC_URL)
    data = json.loads(body.decode("utf-8", "replace"))
    phien = data.get("phien") or ""
    if isinstance(phien, dict):
        phien = phien.get("id") or phien.get("value") or ""
    phien = str(phien).strip()
    if phien.lower() in ("", "null", "none", "undefined", "0", "false"):
        phien = ""
    return data, phien


def check(phien):
    cookie = f"vl_phien={ACC}.{phien}"
    try:
        st, body = get(BASE + "/admin-cpanel.html", cookie=cookie)
        return st, body.decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""


def main():
    print(f"[*] Dang theo doi: {ACC_URL}")
    print(f"[*] Tai khoan: {ACC}   |   moi {INTERVAL}s kiem tra 1 lan\n")
    n = 0
    while True:
        n += 1
        try:
            data, phien = fetch_phien()
        except Exception as e:
            print(f"[{n}] loi doc file: {e}")
            phien = ""

        if phien:
            print(f"\n[+] PHIEN = {phien}")
            print(f"[+] Cookie: vl_phien={ACC}.{phien}")
            st, txt = check(phien)
            print(f"[+] GET /admin-cpanel.html -> {st} ({len(txt)} bytes)")
            with open("phien.txt", "w", encoding="utf-8") as f:
                f.write(f"vl_phien={ACC}.{phien}\n")
            print("[+] Da luu vao phien.txt")
            if st == 200:
                print("[+] Mo https://jxtuoitho.fun/admin-cpanel.html")
                print("    DevTools > Application > Cookies > https://jxtuoitho.fun")
                print(f"    Them: Name = vl_phien   Value = {ACC}.{phien}   Path = /")
            return

        print(time.strftime("[%H:%M:%S]") +
              f" phien trong (admin co the dang offline) - thu lai sau {INTERVAL}s",
              flush=True)

        if MAX_TRIES and n >= MAX_TRIES:
            print("[-] Het so lan thu.")
            return
        time.sleep(INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Dung lai.")
