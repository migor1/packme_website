#!/usr/bin/env bash
set -euo pipefail

DEPLOY_DIR="/opt/setandzip/deploy"
ENV_FILE="/opt/setandzip/.env"

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "ERROR: ${ENV_FILE} not found" >&2
  exit 1
fi

set -a
# shellcheck disable=SC1090
source "${ENV_FILE}"
set +a

notify_failure() {
  local exit_code="$?"
  if [[ -n "${ALERT_SNS_TOPIC_ARN:-}" && "${ALERT_SNS_TOPIC_ARN}" != "NONE" ]]; then
    aws sns publish \
      --region "${AWS_DEFAULT_REGION:-il-central-1}" \
      --topic-arn "${ALERT_SNS_TOPIC_ARN}" \
      --subject "[SetAndZip ${APP_ENV:-env}] Daily PostgreSQL Backup FAILED" \
      --message "SetAndZip daily pg_dump backup failed on $(hostname) at $(date -u +%FT%TZ) (exit code ${exit_code}). Check journalctl -u setandzip-pg-backup.service." \
      >/dev/null 2>&1 || true
  fi
}

trap notify_failure ERR

if [[ -z "${BACKUP_S3_BUCKET:-}" ]]; then
  echo "ERROR: BACKUP_S3_BUCKET is not set in ${ENV_FILE}" >&2
  exit 1
fi

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
TMP_DUMP="/tmp/setandzip-${TIMESTAMP}.dump"
S3_URI="s3://${BACKUP_S3_BUCKET}/pg-backups/setandzip-${TIMESTAMP}.dump"

trap 'rm -f "${TMP_DUMP}"' EXIT

echo "[$(date -u +%FT%TZ)] Starting PostgreSQL backup..."
docker compose --env-file "${ENV_FILE}" -f "${DEPLOY_DIR}/docker-compose.yml" exec -T db \
  pg_dump -U "${POSTGRES_USER:-setandzip}" -d "${POSTGRES_DB:-setandzip}" -Fc > "${TMP_DUMP}"

if [[ ! -s "${TMP_DUMP}" ]]; then
  echo "ERROR: Dump file is empty" >&2
  exit 1
fi

aws s3 cp "${TMP_DUMP}" "${S3_URI}" \
  --region "${AWS_DEFAULT_REGION:-il-central-1}" \
  --sse AES256 \
  --only-show-errors

echo "[$(date -u +%FT%TZ)] Backup uploaded successfully to ${S3_URI}"
