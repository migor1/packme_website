# PackMe — Multi-User Vacation Packing Checklist on AWS (`il-central-1`)

A private, multi-user, Hebrew RTL 3-state packing checklist PWA (**נותר לארוז / נארז ✓ / לא נדרש ⊘**) backed by **FastAPI + SQLAlchemy + Alembic + self-hosted PostgreSQL 17**, provisioned on AWS Tel Aviv (`il-central-1`) with **Terraform**, deployed via **GitHub Actions OIDC**, and locked down to **zero open inbound ports** via **Tailscale + AWS SSM fallback**.

---

## Architecture Overview

```text
  Your Phone / Laptop (Tailscale Private Tailnet)
         │  HTTPS (Auto TLS via Tailscale Serve)
         ▼
  ┌─────────────────────────────────────────────────────────────────────┐
  │  AWS VPC (il-central-1) • Zero-Inbound Security Group (0 open ports)│
  │  ┌───────────────────────────────────────────────────────────────┐  │
  │  │  EC2 Graviton t4g.small (Ubuntu 24.04 ARM64)                  │  │
  │  │                                                               │  │
  │  │  [Tailscale Sidecar] ──▶ [Caddy :80] ──▶ [FastAPI :8000]      │  │
  │  │       ▲ (or AWS SSM       ▲ (127.0.0.1:8080)      │           │  │
  │  │       │  Port Forward)                            ▼           │  │
  │  │                                          [PostgreSQL 17]      │  │
  │  │                                                │              │  │
  │  │                                     Persistent EBS gp3 (20GB) │  │
  │  │                                      /mnt/pgdata (encrypted)  │  │
  │  └───────────────────────────────────────────────────────────────┘  │
  │           │                                        │                │
  │           │ Pull ARM64 image                       │ Daily pg_dump  │
  │           ▼                                        ▼                │
  │     [Amazon ECR]                           [Private S3 Backups]     │
  │   (keep last 5 tags)                       (SSE-S3, 30-day expiry)  │
  └─────────────────────────────────────────────────────────────────────┘
```

### Key Features
- **3-Language Native UI (Hebrew RTL + Russian LTR + English LTR)**: Language selector on the login screen and header, synced per user in PostgreSQL.
- **2-Layer "Master List → Active Trip" Workflow with Smart Sync-Back**: Keep permanent reusable **Personal Master Lists** separate from **Active Trip** instances. When adding or removing an item during a trip, optionally sync that change back to your saved Master List for future trips.
- **Composable Pre-Defined Template Library**: Mix and match **Core Base + Activity** (All-Around Vacation, Ski & Snow, Beach & Resort, City Break, Business, Hiking) + **Demographic Profile** (Male/Female, Young/Adult/Senior, Traveling with Kids) with automatic deduplication and first-timer tips — then clone directly to **My Lists** and/or start a trip in 1 click. *(Your personal 43-item list is seeded privately to your initial Admin account only and is never exposed to other users.)*
- **3-State Packing Engine**: `pending` (נותר לארוז), `packed` (נארז ✓), `skipped` (לא נדרש לטיול ⊘) with smart readiness calculation `packed / (total - skipped)` and Return-Trip Reset mode.
- **Multi-User Auth & RBAC**: Argon2id password hashing + `HttpOnly` JWT cookies. Public signup is disabled (`ALLOW_PUBLIC_SIGNUP=false`) — admins provision family/friend accounts right from the **Users** panel.
- **Personal Packing Stats & Behavioral Pruning Insights**: Total trips, completed trips, average readiness %, category breakdown, most frequently skipped items, and 1-click pruning suggestions when items are repeatedly skipped across trips.
- **Cost-Optimized Self-Hosted DB**: PostgreSQL 17 co-located on `t4g.small` with a dedicated `prevent_destroy = true` EBS `gp3` volume + daily encrypted `pg_dump` to S3 via systemd timer — zero RDS overhead and zero NAT Gateway cost (~$0–$14/mo).
- **Zero-SSH, Zero-Static-Key CI/CD**: GitHub Actions authenticates to AWS with OIDC and deploys via AWS SSM Run Command.

---

## Repository Structure

```text
packme_website/
├── .github/workflows/
│   ├── terraform.yml              # fmt/validate/checkov + PR plan + main apply (OIDC)
│   └── deploy-stack.yml           # pytest + ARM64 build -> ECR -> SSM deploy (OIDC)
├── backend/
│   ├── Dockerfile                 # Multi-stage slim Python 3.12 (ARM64/AMD64)
│   ├── alembic.ini
│   ├── migrations/                # Alembic schema migrations
│   ├── app/
│   │   ├── main.py                # REST API: auth, admin users, trips, items, stats
│   │   ├── auth.py                # Argon2id + PyJWT HttpOnly cookie auth + RBAC
│   │   ├── models.py              # User, Trip, ChecklistItem, PackingEvent
│   │   ├── schemas.py             # Pydantic v2 validation schemas
│   │   ├── seed.py                # 43 Hebrew default items + initial admin bootstrap
│   │   ├── config.py              # Pydantic Settings
│   │   └── database.py            # SQLAlchemy 2.0 session engine
│   └── tests/test_api.py          # Pytest integration suite
├── frontend/
│   ├── index.html                 # Hebrew RTL PWA: Login, Trips, 3-state Checklist, Stats, Admin
│   ├── manifest.webmanifest       # Home-screen installable PWA manifest
│   ├── sw.js                      # Network-first offline shell service worker
│   └── icons/icon.svg
├── deploy/
│   ├── docker-compose.yml         # Production EC2 stack (Postgres 17 + FastAPI + Caddy + Tailscale)
│   ├── docker-compose.local.yml   # Local dev stack (http://localhost:8080)
│   ├── Caddyfile                  # Reverse proxy + security & PWA cache headers
│   ├── tailscale/serve.json       # Auto-HTTPS Tailscale Serve proxy to Caddy
│   └── scripts/
│       ├── backup_pg.sh           # Daily pg_dump -Fc -> S3 upload
│       └── deploy_ec2.sh          # Idempotent SSM deploy script
└── infra/
    ├── bootstrap/                 # One-time setup: S3 remote state bucket + GitHub OIDC provider
    ├── versions.tf / backend.tf / providers.tf / variables.tf
    ├── network.tf                 # Lightweight VPC + zero-inbound Security Group
    ├── storage_ecr.tf             # Private ECR + encrypted S3 PostgreSQL backup bucket
    ├── ssm_parameters.tf          # SSM Parameter Store SecureString secrets
    ├── iam_oidc.tf                # EC2 Instance Profile + GitHub Actions deploy OIDC role
    ├── compute_db.tf              # Graviton t4g.small + persistent 20GB EBS gp3 (/mnt/pgdata)
    ├── budgets.tf                 # Optional $15/mo AWS Budgets FinOps guardrail
    ├── templates/user_data.sh.tftpl
    └── outputs.tf
```

---

## 1. Run Locally (Development & Testing)

### Option A: Docker Compose (Recommended)
```bash
cp .env.example .env
docker compose -f deploy/docker-compose.local.yml up --build
```
Open **http://localhost:8080** and sign in with the default local admin credentials from `.env.example`:
- **Email**: `admin@packme.local`
- **Password**: `ChangeMe123!`

### Option B: Run Backend Pytest Suite Directly
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
```

---

## 2. Multi-Environment (`dev` & `prod`) AWS Bootstrap (`il-central-1`)

This repository maintains **strictly isolated `dev` and `prod` environments** from a single DRY codebase:

| Aspect | `dev` branch → `dev` env | `prod` branch → `prod` env |
| --- | --- | --- |
| **Terraform State Key** | `packme/dev/terraform.tfstate` | `packme/prod/terraform.tfstate` |
| **Terraform Vars File** | `infra/environments/dev.tfvars` (`t4g.micro`, 25 GB EBS) | `infra/environments/prod.tfvars` (`t4g.small`, 55 GB EBS) |
| **VPC CIDR** | `10.20.0.0/16` | `10.30.0.0/16` |
| **SSM Secret Prefix** | `/packme/dev/*` | `/packme/prod/*` |
| **ECR Repository** | `packme-dev-app` | `packme-prod-app` |
| **Tailscale Hostname** | `packme-dev.<tailnet>.ts.net` | `packme-prod.<tailnet>.ts.net` |
| **GitHub Environment** | `dev` (auto-deploy) | `prod` (add manual approval gate!) |

### Step 1 — One-Time Bootstrap: Remote State Bucket & GitHub OIDC Provider
```bash
cd infra/bootstrap
terraform init
terraform apply
```
*(If your AWS account already has the `token.actions.githubusercontent.com` OIDC provider, run `terraform apply -var="create_oidc_provider=false"`.)*

Note `tfstate_bucket_name` and `gha_terraform_role_arn`.

### Step 2 — Provision `dev` Infrastructure (and `prod` when ready)
```bash
cd ../

# Provision DEV
terraform init -reconfigure \
  -backend-config="bucket=<tfstate_bucket_name>" \
  -backend-config="key=packme/dev/terraform.tfstate"
terraform apply -var-file="environments/dev.tfvars"

# Provision PROD (completely separate VPC, EC2, EBS DB, ECR, S3 backups & OIDC role)
terraform init -reconfigure \
  -backend-config="bucket=<tfstate_bucket_name>" \
  -backend-config="key=packme/prod/terraform.tfstate"
terraform apply -var-file="environments/prod.tfvars"
```
Note `ec2_instance_id`, `ecr_repository_name`, and `gha_deploy_role_arn` for **each** environment.

### Step 3 — Set Environment Secrets in AWS SSM Parameter Store
Replace `<ENV>` with `dev` (and later `prod`):
```bash
# 1. Set your Admin email & strong password
aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/packme/<ENV>/ADMIN_EMAIL" --value "your-email@example.com"

aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/packme/<ENV>/ADMIN_PASSWORD" --value "YourStrongAdminPassword!"

# 2. Tailscale auth key (Generate in Tailscale Admin Console -> Settings -> Keys: Reusable, Ephemeral=OFF)
# Enable MagicDNS & HTTPS Certificates in Tailscale Admin Console -> DNS.
aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/packme/<ENV>/TS_AUTHKEY" --value "tskey-auth-xxxxxxxxxxxx"

# 3. Enable Secure cookies when accessing via Tailscale HTTPS
aws ssm put-parameter --region il-central-1 --overwrite --type String \
  --name "/packme/<ENV>/COOKIE_SECURE" --value "true"
```

### Step 4 — Configure GitHub Repository & GitHub Environments (`dev` & `prod`)
In GitHub (`migor1/packme_website` → **Settings**):

1. **Repository-level Secrets & Variables** (**Secrets and variables → Actions**):
   - Secret `AWS_TERRAFORM_ROLE_ARN` = `gha_terraform_role_arn` from `infra/bootstrap`
   - Variable `TF_STATE_BUCKET` = `tfstate_bucket_name` from `infra/bootstrap`
   - Variable `BUDGET_ALERT_EMAIL` = optional email for monthly FinOps budget alerts

2. **Create two GitHub Environments** (**Settings → Environments → New environment**):
   - Create **`dev`** and **`prod`** (recommended: enable **Required reviewers** on **`prod`** so every prod Terraform apply & app release waits for your manual click!).
   - Inside **each** environment (`dev` and `prod`), add its own scoped values from Step 2:
     - Environment Secret: `AWS_DEPLOY_ROLE_ARN`
     - Environment Variable: `ECR_REPOSITORY` (`packme-dev-app` / `packme-prod-app`)
     - Environment Variable: `EC2_INSTANCE_ID`

### Step 5 — Branching & Promotion Workflow
- Work on `dev` (or feature branches PR'd into `dev`) → automatically plans/applies `dev` infra and deploys to `packme-dev`.
- Once verified in `dev`, open a **Pull Request from `dev` → `prod`**:
  - GitHub Actions runs `pytest` and posts the **`prod` Terraform Plan** directly on the PR.
  - Merging into `prod` deploys cleanly to your isolated `prod` infrastructure!

---

## 3. Database Backup & Restore Runbook

Backups run automatically every night at `03:15 UTC` via `packme-pg-backup.timer` and upload encrypted `.dump` files to S3.

**Trigger a manual backup test via SSM:**
```bash
aws ssm start-session --region il-central-1 --target <EC2_INSTANCE_ID>
sudo systemctl start packme-pg-backup.service
sudo journalctl -u packme-pg-backup.service -n 30 --no-pager
```

**Restore from an S3 dump:**
```bash
aws s3 cp s3://<BACKUP_BUCKET>/pg-backups/<filename>.dump /tmp/restore.dump --region il-central-1
docker compose --env-file /opt/packme/.env -f /opt/packme/deploy/docker-compose.yml exec -T db \
  pg_restore -U packme -d packme --clean --if-exists < /tmp/restore.dump
rm -f /tmp/restore.dump
```
