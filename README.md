# SetAndZip — Family & Travel Packing Checklist PWA on AWS (`il-central-1`)

A multi-user, 5-language (**Hebrew RTL · English · Russian · French · Spanish**) family & vacation packing checklist PWA (**To Pack / Packed ✓ / Not Needed ⊘**) backed by **FastAPI + SQLAlchemy 2.0 + Alembic + self-hosted PostgreSQL 17**, provisioned on AWS Tel Aviv (`il-central-1`) with **Terraform**, deployed via **GitHub Actions OIDC**, and locked down to **zero open inbound ports** via **Tailscale + AWS SSM fallback**.

> For full Mermaid architecture diagrams, end-to-end CI/CD & DR sequence flows, IAM least-privilege matrix, FinOps cost model, and the public-launch upgrade path, see **[docs/AWS_INFRASTRUCTURE.md](docs/AWS_INFRASTRUCTURE.md)**.

---

## Architecture Overview

```text
  Your Phone / Laptop (Tailscale Private Tailnet)
         │  HTTPS (Auto TLS via Tailscale Serve)
         ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │  AWS VPC (il-central-1) • Zero-Inbound Security Group (0 open ports) │
  │  ┌────────────────────────────────────────────────────────────────┐  │
  │  │  EC2 Graviton ARM64 (Ubuntu 24.04)                             │  │
  │  │  dev: t4g.micro (10 GB pgdata) | prod: t4g.small (30 GB pgdata)│  │
  │  │                                                                │  │
  │  │  [Tailscale Sidecar] ──▶ [Caddy :80] ──▶ [FastAPI :8000]       │  │
  │  │       ▲ (or AWS SSM       ▲ (127.0.0.1:8080)      │            │  │
  │  │       │  Port Forward)                            ▼            │  │
  │  │                                          [PostgreSQL 17]       │  │
  │  │                                                │               │  │
  │  │                                    Persistent EBS gp3 volume   │  │
  │  │                                     /mnt/pgdata (encrypted)    │  │
  │  └────────────────────────────────────────────────────────────────┘  │
  │           │                                        │                 │
  │           │ Pull linux/arm64 image                 │ Daily pg_dump   │
  │           ▼                                        ▼                 │
  │     [Amazon ECR]                           [Private S3 Backups]      │
  │   (keep last 5 tags)                     (AES-256, 14d/30d expiry)   │
  └──────────────────────────────────────────────────────────────────────┘
```

### Key Features

- **5-Language Native UI (Hebrew RTL + English + Russian + French + Spanish)**: Language picker on both the login screen and header, synced per user in PostgreSQL, covering all UI views, 150 pre-defined preset items (titles & notes), guest shared links, locale-aware clocks (`Auto / 24h / 12h`), and default currency (`Auto / USD / ILS / EUR / GBP`). *(Admin/Ops Console remains English-only.)*
- **Nordic Field Guide (Light) + Obsidian Graphite (Dark) PWA**: Warm daylight-first Light Mode and matte Obsidian Dark Mode with a 12-segment LED readiness bar, editorial typography (`Fraunces` + `Inter`/`Heebo`/`Rubik`), offline Service Worker caching, and an app-accurate 50/50 split login screen.
- **Family & Multi-Person Packing**:
  - Per-trip **Travelers** roster (with saved household profile for future trips) and per-person color dots.
  - **Smart Quantities & Partial Packing**: Inline `- 3/5 +` steppers so parents can pack across multiple sessions without losing progress.
  - **Bag & Timing Tags**: `Carry-on / Daypack`, `Checked Suitcase`, `Car / Stroller`, and `Morning Of`.
  - **Inline `★` Essentials** *(mutually exclusive with `Not Needed`)*, **4 View Modes** (`By Category`, `By Person`, `By Bag / Timing`, `List Order`), **`Hide packed`** filter, and collapsible **`Next time...`** household memory notes synced to Master Lists.
- **Dedicated Shopping (`To Buy` / `קניות`) Page**: Orthogonal `Bought ≠ Packed` errand workflow grouped by Store (`Pharmacy`, `Electronics`, `Outdoor & Gear`, `Supermarket`, `Clothing`, `Baby & Kids`, plus custom stores) or Category — with In-store vs. Online shipping deadline alerts, unit prices, multi-currency totals, and 1-tap `Mark as packed`.
- **Room Check (Hotel Checkout Sweep), Local Clock & Laundry Tracker**:
  - Guided return-trip zone check (`Outlets & Chargers`, `Beds & Nightstands`, `Bathroom`, `Closet & Entryway`, `Fridge & Minibar`, `Safe & Documents`, `Borrowed / To Return`, plus custom zones and return-only trip purchases).
  - Live **Trip / Hotel Clock** with timezone switcher and wall-clock **Checkout Countdown** (60m / 15m browser reminders).
  - Full **Hotel & External Laundry** tracking (tickets, piece counts, payment status, checkout-conflict alerts, and locked rows until returned).
- **No-Login Guest Check-Off Links (`/s/{token}`) & Unified Share / Export**:
  - Generate 192-bit expiring (14-day), revocable links scoped to a specific traveler, bag, essentials, or store — letting a partner or family member check off items and edit quantities/notes live with **zero login**.
  - Unified **Share** dropdown on both Active Trip and Shopping: **Copy live link**, **Native Share (iMessage/SMS)**, **WhatsApp**, **Copy checklist**, **Print / Save as PDF** (ink-saving 2-column layout with colored traveler tags), and **Download CSV (Excel)** (UTF-8 BOM + formula-injection safe).
- **2-Layer "Master List → Active Trip" + Composable Templates & Custom Categories**:
  - Reusable **My Lists** with optional sync-back, **Templates** composer (`Core + Activity + Demographic/Kids`), **Custom Categories**, lazy built-in gear categories (`ski_gear`, `beach_gear`, `baby_gear` hidden until used), and a **2-Mode `+ Add Item`** panel (`Custom Item` with live autocomplete | `From Pre-Defined Lists` bulk picker with `Select all`, category breakdown toast, and highlight glow).
- **Multi-User Auth, Feedback & 404-Cloaked Ops Console**:
  - Argon2id password hashing + `HttpOnly` JWT cookies (`ALLOW_PUBLIC_SIGNUP=false` in private mode).
  - Built-in **Send Feedback** modal (`Rating` / `Suggestion` / `Bug`) flowing into the private, **404-cloaked Ops & Telemetry Console** (`/{ADMIN_PORTAL_SLUG}`) for user provisioning, telemetry, and XSS-safe feedback triage.
- **Cost-Optimized Self-Hosted AWS Stack**: PostgreSQL 17 co-located on Graviton ARM64 with a `prevent_destroy = true` encrypted EBS `gp3` volume, daily encrypted `pg_dump` to S3, AWS Budgets alerts, and zero-SSH OIDC CI/CD.

---

## Repository Structure

```text
packme_website/
├── docs/
│   └── AWS_INFRASTRUCTURE.md      # Full AWS architecture, Mermaid diagrams, flows, IAM & FinOps guide
├── .github/workflows/
│   ├── terraform.yml              # fmt/validate/Checkov + PR plan comment + dev/prod apply (OIDC)
│   └── deploy-stack.yml           # pytest + ARM64 Buildx -> ECR -> zero-SSH SSM deploy (OIDC)
├── backend/
│   ├── Dockerfile                 # Non-root slim Python 3.12 (ARM64/AMD64) + Alembic startup
│   ├── alembic.ini
│   ├── migrations/                # Alembic migrations (0001_initial_schema .. 0013_trip_share_links)
│   ├── app/
│   │   ├── main.py                # REST API: auth, trips, items, shopping, laundry, share links, feedback, stats & ops
│   │   ├── auth.py                # Argon2id + PyJWT HttpOnly cookie auth + RBAC
│   │   ├── models.py              # User, Trip, ChecklistItem, MasterList, LaundryBatch, ShoppingItem, Feedback, TripShareLink, PackingEvent
│   │   ├── presets.py             # 150 composable presets in 5 languages (HE/RU/EN/FR/ES) + lazy gear categories
│   │   ├── schemas.py             # Pydantic v2 validation schemas
│   │   ├── seed.py                # Initial admin bootstrap + starter workspace seeding
│   │   ├── config.py              # Pydantic Settings
│   │   └── database.py            # SQLAlchemy 2.0 session engine
│   └── tests/test_api.py          # Pytest integration suite (workflows, family qty, share links, custom cats, FR/ES presets)
├── frontend/
│   ├── index.html                 # Main PWA: Login, Active Trip, Shopping, My Lists, Templates, Stats, Room Check, Feedback
│   ├── i18n-extra.js              # French (fr) & Spanish (es) full UI language packs
│   ├── shared.html                # Standalone no-login guest check-off page (/s/{token}, 5 languages, noindex)
│   ├── ops_console.html           # 404-cloaked Admin Operations, Users, Telemetry & Feedback Inbox (English-only)
│   ├── manifest.webmanifest       # Home-screen installable PWA manifest
│   ├── sw.js                      # Offline shell Service Worker
│   └── icons/                     # icon.svg, logo.svg
├── deploy/
│   ├── docker-compose.yml         # Production EC2 stack (Postgres 17 + FastAPI + Caddy + Tailscale)
│   ├── docker-compose.local.yml   # Local Docker stack (http://localhost:8080)
│   ├── Caddyfile                  # Reverse proxy + compression + security & PWA cache headers
│   ├── tailscale/serve.json       # Auto-HTTPS Tailscale Serve proxy to Caddy
│   └── scripts/
│       ├── backup_pg.sh           # Daily pg_dump -Fc -> AES-256 S3 upload
│       └── deploy_ec2.sh          # Idempotent zero-SSH SSM deploy + healthcheck script
└── infra/
    ├── bootstrap/                 # One-time setup: S3 remote state bucket + GitHub OIDC provider
    ├── environments/
    │   ├── dev.tfvars             # dev config (t4g.micro, 10.20.0.0/16, 14d backups, $15 budget)
    │   └── prod.tfvars            # prod config (t4g.small, 10.30.0.0/16, 30d backups, $30 budget)
    ├── versions.tf / backend.tf / providers.tf / variables.tf
    ├── network.tf                 # Lightweight VPC + zero-inbound Security Group
    ├── storage_ecr.tf             # Private immutable ECR + encrypted, versioned S3 backup bucket
    ├── ssm_parameters.tf          # SSM Parameter Store SecureString secrets (/setandzip/{env}/*)
    ├── iam_oidc.tf                # EC2 Instance Profile + per-env GitHub Actions OIDC deploy role
    ├── compute_db.tf              # Graviton ARM64 EC2 + persistent encrypted EBS gp3 (/mnt/pgdata)
    ├── budgets.tf                 # Monthly AWS Budgets FinOps guardrail
    ├── templates/user_data.sh.tftpl
    └── outputs.tf
```

---

## 1. Run Locally (Development & Testing)

### Option A: Docker Compose with PostgreSQL 17 (Recommended)
```bash
cp .env.example .env
docker compose -f deploy/docker-compose.local.yml up --build
```
Open **http://localhost:8080** and sign in with the default local admin credentials from `.env.example`:
- **Email**: `admin@setandzip.dev`
- **Password**: `ChangeMe123!`

### Option B: Fast Local Preview with SQLite + Uvicorn (No Docker)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
DATABASE_URL="sqlite:///./local_preview.db" uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open **http://127.0.0.1:8000**.

### Option C: Run Backend Pytest Suite
```bash
cd backend
pytest -v
```

---

## 2. Multi-Environment (`dev` & `prod`) AWS Bootstrap (`il-central-1`)

This repository maintains **strictly isolated `dev` and `prod` environments** from a single DRY Terraform codebase (see [docs/AWS_INFRASTRUCTURE.md](docs/AWS_INFRASTRUCTURE.md) for detailed diagrams and IAM policies):

| Aspect | `dev` branch → `dev` env | `prod` branch → `prod` env |
| :--- | :--- | :--- |
| **Terraform State Key** | `setandzip/dev/terraform.tfstate` | `setandzip/prod/terraform.tfstate` |
| **Terraform Vars File** | `infra/environments/dev.tfvars` (`t4g.micro`, 15 GB root + 10 GB pgdata) | `infra/environments/prod.tfvars` (`t4g.small`, 25 GB root + 30 GB pgdata) |
| **VPC CIDR** | `10.20.0.0/16` | `10.30.0.0/16` |
| **SSM Secret Prefix** | `/setandzip/dev/*` | `/setandzip/prod/*` |
| **ECR Repository** | `setandzip-dev-app` | `setandzip-prod-app` |
| **Tailscale Hostname** | `setandzip-dev.<tailnet>.ts.net` | `setandzip-prod.<tailnet>.ts.net` |
| **Monthly Budget Cap** | `$15 / month` | `$30 / month` |
| **GitHub Environment** | `dev` | `prod` (manual approval gate recommended) |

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
  -backend-config="key=setandzip/dev/terraform.tfstate"
terraform apply -var-file="environments/dev.tfvars"

# Provision PROD (completely separate VPC, EC2, EBS DB, ECR, S3 backups & OIDC role)
terraform init -reconfigure \
  -backend-config="bucket=<tfstate_bucket_name>" \
  -backend-config="key=setandzip/prod/terraform.tfstate"
terraform apply -var-file="environments/prod.tfvars"
```
Note `ec2_instance_id`, `ecr_repository_name`, and `gha_deploy_role_arn` for **each** environment.

### Step 3 — Set Environment Secrets in AWS SSM Parameter Store
Replace `<ENV>` with `dev` (and later `prod`). Note that `POSTGRES_PASSWORD`, `JWT_SECRET`, and `ADMIN_PORTAL_SLUG` are auto-generated with high entropy by Terraform:
```bash
# 1. Set your Admin email & strong password
aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/setandzip/<ENV>/ADMIN_EMAIL" --value "your-email@example.com"

aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/setandzip/<ENV>/ADMIN_PASSWORD" --value "YourStrongAdminPassword!"

# 2. Tailscale auth key (Generate in Tailscale Admin Console -> Settings -> Keys: Reusable, Ephemeral=OFF)
# Enable MagicDNS & HTTPS Certificates in Tailscale Admin Console -> DNS.
aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/setandzip/<ENV>/TS_AUTHKEY" --value "tskey-auth-xxxxxxxxxxxx"

# 3. Enable Secure cookies when accessing via Tailscale HTTPS
aws ssm put-parameter --region il-central-1 --overwrite --type String \
  --name "/setandzip/<ENV>/COOKIE_SECURE" --value "true"

# Optional: Read your auto-generated 404-cloaked Ops Console slug
aws ssm get-parameter --region il-central-1 --with-decryption \
  --name "/setandzip/<ENV>/ADMIN_PORTAL_SLUG" --query "Parameter.Value" --output text
```

### Step 4 — Configure GitHub Repository & GitHub Environments (`dev` & `prod`)
In GitHub (`migor1/packme_website` → **Settings**):

1. **Repository-level Secrets & Variables** (**Secrets and variables → Actions**):
   - Secret `AWS_TERRAFORM_ROLE_ARN` = `gha_terraform_role_arn` from `infra/bootstrap`
   - Variable `TF_STATE_BUCKET` = `tfstate_bucket_name` from `infra/bootstrap`
   - Variable `BUDGET_ALERT_EMAIL` = optional email for monthly FinOps budget alerts

2. **Create two GitHub Environments** (**Settings → Environments → New environment**):
   - Create **`dev`** and **`prod`** (recommended: enable **Required reviewers** on **`prod`** so every prod Terraform apply & app release waits for manual approval).
   - Inside **each** environment (`dev` and `prod`), add its own scoped values from Step 2:
     - Environment Secret: `AWS_DEPLOY_ROLE_ARN`
     - Environment Variable: `ECR_REPOSITORY` (`setandzip-dev-app` / `setandzip-prod-app`)
     - Environment Variable: `EC2_INSTANCE_ID`

### Step 5 — Branching & Promotion Workflow
- Work on `dev` (or feature branches PR'd into `dev`) → `deploy-stack.yml` runs `pytest`, builds `linux/arm64`, pushes to ECR, and deploys via SSM to `setandzip-dev`. *(Note: push-to-`dev` in `.github/workflows/terraform.yml` is temporarily commented out during local testing — run `workflow_dispatch` for `dev` or uncomment `- dev` once `dev` is provisioned on AWS.)*
- Once verified in `dev`, open a **Pull Request from `dev` → `prod`**:
  - GitHub Actions runs `pytest` and posts the **`prod` Terraform Plan** directly on the PR.
  - Merging into `prod` deploys cleanly to your isolated `prod` infrastructure.

---

## 3. Database Backup & Restore Runbook

Backups run automatically every night at `03:15 UTC` via `setandzip-pg-backup.timer` and upload encrypted `.dump` files to S3.

**Trigger a manual backup test via SSM:**
```bash
aws ssm start-session --region il-central-1 --target <EC2_INSTANCE_ID>
sudo systemctl start setandzip-pg-backup.service
sudo journalctl -u setandzip-pg-backup.service -n 30 --no-pager
```

**Restore from an S3 dump:**
```bash
aws s3 cp s3://<BACKUP_BUCKET>/pg-backups/<filename>.dump /tmp/restore.dump --region il-central-1
docker compose --env-file /opt/setandzip/.env -f /opt/setandzip/deploy/docker-compose.yml exec -T db \
  pg_restore -U setandzip -d setandzip --clean --if-exists < /tmp/restore.dump
rm -f /tmp/restore.dump
```
