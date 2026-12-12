#!/bin/sh
# Lab-only: stop Langfuse from auto-restarting when Podman starts (upstream uses restart: always).
# Run from the Langfuse git clone root (e.g. ~/langfuse):
#   ./set_compose_manual_restart.sh
#
# After patching, recreate containers so Podman picks up the policy:
#   podman compose down
#   podman compose up -d    # only when you want Langfuse running

set -eu

COMPOSE_FILE="${1:-docker-compose.yml}"

if [ ! -f "$COMPOSE_FILE" ]; then
  echo "Not found: $COMPOSE_FILE (run from langfuse repo root)"
  exit 1
fi

if ! grep -q 'restart: always' "$COMPOSE_FILE" 2>/dev/null; then
  echo "No 'restart: always' in $COMPOSE_FILE (already manual?)."
  exit 0
fi

if [ ! -f "${COMPOSE_FILE}.bak.manual-restart" ]; then
  cp -a "$COMPOSE_FILE" "${COMPOSE_FILE}.bak.manual-restart"
  echo "Backup: ${COMPOSE_FILE}.bak.manual-restart"
fi

sed -e 's/restart: always/restart: "no"/g' "$COMPOSE_FILE" > "${COMPOSE_FILE}.tmp"
mv "${COMPOSE_FILE}.tmp" "$COMPOSE_FILE"

echo "Patched $COMPOSE_FILE: restart policy is now \"no\" (manual start only)."
echo "Run: podman compose down && podman compose up -d   # when you need the UI"