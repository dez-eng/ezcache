# Base image is overridable so the image can be built behind a registry mirror:
#   docker build --build-arg BASE=docker.m.daocloud.io/library/php:8.1-apache .
ARG BASE=php:8.1-apache
FROM ${BASE}

LABEL org.opencontainers.image.title="ezcache" \
      org.opencontainers.image.description="CTF: simple PHP code audit (unserialize gadget -> file write -> RCE)" \
      org.opencontainers.image.source="https://github.com/dez-eng/ezcache"

# Keep the surface small: no banner, no stack traces.
RUN { \
        echo 'expose_php = Off'; \
        echo 'display_errors = Off'; \
        echo 'log_errors = On'; \
        echo 'error_reporting = E_ALL & ~E_DEPRECATED & ~E_NOTICE'; \
    } > /usr/local/etc/php/conf.d/zz-ezcache.ini

WORKDIR /var/www/html

COPY src/ /var/www/html/

# /lib/Cache.php is meant to be read, not executed: serve it as text/plain.
COPY apache/lib-source.conf /etc/apache2/conf-enabled/zz-lib-source.conf

# The service runs as www-data and manages its own files (cache + docroot).
RUN mkdir -p /var/www/html/cache \
 && chown -R www-data:www-data /var/www/html \
 && chmod 0755 /var/www/html /var/www/html/cache

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod 0755 /usr/local/bin/docker-entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["apache2-foreground"]