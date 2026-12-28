#!/usr/bin/env bash
set -euo pipefail

# Idempotent EC2 deployment script invoked by GitHub Actions via AWS SSM Run Command
# Usage: deploy_ec2.sh <image_uri> <aws_region> <ssm_prefix>

IMAGE_URI="${1:?Usage: deploy_ec2.sh <image_uri> <aws_region> <ssm_prefix>}"
AWS_REGION="${2:-il-central-1}"
SSM_PREFIX="${3:-/setandzip/dev}"

APP_DIR="/opt/setandzip"
DEPLOY_DIR="${APP_DIR}/deploy"
ENV_FILE="${APP_DIR}/.env"

echo "[deploy] Refreshing secrets from AWS SSM Parameter Store (${SSM_PREFIX})..."
/usr/local/bin/setandzip-sync-env.sh "${AWS_REGION}" "${SSM_PREFIX}"

# Update BACKEND_IMAGE in .env
if grep -q '^BACKEND_IMAGE=' "${ENV_FILE}"; then
  sed -i "s|^BACKEND_IMAGE=.*|BACKEND_IMAGE=${IMAGE_URI}|" "${ENV_FILE}"
else
  echo "BACKEND_IMAGE=${IMAGE_URI}" >> "${ENV_FILE}"
fi

ECR_REGISTRY="${IMAGE_URI%%/*}"
echo "[deploy] Logging in to ECR (${ECR_REGISTRY})..."
aws ecr get-login-password --region "${AWS_REGION}" | docker login --username AWS --password-stdin "${ECR_REGISTRY}"

set -a
# shellcheck disable=SC1090
source "${ENV_FILE}"
set +a

COMPOSE_ARGS=(--env-file "${ENV_FILE}" -f "${DEPLOY_DIR}/docker-compose.yml")
if [[ -n "${TS_AUTHKEY:-}" && "${TS_AUTHKEY}" != "PLACEHOLDER_REPLACE_ME" ]]; then
  echo "[deploy] TS_AUTHKEY detected — enabling Tailscale private access profile"
  COMPOSE_ARGS+=(--profile tailscale)
else
  echo "[deploy] TS_AUTHKEY not configured yet — running with SSM Port Forwarding fallback only"
fi

echo "[deploy] Ensuring persistent PostgreSQL data directory ownership (UID/GID 70 for postgres:17-alpine)..."
mkdir -p /mnt/pgdata/postgres
chown -R 70:70 /mnt/pgdata/postgres
chmod 700 /mnt/pgdata/postgres

echo "[deploy] Pulling new image and restarting stack..."
docker compose "${COMPOSE_ARGS[@]}" pull backend
docker compose "${COMPOSE_ARGS[@]}" up -d --remove-orphans
docker compose "${COMPOSE_ARGS[@]}" exec -T caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || true

echo "[deploy] Waiting for health check on 127.0.0.1:8080/api/health..."
for i in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8080/api/health >/dev/null 2>&1; then
    echo "[deploy] Health check PASSED!"
    docker image prune -f >/dev/null 2>&1 || true
    exit 0
  fi
  sleep 2
done

echo "[deploy] ERROR: Health check failed after 60s" >&2
docker compose "${COMPOSE_ARGS[@]}" logs --tail=50 backend caddy
exit 1
