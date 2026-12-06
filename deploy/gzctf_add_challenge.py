#!/usr/bin/env python3
"""
Create the ezcache challenge on a GZCTF instance through its admin API.

Usage:
    python gzctf_add_challenge.py \
        --base http://192.168.31.246 \
        --user admin --password '***' \
        --game-id 1 \
        --image ghcr.io/dez-eng/ezcache:latest

Notes
-----
* GZCTF's admin endpoints require the normal login cookie, so this script logs
  in with POST /api/account/login first.
* If the instance has "API encryption" enabled, the login body must carry an
  encrypted password; in that case the script tells you to use the web UI
  instead (the UI encrypts it for you).
* Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT_FILE = HERE / "challenge.md"

DEFAULT_CONTENT = (
    "# ezcache\n\n"
    "一个只有几十行的 PHP 缓存服务，warming 接口直接把请求参数喂给了 `unserialize()`。\n\n"
    "```php\n$cache = unserialize(base64_decode($_GET['data']));\n```\n\n"
    "缓存条目写在 `/var/www/html/cache/`，flag 在 `/flag`。\n"
)


class Api:
    def __init__(self, base: str) -> None:
        self.base = base.rstrip("/")
        self.jar = CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )

    def call(self, method: str, path: str, payload=None):
        url = f"{self.base}{path}"
        data = None
        headers = {"User-Agent": "ezcache-deploy/1.0", "Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with self.opener.open(req, timeout=30) as resp:
                raw = resp.read()
                body = json.loads(raw) if raw.strip() else None
                return resp.status, body
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            try:
                body = json.loads(raw)
            except Exception:
                body = raw.decode("utf-8", "replace")
            return exc.code, body


def login(api: Api, user: str, password: str) -> bool:
    status, body = api.call(
        "POST", "/api/account/login", {"userName": user, "password": password}
    )
    if status == 200:
        print(f"[+] logged in as {user}")
        return True

    print(f"[-] login failed: HTTP {status} {body}", file=sys.stderr)
    if status == 400:
        print(
            "    400 here usually means the instance has API encryption enabled; "
            "create the challenge in the web UI instead.",
            file=sys.stderr,
        )
    return False


def pick_game(api: Api, game_id: int | None, title: str | None) -> dict:
    status, games = api.call("GET", "/api/edit/games?count=100&skip=0")
    if status != 200 or not isinstance(games, list):
        raise SystemExit(f"cannot list games: HTTP {status} {games}")

    if game_id is not None:
        for game in games:
            if game.get("id") == game_id:
                return game
        raise SystemExit(f"game id {game_id} not found (visible ids: "
                         f"{[g.get('id') for g in games]})")

    if title:
        for game in games:
            if title.lower() in str(game.get("title", "")).lower():
                return game
        raise SystemExit(f"no game title contains {title!r}")

    raise SystemExit("pass --game-id or --game-title")


def build_payload(args) -> dict:
    content = DEFAULT_CONTENT
    if CONTENT_FILE.exists():
        content = CONTENT_FILE.read_text(encoding="utf-8")

    return {
        "title": args.title,
        "content": content,
        "category": "Web",
        "isEnabled": True,
        "hints": [
            "路径检查只比较字符串前缀，没有解析真实路径。",
            "过滤只执行了一次。",
        ],
        "flagTemplate": args.flag_template,
        "containerImage": args.image,
        "exposePort": 80,
        "memoryLimit": 128,
        "cpuCount": 5,          # 0.1 CPU units -> 0.5 CPU
        "storageLimit": 64,
        "originalScore": 300,
        "minScoreRate": 0.25,
        "difficulty": 2.0,
        "submissionLimit": 0,
        "networkMode": "Open",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="add ezcache to GZCTF")
    ap.add_argument("--base", required=True, help="e.g. http://192.168.31.246")
    ap.add_argument("--user", required=True)
    ap.add_argument("--password", required=True)
    ap.add_argument("--game-id", type=int)
    ap.add_argument("--game-title")
    ap.add_argument("--title", default="ezcache")
    ap.add_argument("--image", default="ghcr.io/dez-eng/ezcache:latest")
    ap.add_argument("--flag-template", default="flag{[TEAM_HASH]}")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = build_payload(args)
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    api = Api(args.base)
    if not login(api, args.user, args.password):
        return 1

    game = pick_game(api, args.game_id, args.game_title)
    gid = game["id"]
    print(f"[+] game: #{gid} {game.get('title')}")

    status, created = api.call(
        "POST",
        f"/api/edit/games/{gid}/challenges",
        {"title": args.title, "type": "DynamicContainer", "category": "Web"},
    )
    if status != 200:
        raise SystemExit(f"create challenge failed: HTTP {status} {created}")

    cid = created.get("id")
    print(f"[+] challenge created: id={cid} (DynamicContainer)")

    status, updated = api.call(
        "PUT", f"/api/edit/games/{gid}/challenges/{cid}", payload
    )
    if status != 200:
        raise SystemExit(f"update challenge failed: HTTP {status} {updated}")

    print("[+] challenge updated:")
    print(json.dumps(updated, ensure_ascii=False, indent=2)[:1500])
    print(
        f"\nOpen {args.base}/admin/games/{gid}/challenges/{cid} to review,\n"
        "then start a test container and confirm `cat /flag` shows the test flag."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())