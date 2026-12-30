# DonePacking (`donepacking.app`) — Family & Travel Packing Checklist PWA on AWS (`il-central-1`)

A multi-user, 5-language (**Hebrew RTL · English · Russian · French · Spanish**) family & travel packing checklist PWA (**To Pack / Packed ✓ / Not Needed ⊘**) backed by **FastAPI + SQLAlchemy 2.0 + Alembic + self-hosted PostgreSQL 17**, provisioned on AWS Tel Aviv (`il-central-1`) with **Terraform**, deployed via **GitHub Actions OIDC + AWS SSM (zero-SSH)**, and served over **automatic Let's Encrypt HTTPS via Caddy 2.9** (with optional Tailscale & AWS SSM port-forward fallbacks).

> For full Mermaid architecture diagrams, end-to-end CI/CD & DR sequence flows, IAM least-privilege matrix, Checkov FinOps policy, cost model, and the custom-domain (`donepacking.app`) launch steps, see **[docs/AWS_INFRASTRUCTURE.md](docs/AWS_INFRASTRUCTURE.md)**. *(Note: existing AWS `dev` infrastructure identifiers remain generic/unchanged to avoid destructive recreates.)*

---

## Architecture Overview

```text
  Your Phone / Laptop / Guest Share Link (Public HTTPS)
         │  HTTPS :443 (Auto Let's Encrypt TLS via Caddy 2.9)
         │  (HTTP :80 ACME challenge + immediate HTTPS redirect)
         ▼
  ┌─────────────────────────────────────────────────────────────────────────┐
  │  AWS VPC (il-central-1a) • Elastic IP • Hardened Security Group         │
  │  Ingress: TCP 80 & 443 ONLY (SSH 22 & Postgres 5432 permanently closed) │
  │  Egress:  Scoped ports only (443, 80, 53, 123, optional 41641)          │
  │  ┌───────────────────────────────────────────────────────────────────┐  │
  │  │  EC2 Graviton ARM64 (Ubuntu 24.04 LTS, IMDSv2 Required)           │  │
  │  │  dev: t4g.micro (10 GB pgdata) | prod: t4g.small (30 GB pgdata)   │  │
  │  │                                                                   │  │
  │  │  [Caddy 2.9 :80/:443] ──────────────▶ [FastAPI :8000]             │  │
  │  │    ▲  (Internal 127.0.0.1:8080 for          │                     │  │
  │  │    │   healthchecks & SSM fallback;         ▼                     │  │
  │  │    │   optional Tailscale sidecar)    [PostgreSQL 17]             │  │
  │  │                                             │                     │  │
  │  │                                 Persistent EBS gp3 volume         │  │
  │  │                                  /mnt/pgdata (encrypted)          │  │
  │  └───────────────────────────────────────────────────────────────────┘  │
  │           │                                           │                 │
  │           │ Pull linux/arm64 image                    │ Daily pg_dump   │
  │           ▼                                           ▼                 │
  │     [Amazon ECR]                              [Private S3 Backups]      │
  │   (keep last 5 tags)                        (AES-256, 14d/30d expiry)   │
  └─────────────────────────────────────────────────────────────────────────┘
```

### Key Features

- **5-Language Native UI (Hebrew RTL + English + Russian + French + Spanish)**: Language picker on both the login screen and header, synced per user in PostgreSQL, covering all UI views, **193 unique pre-defined preset items** (titles & notes), localized starter Master Lists, guest shared links, locale-aware clocks (`Auto / 24h / 12h`), and default currency (`Auto / USD / ILS / EUR / GBP`). *(Admin/Ops Console remains English-only.)*
- **Nordic Field Guide (Light) + Obsidian Graphite (Dark) PWA**: Warm daylight-first Light Mode and matte Obsidian Dark Mode with a 12-segment LED readiness bar, editorial typography (`Fraunces` + `Inter`/`Heebo`/`Rubik`), offline Service Worker caching, and an app-accurate 50/50 split login/signup screen.
- **Calm 4-Tab Navigation (`Active Trip · Shopping · My Lists · Templates`)**:
  - **100%-Packed Category Visualization**: Completed categories & traveler chips switch to Forest Sage (Light) / Emerald (Dark) with `✓`, mini progress bars, and smart **auto-collapse** (collapses once 100% packed, stays expanded while filtering/searching, and auto-reopens if unchecked).
  - **Trips & Past Trips + 2+ Skip Nudge inside `My Lists`**: View active/past trips with 1-tap `Open` and `Reuse`, inline `Next time...` household memory notes, warm trip counter, and a quiet pruning nudge when an item is skipped 2+ times across trips.
- **Family, Multi-Person & Smart Prep Workflows**:
  - Per-trip **Travelers** roster (with saved household profile for future trips) and per-person color dots.
  - **Smart Quantities & Partial Packing**: Inline `- 3/5 +` steppers so parents can pack across multiple sessions without losing progress.
  - **Auto-Scale Quantities by Nights**: Scale clothing/consumables automatically from trip dates with a **midway laundry toggle**, **`+2` kid spill buffer**, optional skip-already-packed guard, per-traveler scope, and editable preview before applying.
  - **Bag & Timing Tags + Optional Named Bags**: `Carry-on / Daypack`, `Checked Suitcase`, `Car`, `Stroller / Gear`, and `Morning Of`, plus **custom named bags per trip** (with 1-tap *"A suitcase per family member"*) shown in dropdowns, `By Bag` view, guest links, and PDF/CSV exports.
  - **Inline `★` Essentials** *(mutually exclusive with `Not Needed`)*, **4 View Modes** (`By Category`, `By Person`, `By Bag / Timing`, `List Order`), and **`Hide packed`** filter.
- **Dedicated Shopping (`To Buy` / `קניות`) Page**: Orthogonal `Bought ≠ Packed` errand workflow grouped by Store (`Pharmacy`, `Electronics`, `Outdoor & Gear`, `Supermarket`, `Clothing`, `Baby & Kids`, plus custom stores) or Category — with In-store vs. Online shipping deadline alerts, unit prices, multi-currency totals, and 1-tap `Mark as packed`.
- **Leave Home Check & Hotel Room Check, Local Clock & Laundry Tracker**:
  - **2-Mode Sweep Modal (`Leaving Home | Hotel Room Check`)**: Pre-departure home sweep (5 zones / 13 tasks in 5 languages + persistent custom household reminders) alongside the guided return-trip hotel room check (`Outlets & Chargers`, `Beds & Nightstands`, `Bathroom`, `Closet & Entryway`, `Fridge & Minibar`, `Safe & Documents`, `Borrowed / To Return`, plus return-only trip purchases).
  - Live **Trip / Hotel Clock** with timezone switcher and wall-clock **Checkout Countdown** (60m / 15m browser reminders).
  - Full **Hotel & External Laundry** tracking (tickets, piece counts, payment status, checkout-conflict alerts, and locked rows until returned).
- **No-Login Guest Check-Off Links (`/s/{token}`) & Unified Share / Export**:
  - Generate 192-bit expiring (14-day), revocable links scoped to a specific traveler, bag, essentials, or store — letting a partner or family member check off items and edit quantities/notes live with **zero login** (with clean absolute-URL WhatsApp / Open Graph previews).
  - Unified **Share** dropdown on both Active Trip and Shopping: **Copy live link**, **Native Share (iMessage/SMS)**, **WhatsApp**, **Copy checklist**, **Print / Save as PDF** (ink-saving 2-column layout with colored traveler tags), and **Download CSV (Excel)** (UTF-8 BOM + formula-injection safe).
- **2-Layer "Master List → Active Trip" + Composable Travel & Everyday Templates**:
  - Reusable **My Lists** with optional sync-back, **Templates** composer (`13` Core items + `6` Travel Activity modules + **`5` Everyday Family Outings** [`Pool Afternoon`, `Beach Day`, `Sleepover`, `Summer Camp`, `ER Go-Bag`] + `5` Demographic/Kids modules), **Custom Categories**, lazy built-in gear categories (`ski_gear`, `beach_gear`, `baby_gear`), and a **2-Mode `+ Add Item`** panel (`Custom Item` with live autocomplete | `From Pre-Defined Lists` bulk picker).
- **Multi-User Auth, Public Edge Hardening & 404-Cloaked Ops Console**:
  - Argon2id password hashing + `HttpOnly` JWT cookies (`ALLOW_PUBLIC_SIGNUP=true` by default with 4-field **Create Account** form, localized starter workspace, and IP rate limiting; can be toggled to invite-only via SSM).
  - FastAPI OpenAPI docs (`/docs`, `/redoc`, `/openapi.json`) automatically return `404` on AWS `dev`/`prod`; non-prod serves `X-Robots-Tag: noindex, nofollow` and `/robots.txt` (`Disallow: /`) to prevent search-engine indexing.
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
│   ├── pytest.ini                 # Pytest pythonpath configuration
│   ├── migrations/                # Alembic migrations (0001_initial_schema .. 0014_named_bags)
│   ├── app/
│   │   ├── main.py                # REST API: auth, trips, scale-quantities, bags, items, shopping, laundry, share links, feedback, ops
│   │   ├── auth.py                # Argon2id + PyJWT HttpOnly cookie auth + RBAC + signup rate limiting
│   │   ├── models.py              # User, Trip, ChecklistItem, MasterList, LaundryBatch, ShoppingItem, Feedback, TripShareLink, PackingEvent
│   │   ├── presets.py             # 193 unique presets (13 core + 6 travel + 5 everyday + 5 demographic modules) in 5 languages
│   │   ├── schemas.py             # Pydantic v2 validation schemas
│   │   ├── seed.py                # Initial admin bootstrap + 5-language starter workspace seeding
│   │   ├── config.py              # Pydantic Settings
│   │   └── database.py            # SQLAlchemy 2.0 session engine
│   └── tests/test_api.py          # Pytest integration suite (workflows, family qty, auto-scale, named bags, share links, FR/ES presets)
├── frontend/
│   ├── index.html                 # Main PWA: Login/Signup, Active Trip, Shopping, My Lists, Templates, Room/Home Check, Feedback
│   ├── i18n-extra.js              # French (fr) & Spanish (es) full UI language packs
│   ├── features-family.js         # Auto-Scale Quantities modal, Leave Home Check, Everyday Templates UI
│   ├── shared.html                # Standalone no-login guest check-off page (/s/{token}, 5 languages, noindex)
│   ├── ops_console.html           # 404-cloaked Admin Operations, Users, Telemetry & Feedback Inbox (English-only)
│   ├── manifest.webmanifest       # Home-screen installable PWA manifest
│   ├── sw.js                      # Offline shell Service Worker
│   └── icons/                     # icon.svg, logo.svg, icon-192.png, icon-512.png
├── deploy/
│   ├── docker-compose.yml         # Production EC2 stack (Postgres 17 + FastAPI + Caddy 2.9 + optional Tailscale)
│   ├── docker-compose.local.yml   # Local Docker stack (http://localhost:8080)
│   ├── Caddyfile                  # Auto-HTTPS reverse proxy + HSTS/security headers + PWA no-cache + internal :8080
│   ├── tailscale/serve.json       # Optional Auto-HTTPS Tailscale Serve proxy to Caddy
│   └── scripts/
│       ├── backup_pg.sh           # Daily pg_dump -Fc -> AES-256 S3 upload
│       └── deploy_ec2.sh          # Idempotent zero-SSH SSM deploy + pgdata ownership + caddy reload + healthcheck
└── infra/
    ├── bootstrap/                 # One-time setup: S3 remote state bucket + GitHub OIDC provider + Terraform role
    ├── environments/
    │   ├── dev.tfvars             # dev config (t4g.micro, 10.20.0.0/16, public HTTPS, 14d backups, $15 budget)
    │   └── prod.tfvars            # prod config (t4g.small, 10.30.0.0/16, public HTTPS, 30d backups, $30 budget)
    ├── versions.tf / backend.tf / providers.tf / variables.tf
    ├── network.tf                 # Lightweight VPC + pinned AZ + Elastic IP + 80/443-only SG + scoped egress
    ├── storage_ecr.tf             # Private immutable ECR + encrypted, versioned S3 backup bucket
    ├── ssm_parameters.tf          # SSM Parameter Store secrets & PUBLIC_SITE (/setandzip/{env}/*)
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
Open **http://localhost:8080** and sign in with the default local admin credentials from `.env.example` (or create a new account):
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
python -m pytest -v
```

---

## 2. Multi-Environment (`dev` & `prod`) AWS Bootstrap (`il-central-1`)

This repository maintains **strictly isolated `dev` and `prod` environments** from a single DRY Terraform codebase (see [docs/AWS_INFRASTRUCTURE.md](docs/AWS_INFRASTRUCTURE.md) for detailed diagrams and IAM policies):

| Aspect | `dev` branch → `dev` env | `prod` branch → `prod` env |
| :--- | :--- | :--- |
| **Terraform State Key** | `setandzip/dev/terraform.tfstate` | `setandzip/prod/terraform.tfstate` |
| **Terraform Vars File** | `infra/environments/dev.tfvars` (`t4g.micro`, 15 GB root + 10 GB pgdata) | `infra/environments/prod.tfvars` (`t4g.small`, 25 GB root + 30 GB pgdata) |
| **VPC CIDR** | `10.20.0.0/16` (`il-central-1a`) | `10.30.0.0/16` (`il-central-1a`) |
| **Public HTTPS URL** | `https://setandzip-dev-<eip>.sslip.io` (or custom `public_domain`) | `https://setandzip.com` (via `public_domain` + EIP DNS `A` record) |
| **SSM Secret Prefix** | `/setandzip/dev/*` | `/setandzip/prod/*` |
| **ECR Repository** | `setandzip-dev-app` | `setandzip-prod-app` |
| **Monthly Budget Cap** | `$15 / month` | `$30 / month` |
| **GitHub Environment** | `dev` | `prod` (manual approval gate recommended) |

### Step 1 — One-Time Bootstrap: Remote State Bucket & GitHub OIDC Provider
```bash
cd infra/bootstrap
terraform init
terraform apply
```
*(If your AWS account already has the `token.actions.githubusercontent.com` OIDC provider, run `terraform apply -var="create_oidc_provider=false"`. Note: GitHub may emit ID-pinned OIDC `sub` claims; both `infra/bootstrap/main.tf` and `infra/iam_oidc.tf` support standard and ID-pinned claim formats.)*

Note `tfstate_bucket_name` and `gha_terraform_role_arn`.

### Step 2 — Provision `dev` Infrastructure (and `prod` when ready)
Once Step 4 GitHub secrets/variables are set, you can provision directly via GitHub Actions (`terraform.yml` on push or `workflow_dispatch`), or locally:
```bash
cd ../

# Provision DEV
terraform init -reconfigure \
  -backend-config="bucket=<tfstate_bucket_name>" \
  -backend-config="key=setandzip/dev/terraform.tfstate"
terraform apply -var-file="environments/dev.tfvars"

# Provision PROD (completely separate VPC, EC2, EIP, EBS DB, ECR, S3 backups & OIDC role)
terraform init -reconfigure \
  -backend-config="bucket=<tfstate_bucket_name>" \
  -backend-config="key=setandzip/prod/terraform.tfstate"
terraform apply -var-file="environments/prod.tfvars"
```
Note `ec2_instance_id`, `ecr_repository_name`, `gha_deploy_role_arn`, `public_ip`, and `public_https_url` for **each** environment.

### Step 3 — Set Environment Secrets in AWS SSM Parameter Store
Replace `<ENV>` with `dev` (and later `prod`). `POSTGRES_PASSWORD`, `JWT_SECRET`, `ADMIN_PORTAL_SLUG`, and `PUBLIC_SITE` are auto-managed by Terraform:
```bash
# 1. Set your Admin email & strong password
aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/setandzip/<ENV>/ADMIN_EMAIL" --value "your-email@example.com"

aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/setandzip/<ENV>/ADMIN_PASSWORD" --value "YourStrongAdminPassword!"

# 2. Enforce Secure cookies when serving over Public HTTPS (or Tailscale HTTPS)
aws ssm put-parameter --region il-central-1 --overwrite --type String \
  --name "/setandzip/<ENV>/COOKIE_SECURE" --value "true"

# 3. Optional: Tailscale auth key (only needed if you also want private tailnet access)
aws ssm put-parameter --region il-central-1 --overwrite --type SecureString \
  --name "/setandzip/<ENV>/TS_AUTHKEY" --value "tskey-auth-xxxxxxxxxxxx"

# Optional: Read your auto-generated 404-cloaked Ops Console slug & Public HTTPS hostname
aws ssm get-parameter --region il-central-1 --with-decryption \
  --name "/setandzip/<ENV>/ADMIN_PORTAL_SLUG" --query "Parameter.Value" --output text

aws ssm get-parameter --region il-central-1 \
  --name "/setandzip/<ENV>/PUBLIC_SITE" --query "Parameter.Value" --output text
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
- Work on `dev` (or PRs into `dev`):
  - Changes under `infra/**` trigger `.github/workflows/terraform.yml` (`fmt`, `validate`, Checkov scan, `plan`, and `apply` on `dev`).
  - Changes under `backend/**`, `frontend/**`, or `deploy/**` trigger `.github/workflows/deploy-stack.yml` (`python -m pytest -v`, ARM64 Buildx push with immutable tag `{env}-{sha}-{run}-{attempt}` to ECR, and zero-SSH SSM deploy to EC2).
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
