#!/usr/bin/env python3
"""Log in to GZCTF, then create-or-update the EzCache challenge.

Default target: game 1, challenge 13 (the placeholder already wired to the image).
`--create` creates a fresh DynamicContainer challenge instead of updating one.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Api:
    def __init__(self, base: str) -> None:
        self.base = base.rstrip("/")
        self.jar = CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )

    def call(self, method: str, path: str, payload=None):
        data = None
        headers = {"User-Agent": "ezcache-deploy/1.0", "Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json; charset=utf-8"
        req = urllib.request.Request(
            f"{self.base}{path}", data=data, headers=headers, method=method
        )
        try:
            with self.opener.open(req, timeout=60) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw.strip() else None)
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            try:
                return exc.code, json.loads(raw)
            except Exception:
                return exc.code, raw.decode("utf-8", "replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://192.168.31.246")
    ap.add_argument("--user", default="dez")
    ap.add_argument("--password", required=True)
    ap.add_argument("--game-id", type=int, default=1)
    ap.add_argument("--challenge-id", type=int, default=13)
    ap.add_argument("--create", action="store_true")
    ap.add_argument("--payload", default=str(HERE / "put13.json"))
    args = ap.parse_args()

    api = Api(args.base)
    status, body = api.call(
        "POST", "/api/account/login",
        {"userName": args.user, "password": args.password},
    )
    if status != 200:
        print(f"login failed: HTTP {status} {body}", file=sys.stderr)
        return 1
    print(f"[+] logged in as {args.user}")

    payload = json.loads(Path(args.payload).read_text(encoding="utf-8-sig"))

    if args.create:
        status, created = api.call(
            "POST", f"/api/edit/games/{args.game_id}/challenges",
            {"title": payload["title"], "type": "DynamicContainer",
             "category": payload["category"]},
        )
        if status != 200:
            print(f"create failed: HTTP {status} {created}", file=sys.stderr)
            return 1
        args.challenge_id = created["id"]
        print(f"[+] created challenge id={args.challenge_id}")

    path = f"/api/edit/games/{args.game_id}/challenges/{args.challenge_id}"
    status, updated = api.call("PUT", path, payload)
    print(f"[+] PUT {path} -> HTTP {status}")
    print(json.dumps(updated, ensure_ascii=False, indent=2)[:2000])

    status, detail = api.call("GET", path)
    print(f"\n[+] GET -> HTTP {status}")
    print(json.dumps(detail, ensure_ascii=False, indent=2)[:2000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())