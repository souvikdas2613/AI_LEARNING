#!/bin/sh
# Generate Langfuse self-host .env (secrets) in the CURRENT directory.
# Run from the root of a cloned https://github.com/langfuse/langfuse repo.
#
# Usage (cwd must be langfuse clone):
#   bash create_langfuse_env.sh
#   or:  ./create_langfuse_env.sh
# Do not use plain `sh` on a copy that still has bash-only options.

set -eu

if [ -f .env ]; then
  echo ".env already exists — not overwriting."
  exit 0
fi

if ! command -v openssl >/dev/null 2>&1; then
  echo "openssl not found — install it first."
  exit 1
fi

PG=$(openssl rand -hex 16)
MINIO=$(openssl rand -hex 16)
REDIS_AUTH=$(openssl rand -hex 16)

# Podman Compose (especially podman-compose 1.x) may NOT expand ${VAR:-default} in image
# lines — LANGFUSE_IMAGE_TAG=4 avoids "invalid reference format" on pull.

cat > .env <<ENV
LANGFUSE_IMAGE_TAG=4
NEXTAUTH_URL=http://localhost:3000
DATABASE_URL=postgresql://postgres:${PG}@postgres:5432/postgres
POSTGRES_PASSWORD=${PG}
SALT=$(openssl rand -hex 16)
ENCRYPTION_KEY=$(openssl rand -hex 32)
NEXTAUTH_SECRET=$(openssl rand -hex 32)
CLICKHOUSE_PASSWORD=$(openssl rand -hex 16)
REDIS_AUTH=${REDIS_AUTH}
LANGFUSE_AI_GATEWAY_REDIS_AUTH=${REDIS_AUTH}
MINIO_ROOT_PASSWORD=${MINIO}
LANGFUSE_S3_EVENT_UPLOAD_SECRET_ACCESS_KEY=${MINIO}
LANGFUSE_S3_MEDIA_UPLOAD_SECRET_ACCESS_KEY=${MINIO}
LANGFUSE_S3_BATCH_EXPORT_SECRET_ACCESS_KEY=${MINIO}
LANGFUSE_AI_GATEWAY_PORT=3031
LANGFUSE_AI_GATEWAY_PUBLIC_URL=http://localhost:3031
ENV

echo "Wrote .env with random secrets."
echo "Next: podman compose up -d"
echo "Health: curl -sf http://localhost:3000/api/public/health"