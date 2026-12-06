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
5. The written `.php` file lands in the Apache docroot → command execution →
   `cat /flag`.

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
docker tag ezcache:latest ghcr.io/<owner>/ezcache:latest
docker push ghcr.io/<owner>/ezcache:latest
```

`.github/workflows/docker.yml` does this automatically on every push to `main`
and on tags, publishing `ghcr.io/<owner>/ezcache:latest`. The workflow needs
`packages: write` (already set) and the repository must allow Actions to push
to GHCR; the resulting package can stay private if GZCTF is given a registry
credential, or be made public.

## GZCTF configuration

Admin → Games → *your game* → Challenges → **Add**:

| Field | Value |
| --- | --- |
| Title | `ezcache` |
| Category | `Web` |
| Type | **Container** (dynamic flag) |
| Image | `ghcr.io/<owner>/ezcache:latest` |
| Exposed port | `80` |
| CPU / Memory | `0.5` / `128 MiB` |
| Flag | leave empty — a dynamic flag is generated per team |
| Attachments | optional: this source tree as a zip |

For a dynamic flag GZCTF generates one flag per team from the game's flag
template (e.g. `flag{[GUID]}`) and passes it to the container as the
`GZCTF_FLAG` environment variable. Our `docker-entrypoint.sh` writes it to
`/flag` with mode `0444`, so `www-data` can read it after RCE but the web app
cannot serve it directly.

Checklist:

- [ ] image is pullable from the GZCTF host (`docker pull ghcr.io/<owner>/ezcache:latest`)
- [ ] challenge type is container / dynamic flag, not static attachment
- [ ] exposed port is `80`
- [ ] after starting an instance: `docker exec <ctr> sh -c 'cat /flag'` shows the team flag
- [ ] `curl http://<instance>/` returns the ezcache page

## Layout

```
src/index.php          front end + unserialize sink
src/lib/Cache.php      the gadget (__destruct -> file_put_contents)
src/static/style.css   UI
Dockerfile             php:8.1-apache
docker-entrypoint.sh   GZCTF_FLAG -> /flag
exploit/solve.py       reference exploit (stdlib only)
WRITEUP.md             solution + audit notes
```