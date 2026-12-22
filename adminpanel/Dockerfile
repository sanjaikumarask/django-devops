# =============================================================
# Stage 1: Build CRA Admin Panel
# =============================================================
FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci --legacy-peer-deps --no-audit --no-fund

COPY . .
RUN npm run build

# =============================================================
# Stage 2: Serve with unprivileged non-root Nginx (port 8080)
# =============================================================
FROM nginxinc/nginx-unprivileged:1.25-alpine AS runtime

COPY --chown=101:101 nginx/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build --chown=101:101 /app/build /usr/share/nginx/html

USER 101

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:8080/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
