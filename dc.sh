#!/bin/bash
# =============================================================
# Docker Compose helper — handles root-owned container cleanup
# Usage:
#   ./dc.sh up       → start all containers
#   ./dc.sh down     → stop and remove all containers
#   ./dc.sh restart  → restart all containers
#   ./dc.sh build    → rebuild images and start
#   ./dc.sh logs     → tail logs
#   ./dc.sh status   → show running containers
# =============================================================

COMPOSE_FILE="/home/sanjai/Downloads/multivendor-django-main/docker-compose.yml"
PROJECT="multivendor-django-main"

force_kill_all() {
  echo "🔪 Force-killing ALL container processes (including root-owned)..."

  # Get ALL container IDs (not just named ones)
  ALL_IDS=$(sudo docker ps -aq 2>/dev/null)
  if [ -n "$ALL_IDS" ]; then
    # Kill at OS level first
    sudo docker inspect --format '{{.State.Pid}}' $ALL_IDS 2>/dev/null \
      | grep -v '^0$' \
      | xargs sudo kill -9 2>/dev/null || true
    sleep 1
    # Force remove all containers
    echo "🗑️  Force-removing all container records..."
    sudo docker rm -f $ALL_IDS 2>/dev/null || true
  fi

  # Clean up networks
  sudo docker network prune -f 2>/dev/null || true
  echo "✅ All containers cleared."
}

case "$1" in
  up)
    echo "🚀 Starting all containers..."
    docker compose -f "$COMPOSE_FILE" up -d "${@:2}"
    ;;

  down)
    echo "⏬ Stopping containers gracefully..."
    docker compose -f "$COMPOSE_FILE" down --remove-orphans 2>/dev/null
    EXIT=$?
    if [ $EXIT -ne 0 ]; then
      echo "⚠️  Graceful stop failed. Using force mode..."
      force_kill_all
    else
      echo "✅ All containers stopped."
    fi
    ;;

  build)
    echo "🔨 Rebuilding images and starting containers..."
    echo "⏬ First, stopping everything cleanly..."
    force_kill_all
    sleep 2
    echo "🏗️  Building and starting..."
    docker compose -f "$COMPOSE_FILE" up -d --build "${@:2}"
    ;;

  restart)
    echo "🔄 Restarting containers..."
    force_kill_all
    sleep 2
    docker compose -f "$COMPOSE_FILE" up -d
    ;;

  logs)
    docker compose -f "$COMPOSE_FILE" logs -f "${@:2}"
    ;;

  status)
    echo ""
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    ;;

  *)
    echo "Usage: ./dc.sh [up|down|restart|build|logs|status]"
    exit 1
    ;;
esac
