#!/usr/bin/env bash
set -euo pipefail

# Idempotent EC2 deployment script invoked by GitHub Actions via AWS SSM Run Command
# Features: pre-migration pg_dump safety snapshot + automatic rollback on healthcheck failure
# Usage: deploy_ec2.sh <image_uri> <aws_region> <ssm_prefix>

IMAGE_URI="${1:?Usage: deploy_ec2.sh <image_uri> <aws_region> <ssm_prefix>}"
AWS_REGION="${2:-il-central-1}"
SSM_PREFIX="${3:-/setandzip/dev}"

APP_DIR="/opt/setandzip"
DEPLOY_DIR="${APP_DIR}/deploy"
ENV_FILE="${APP_DIR}/.env"
PRE_DEPLOY_DIR="/mnt/pgdata/pre-deploy"

# Capture previous image for automatic rollback if healthcheck fails
PREV_IMAGE=""
if [[ -f "${ENV_FILE}" ]]; then
  PREV_IMAGE="$(grep '^BACKEND_IMAGE=' "${ENV_FILE}" | cut -d= -f2- || true)"
fi

echo "[deploy] Refreshing secrets from AWS SSM Parameter Store (${SSM_PREFIX})..."
/usr/local/bin/setandzip-sync-env.sh "${AWS_REGION}" "${SSM_PREFIX}"

set_backend_image() {
  local target_img="$1"
  if grep -q '^BACKEND_IMAGE=' "${ENV_FILE}"; then
    sed -i "s|^BACKEND_IMAGE=.*|BACKEND_IMAGE=${target_img}|" "${ENV_FILE}"
  else
    echo "BACKEND_IMAGE=${target_img}" >> "${ENV_FILE}"
  fi
}

set_backend_image "${IMAGE_URI}"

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
  echo "[deploy] TS_AUTHKEY not configured yet — running without Tailscale sidecar"
fi

echo "[deploy] Ensuring persistent PostgreSQL & Wardrobe data directories..."
mkdir -p /mnt/pgdata/postgres /mnt/pgdata/wardrobe_media "${PRE_DEPLOY_DIR}"
chown -R 70:70 /mnt/pgdata/postgres
chmod 700 /mnt/pgdata/postgres
chown -R 1000:1000 /mnt/pgdata/wardrobe_media
chmod 750 /mnt/pgdata/wardrobe_media

# Pre-migration safety snapshot (keep latest 2 dumps on persistent volume)
if docker compose "${COMPOSE_ARGS[@]}" ps --status running db 2>/dev/null | grep -q db; then
  SNAP_TS="$(date -u +%Y%m%dT%H%M%SZ)"
  SNAP_FILE="${PRE_DEPLOY_DIR}/pre-deploy-${SNAP_TS}.dump"
  echo "[deploy] Taking pre-migration PostgreSQL snapshot -> ${SNAP_FILE}..."
  if docker compose "${COMPOSE_ARGS[@]}" exec -T db pg_dump -U "${POSTGRES_USER:-setandzip}" -d "${POSTGRES_DB:-setandzip}" -Fc > "${SNAP_FILE}" 2>/dev/null && [[ -s "${SNAP_FILE}" ]]; then
    ls -1t "${PRE_DEPLOY_DIR}"/pre-deploy-*.dump 2>/dev/null | tail -n +3 | xargs -r rm -f || true
  else
    rm -f "${SNAP_FILE}" || true
    echo "[deploy] WARN: Pre-migration snapshot skipped (DB may be initializing)."
  fi
fi

echo "[deploy] Pulling new image and restarting stack..."
docker compose "${COMPOSE_ARGS[@]}" pull backend

DEPLOY_HEALTHY=false
if docker compose "${COMPOSE_ARGS[@]}" up -d --remove-orphans; then
  docker compose "${COMPOSE_ARGS[@]}" exec -T caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || true

  echo "[deploy] Waiting for health check on 127.0.0.1:8080/api/health..."
  for i in $(seq 1 30); do
    if curl -fsS http://127.0.0.1:8080/api/health >/dev/null 2>&1; then
      DEPLOY_HEALTHY=true
      break
    fi
    sleep 2
  done
fi

if [[ "${DEPLOY_HEALTHY}" == "true" ]]; then
  echo "[deploy] Health check PASSED!"
  docker image prune -f >/dev/null 2>&1 || true
  exit 0
fi

echo "[deploy] ERROR: Stack failed to start or health check failed" >&2
docker compose "${COMPOSE_ARGS[@]}" logs --tail=50 backend caddy || true

# Automatic rollback to previous known-good image
if [[ -n "${PREV_IMAGE}" && "${PREV_IMAGE}" != "${IMAGE_URI}" ]]; then
  echo "[deploy] Attempting automatic rollback to previous image: ${PREV_IMAGE}..." >&2
  set_backend_image "${PREV_IMAGE}"
  docker compose "${COMPOSE_ARGS[@]}" up -d --remove-orphans || true
  docker compose "${COMPOSE_ARGS[@]}" exec -T caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || true
  for i in $(seq 1 15); do
    if curl -fsS http://127.0.0.1:8080/api/health >/dev/null 2>&1; then
      echo "[deploy] Rollback to ${PREV_IMAGE} succeeded (service restored; failing CI to alert operator)." >&2
      break
    fi
    sleep 2
  done
fi

exit 1
