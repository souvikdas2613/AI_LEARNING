#!/bin/sh
# Fix Langfuse docker-compose.yml for podman-compose 1.x (does not expand ${VAR:-default}
# in image: lines → "invalid reference format").
#
# Run from the Langfuse git clone root (e.g. ~/langfuse):
#   ./patch_compose_for_podman_compose.sh
#
# Creates docker-compose.yml.bak before editing.

set -eu

COMPOSE_FILE="${1:-docker-compose.yml}"

if [ ! -f "$COMPOSE_FILE" ]; then
  echo "Not found: $COMPOSE_FILE (run from langfuse repo root)"
  exit 1
fi

NEEDS_PATCH=0
grep -q 'LANGFUSE_IMAGE_TAG:-4' "$COMPOSE_FILE" 2>/dev/null && NEEDS_PATCH=1
grep -q 'LANGFUSE_AI_GATEWAY_PUBLIC_URL:-http://localhost:\${LANGFUSE_AI_GATEWAY_PORT' "$COMPOSE_FILE" 2>/dev/null && NEEDS_PATCH=1
grep -q 'LANGFUSE_AI_GATEWAY_REDIS_AUTH:-\${REDIS_AUTH' "$COMPOSE_FILE" 2>/dev/null && NEEDS_PATCH=1

if [ "$NEEDS_PATCH" -eq 0 ]; then
  echo "No podman-compose patterns to patch (already fixed?)."
  exit 0
fi

if [ ! -f "${COMPOSE_FILE}.bak" ]; then
  cp -a "$COMPOSE_FILE" "${COMPOSE_FILE}.bak"
  echo "Backup: ${COMPOSE_FILE}.bak"
fi

# Use fixed tags (match Langfuse defaults). Bump '4' when you upgrade Langfuse.
sed \
  -e 's|docker.langfuse.com/langfuse/langfuse-worker:${LANGFUSE_IMAGE_TAG:-4}|docker.langfuse.com/langfuse/langfuse-worker:4|g' \
  -e 's|docker.langfuse.com/langfuse/langfuse:${LANGFUSE_IMAGE_TAG:-4}|docker.langfuse.com/langfuse/langfuse:4|g' \
  -e 's|docker.langfuse.com/langfuse/ai-gateway:${LANGFUSE_AI_GATEWAY_IMAGE_TAG:-${LANGFUSE_IMAGE_TAG:-4}}|docker.langfuse.com/langfuse/ai-gateway:4|g' \
  -e 's|docker.io/postgres:${POSTGRES_VERSION:-17}|docker.io/postgres:17|g' \
  -e 's|LANGFUSE_AI_GATEWAY_PUBLIC_URL: \${LANGFUSE_AI_GATEWAY_PUBLIC_URL:-http://localhost:\${LANGFUSE_AI_GATEWAY_PORT:-3031}}|LANGFUSE_AI_GATEWAY_PUBLIC_URL: http://localhost:3031|g' \
  -e 's|LANGFUSE_AI_GATEWAY_REDIS_AUTH: \${LANGFUSE_AI_GATEWAY_REDIS_AUTH:-\${REDIS_AUTH:-myredissecret}}|LANGFUSE_AI_GATEWAY_REDIS_AUTH: ${REDIS_AUTH}|g' \
  "$COMPOSE_FILE" > "${COMPOSE_FILE}.tmp"

mv "${COMPOSE_FILE}.tmp" "$COMPOSE_FILE"
echo "Patched $COMPOSE_FILE for podman-compose"
echo "Next: podman compose down && podman compose up -d"