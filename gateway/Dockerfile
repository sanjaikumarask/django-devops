# =============================================================
# Unprivileged non-root Nginx gateway (port 8080)
# TLS terminates at AWS ALB in production; local runs HTTP.
# =============================================================
FROM nginxinc/nginx-unprivileged:1.25-alpine

COPY --chown=101:101 sites/default.conf /etc/nginx/conf.d/default.conf

USER 101

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:8080/healthz || exit 1

CMD ["nginx", "-g", "daemon off;"]
