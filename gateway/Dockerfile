# =============================================================
# Unprivileged non-root Nginx gateway (port 8080)
# TLS terminates at AWS ALB in production; local runs HTTP.
# =============================================================
FROM nginxinc/nginx-unprivileged@sha256:f5116ed4606f3eb015dd4a8e28cb9b351476dc0ad4bc6e9f93b19cec130cdf03

USER root

RUN apk del \
        nginx-module-geoip \
        nginx-module-image-filter \
        nginx-module-njs \
        nginx-module-xslt \
    && apk add --no-cache --upgrade "nginx>=1.30.7-r0" \
    && apk upgrade --no-cache

USER 101


COPY --chown=101:101 sites/default.conf /etc/nginx/conf.d/default.conf

USER 101

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:8080/healthz || exit 1

CMD ["nginx", "-g", "daemon off;"]
