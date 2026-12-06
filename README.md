# ezcache

A tiny PHP cache service used as an **easy PHP code audit** challenge.
Flag lives in `/flag`; the app never reads it directly.

- **Category**: Web
- **Difficulty**: Easy
- **Flag**: dynamic, injected by GZCTF as `GZCTF_FLAG` (written to `/flag` by the entrypoint)
- **Port**: 80

## What players get

Just the URL (and, if you want, this source tree as an attachment).
The page says the backend speaks PHP serialization and that entries are stored
under `/var/www/html/cache/`.

## Intended chain

1. `index.php` does `unserialize(base64_decode($_GET['data']))` with no class
   allow-list.
2. `Cache::__destruct()` writes `$this->data` to `$this->file`.
3. The "destination must start with the cache dir" check can be walked out of
   with `../`.
4. The single-pass `preg_replace('/<\?php/i', '', $data, 1)` can be bypassed by
   nesting the tag (`<?php<?php ...`).
5. The written `.php` file lands in the Apache docroot 鈫?command execution 鈫?   `cat /flag`.

Full walkthrough: [WRITEUP.md](WRITEUP.md). Reference solver: [exploit/solve.py](exploit/solve.py).

## Run locally

```bash
docker compose up --build
python3 exploit/solve.py --url http://127.0.0.1:8080
```

Expected: the solver prints the contents of `/flag`
(`flag{local_test_only}` with the bundled compose file).

## Build / publish the image

```bash
docker build -t ezcache:latest .
docker tag ezcache:latest ghcr.io/dez-eng/ezcache:latest
docker push ghcr.io/dez-eng/ezcache:latest
```

`.github/workflows/docker.yml` does this automatically on every push to `main`
and on tags, publishing `ghcr.io/dez-eng/ezcache:latest`. The workflow needs
`packages: write` (already set) and the repository must allow Actions to push
to GHCR; the resulting package can stay private if GZCTF is given a registry
credential, or be made public.

## GZCTF configuration

Admin 鈫?Games 鈫?*your game* 鈫?Challenges 鈫?**Add**:

| Field | Value |
| --- | --- |
| Title | `ezcache` |
| Category | `Web` |
| Type | **DynamicContainer** (per-team container + dynamic flag) |
| Image | `ghcr.io/dez-eng/ezcache:latest` |
| Exposed port | `80` |
| CPU / Memory | `5` (0.5 core) / `128` MB |
| Flag Template | `flag{[TEAM_HASH]}` |
| Content | `deploy/challenge.md` |
| Hints | see `deploy/README.md` |

GZCTF generates one flag per team from the challenge's flag template
(`[TEAM_HASH]` 鈫?deterministic 12-hex-char team hash) and passes it to the
container as the `GZCTF_FLAG` environment variable.
`docker-entrypoint.sh` writes it to `/flag` with mode `0444`, so `www-data` can
read it after RCE but the web app cannot serve it directly.

Checklist:

- [ ] image is pullable from the GZCTF host (`docker pull ghcr.io/dez-eng/ezcache:latest`)
- [ ] challenge type is `DynamicContainer`, not a static attachment
- [ ] exposed port is `80`
- [ ] after starting an instance: `docker exec <ctr> cat /flag` shows the team flag
- [ ] `python exploit/solve.py --url http://<instance>` prints that flag

Step-by-step (UI and API script): [deploy/README.md](deploy/README.md).

## Layout

```
src/index.php          front end + unserialize sink
src/lib/Cache.php      the gadget (__destruct -> file_put_contents)
src/static/style.css   UI
Dockerfile             php:8.1-apache
docker-entrypoint.sh   GZCTF_FLAG -> /flag
exploit/solve.py       reference exploit (stdlib only)
deploy/                GZCTF deployment guide, challenge text, API script
WRITEUP.md             solution + audit notes
```

## Links

- Repo: <https://github.com/dez-eng/ezcache>
- Image: `ghcr.io/dez-eng/ezcache:latest`
- GZCTF: <http://192.168.31.246/admin/games>