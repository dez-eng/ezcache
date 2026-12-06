#!/bin/sh
# GZCTF injects the per-team dynamic flag as $GZCTF_FLAG.
# Local runs may use $FLAG instead.
set -eu

FLAG_VALUE="${GZCTF_FLAG:-${FLAG:-}}"

if [ -n "$FLAG_VALUE" ]; then
    printf '%s\n' "$FLAG_VALUE" > /flag
    chmod 0444 /flag
fi

mkdir -p /var/www/html/cache
chown -R www-data:www-data /var/www/html/cache

exec "$@"