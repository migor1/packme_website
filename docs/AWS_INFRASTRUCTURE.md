# SetAndZip — AWS & Infrastructure Architecture Guide

> **Region:** `il-central-1` (Tel Aviv)  
> **Environments:** Isolated `dev` (`10.20.0.0/16`) and `prod` (`10.30.0.0/16`)  
> **Operating Model:** Zero-Inbound Network · Zero-SSH Operations · Graviton ARM64 · GitHub Actions OIDC

---

## 1. Executive Summary & Core Design Principles

**SetAndZip** is deployed on AWS using a lean, security-first, FinOps-optimized single-node architecture per environment (`dev` and `prod`). Instead of paying for managed NAT Gateways, Application Load Balancers, or RDS instances during private rollout and early growth, SetAndZip delivers production-grade durability, isolation, and automated delivery for **~$13/month in `dev`** and **~$25–30/month in `prod`**:

| Principle | How It Is Enforced in SetAndZip |
| :--- | :--- |
| **Zero-Inbound Attack Surface** | EC2 sits in a public subnet for free outbound internet access (ECR, SSM, S3, Tailscale), while its Security Group enforces **zero inbound rules** — no SSH (`22`), no HTTP (`80`), no HTTPS (`443`), and no PostgreSQL (`5432`) exposed to the public internet. |
| **Zero-SSH Operations** | No EC2 key pairs exist. Deployments and maintenance run exclusively via **AWS Systems Manager (SSM)** (`SendCommand` / `Session Manager`) using short-lived **GitHub Actions OIDC** credentials. |
| **Zero Static AWS Credentials** | GitHub Actions authenticates to AWS via OIDC federation (`token.actions.githubusercontent.com`), scoped tightly by repository, branch, and GitHub Environment. |
| **Compute / Data Separation** | PostgreSQL 17 data lives on a dedicated, encrypted **EBS `gp3` volume** (`/mnt/pgdata`) marked `prevent_destroy = true`, completely decoupled from the ephemeral EC2 root volume and backed up daily to encrypted S3. |
| **Graviton ARM64 Efficiency** | Compute runs on `t4g.micro` (`dev`) / `t4g.small` (`prod`) Ubuntu 24.04 ARM64 hosts, paired with native `linux/arm64` Docker images built via Buildx + QEMU and stored in immutable Amazon ECR repositories. |
| **Full Environment Isolation** | `dev` and `prod` use separate VPCs, subnets, EC2 hosts, EBS volumes, ECR repos, S3 backup buckets, SSM parameter prefixes (`/setandzip/dev/*` vs. `/setandzip/prod/*`), IAM deploy roles, and Terraform remote state keys. |

---

## 2. High-Level AWS Architecture

```mermaid
flowchart TD
    subgraph External["Users & CI/CD"]
        USER["End Users & Admin\n(Browser / PWA)"]
        GHA["GitHub Actions\n(OIDC Federation)"]
    end

    subgraph AWSAccount["AWS Account (il-central-1)"]
        subgraph SharedServices["Control Plane & Shared Bootstrap"]
            OIDC["IAM OIDC Provider\ntoken.actions.githubusercontent.com"]
            TFSTATE["S3 Remote State Bucket\nsetandzip-tfstate-ACCOUNT-il-central-1\n(Native S3 Lockfile + TLS-Only)"]
            TFRole["IAM Role\ngha-setandzip-terraform-role"]
            BUDGET["AWS Budgets\n80% Actual / 100% Forecast Alerts"]
        end

        subgraph EnvServices["Environment Managed Services (dev / prod)"]
            DeployRole["IAM Role\ngha-setandzip-ENV-deploy-role"]
            ECR["Amazon ECR (Private)\nsetandzip-ENV-app\n(IMMUTABLE, Scan-on-Push, Keep 5)"]
            SSM["SSM Parameter Store\n/setandzip/ENV/*\n(SecureString Secrets)"]
            S3BK["S3 Backup Bucket\nsetandzip-ENV-pgbackups-ACCOUNT\n(AES-256, Versioned, Lifecycle)"]
        end

        subgraph VPC["VPC (dev: 10.20.0.0/16 | prod: 10.30.0.0/16)"]
            IGW["Internet Gateway\n(Outbound Only — No NAT Cost)"]
            subgraph Subnet["Public Subnet (Single AZ)"]
                subgraph SG["Zero-Inbound Security Group (0 Ingress, All Egress)"]
                    subgraph EC2["EC2 Graviton ARM64 (Ubuntu 24.04, IMDSv2 Required)"]
                        subgraph Docker["Docker Compose (internal bridge network)"]
                            TS["tailscale container\n(Userspace WireGuard + Serve :443)"]
                            CADDY["caddy:2.9-alpine\n(:80 internal + 127.0.0.1:8080)"]
                            APP["SetAndZip Backend Container\nFastAPI + Alembic + Frontend Assets\n(non-root appuser :8000)"]
                            PG["postgres:17-alpine\n(shared_buffers=128MB, max_conn=40)"]
                        end
                        CRON["systemd Timer\n03:15 UTC Daily pg_dump"]
                    end
                    EBS["Persistent EBS gp3 Volume\nEncrypted · /mnt/pgdata\n(prevent_destroy = true)"]
                end
            end
        end
    end

    USER -- "Private HTTPS (:443)\nover Tailscale Tailnet" --> TS
    USER -. "Fallback: SSM Port Forward\n(localhost:8080)" .-> CADDY
    TS --> CADDY
    CADDY --> APP
    APP --> PG
    PG --- EBS

    GHA -- "OIDC AssumeRole" --> OIDC
    OIDC --> TFRole
    OIDC --> DeployRole
    TFRole --> TFSTATE
    DeployRole -- "Push linux/arm64 Image" --> ECR
    DeployRole -- "SSM SendCommand (Zero-SSH)" --> EC2

    EC2 -- "Outbound via IGW" --> IGW
    IGW --> ECR
    IGW --> SSM
    CRON -- "AES-256 pg_dump -Fc" --> S3BK
    EC2 -- "Pull Secrets at Boot/Deploy" --> SSM
```

---

## 3. Environment Comparison (`dev` vs. `prod`)

Configured via [`infra/environments/dev.tfvars`](../infra/environments/dev.tfvars) and [`infra/environments/prod.tfvars`](../infra/environments/prod.tfvars):

| Dimension | `dev` Environment | `prod` Environment |
| :--- | :--- | :--- |
| **Source Branch** | `dev` | `prod` |
| **AWS Region** | `il-central-1` | `il-central-1` |
| **VPC CIDR / Subnet** | `10.20.0.0/16` / `10.20.1.0/24` | `10.30.0.0/16` / `10.30.1.0/24` |
| **EC2 Instance Type** | `t4g.micro` (2 vCPU, 1 GiB RAM + 1 GB swap) | `t4g.small` (2 vCPU, 2 GiB RAM + 1 GB swap) |
| **Root EBS (`gp3`, encrypted)** | `15 GB` (`delete_on_termination = true`) | `25 GB` (`delete_on_termination = true`) |
| **PG Data EBS (`gp3`, encrypted)** | `10 GB` (`prevent_destroy = true`) | `30 GB` (`prevent_destroy = true`) |
| **S3 Backup Retention** | `14 days` (7 days noncurrent) | `30 days` (7 days noncurrent) |
| **ECR Retention Policy** | Keep latest `5` images (`IMMUTABLE` tags) | Keep latest `5` images (`IMMUTABLE` tags) |
| **SSM Parameter Prefix** | `/setandzip/dev/*` | `/setandzip/prod/*` |
| **Tailscale Hostname** | `setandzip-dev` | `setandzip-prod` |
| **Cookie Secure Default** | `false` (allows SSM HTTP fallback in dev) | `true` (strict HTTPS-only session cookies) |
| **Public Self-Signup** | `false` (admin-provisioned private access) | `false` (flipped to `true` at public launch) |
| **Terraform State Key** | `setandzip/dev/terraform.tfstate` | `setandzip/prod/terraform.tfstate` |
| **AWS Budget Alert Cap** | `$15 / month` | `$30 / month` |
| **GitHub Approval Gate** | Automatic on deploy (Terraform push temporarily paused for testing) | Manual GitHub Environment approval recommended |

---

## 4. Infrastructure Component Deep-Dive

### 4.1 Network Layer (`infra/network.tf`)
- **Single-AZ Public Subnet + IGW**: Avoids the ~$32/month fixed cost of an AWS NAT Gateway while still granting EC2 outbound access to ECR, SSM endpoints, S3, Ubuntu apt repositories, and Tailscale DERP relays.
- **Zero-Inbound Security Group (`setandzip-{env}-zero-inbound-sg`)**:
  - **Ingress**: **None** (0 rules). Any unsolicited packet from the public internet to the EC2 public IP is dropped at the AWS hypervisor level.
  - **Egress**: `0.0.0.0/0` all protocols (required for HTTPS/DNS/WireGuard outbound tunnels).

### 4.2 Compute & Persistent Storage (`infra/compute_db.tf`)
- **AMI**: Dynamically selects the latest Canonical Ubuntu 24.04 LTS (`noble`) ARM64 `gp3` image (`owners = ["099720109477"]`).
- **IMDSv2 Enforced**: `http_tokens = "required"` with `http_put_response_hop_limit = 2` (prevents SSRF credential theft while allowing local containerized agents if needed).
- **Decoupled PostgreSQL Volume**: Dedicated EBS `gp3` volume attached at `/dev/sdf` and mounted via persistent NVMe serial ID (`/dev/disk/by-id/nvme-Amazon_Elastic_Block_Store_<vol_id>`) onto `/mnt/pgdata`.
  - Protected by `lifecycle { prevent_destroy = true }`.
  - `user_data_replace_on_change = false` prevents accidental instance replacements when editing bootstrap templates.

### 4.3 Container Runtime Stack (`deploy/docker-compose.yml` & `backend/Dockerfile`)
All four services communicate strictly over an isolated Docker bridge network (`internal`):

1. **`db` (`postgres:17-alpine`)**:
   - Tuned for compact Graviton RAM (`shared_buffers=128MB`, `max_connections=40`, `work_mem=4MB`).
   - Persists data at `/mnt/pgdata/postgres` (`PGDATA=/var/lib/postgresql/data/pgdata`).
   - Verified via `pg_isready` healthcheck before `backend` starts.
2. **`backend` (Private ECR ARM64 image)**:
   - Built from `python:3.12-slim`, runs as non-root `appuser`, bundles `backend/app`, `backend/migrations` (Alembic 0001–0013), and `frontend/` static assets (`index.html`, `i18n-extra.js`, `shared.html`, `ops_console.html`, `sw.js`, `manifest.webmanifest`, `icons/`).
   - Startup command runs `alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'`.
   - Self-monitors via Docker `HEALTHCHECK` hitting `http://127.0.0.1:8000/api/health`.
3. **`caddy` (`caddy:2.9-alpine`)**:
   - Reverse proxies `/` to `backend:8000` with `gzip`/`zstd` compression and hardened security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, `-Server`).
   - Sets `Cache-Control: no-cache, must-revalidate` on PWA shell entrypoints (`/`, `/index.html`, `/sw.js`, `/manifest.webmanifest`).
   - Binds host port **strictly to loopback** (`127.0.0.1:8080:80`) for zero-public-port SSM port forwarding.
4. **`tailscale` (`tailscale/tailscale:stable`, profile `tailscale`)**:
   - Runs in userspace mode (`TS_USERSPACE=true`) with persistent state in named volume `tailscale_state`.
   - Uses `deploy/tailscale/serve.json` to terminate automatic Let's Encrypt TLS on `:443` for `https://setandzip-{env}.<tailnet>.ts.net` and proxy internally to `http://caddy:80`.
   - Only activates when `TS_AUTHKEY` in SSM is replaced with a real key (otherwise the stack still runs cleanly with SSM port-forwarding fallback).

### 4.4 Secrets & Configuration (`infra/ssm_parameters.tf`)
All secrets are stored in **AWS SSM Parameter Store** under `/setandzip/{env}/` with `lifecycle { ignore_changes = [value] }` so out-of-band secret rotation never triggers Terraform drift:

| Parameter Path | Type | Provisioning | Purpose |
| :--- | :--- | :--- | :--- |
| `/setandzip/{env}/POSTGRES_PASSWORD` | `SecureString` | Auto-generated (`random_password`, 32 chars) | PostgreSQL 17 password |
| `/setandzip/{env}/JWT_SECRET` | `SecureString` | Auto-generated (`random_password`, 48 chars) | HMAC signing key for HttpOnly JWT session cookies |
| `/setandzip/{env}/ADMIN_PORTAL_SLUG` | `SecureString` | Auto-generated (`ops-<12 random chars>`) | Secret non-obvious URL path for the 404-cloaked Ops Console |
| `/setandzip/{env}/ADMIN_EMAIL` | `SecureString` | Placeholder → updated via AWS CLI/Console | Initial admin login email |
| `/setandzip/{env}/ADMIN_PASSWORD` | `SecureString` | Placeholder → updated via AWS CLI/Console | Initial admin login password |
| `/setandzip/{env}/TS_AUTHKEY` | `SecureString` | Placeholder → updated via AWS CLI/Console | Tailscale reusable auth key |
| `/setandzip/{env}/COOKIE_SECURE` | `String` | `false` (`dev`) / `true` (`prod`) | Enforce `Secure` attribute on auth cookies |
| `/setandzip/{env}/ALLOW_PUBLIC_SIGNUP` | `String` | `false` by default | Toggle open user registration vs. invite/admin-only |

### 4.5 Container Registry, Backups & FinOps (`infra/storage_ecr.tf`, `infra/budgets.tf`)
- **Amazon ECR (`setandzip-{env}-app`)**: Private repository, `IMMUTABLE` image tags (`{env}-{git_sha}`), AES-256 encryption, `scan_on_push = true`, lifecycle policy expiring images beyond the **5 most recent**.
- **S3 Backups (`setandzip-{env}-pgbackups-{account_id}`)**: Public access fully blocked, versioning enabled, AES-256 server-side encryption, bucket policy denying any non-TLS (`aws:SecureTransport = false`) request, lifecycle rule expiring dumps after `14` (`dev`) / `30` (`prod`) days and noncurrent versions after `7` days.
- **AWS Budgets**: Sends email alerts at **80% actual** spend and **100% forecasted** spend against the monthly cap (`$15` dev / `$30` prod) whenever `budget_alert_email` is configured.

---

## 5. End-to-End Operational Flows

### Flow 1 — One-Time Account Bootstrap (`infra/bootstrap/`)

Executed **once locally** with admin AWS credentials before enabling GitHub Actions pipelines.

```mermaid
flowchart LR
    DEV["Engineer Workstation\n(Local AWS Admin Creds)"] --> INIT["terraform apply\n(infra/bootstrap/)"]
    INIT --> S3["Create S3 State Bucket\nsetandzip-tfstate-ACCOUNT-il-central-1\n(Versioned, AES-256, TLS-Only, prevent_destroy)"]
    INIT --> OIDC["Register GitHub OIDC Provider\ntoken.actions.githubusercontent.com"]
    INIT --> ROLE["Create gha-setandzip-terraform-role\n(Scoped to migor1/packme_website)"]
    ROLE --> GH["Store Role ARN & Bucket Name\nin GitHub Secrets / Variables"]
```

- Uses Terraform 1.10+ **native S3 state locking** (`use_lockfile = true` in `infra/backend.tf`) — eliminating the need for a DynamoDB lock table.

---

### Flow 2 — Infrastructure CI/CD Pipeline (`.github/workflows/terraform.yml`)

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant GH as GitHub Actions (terraform.yml)
    participant AWS as AWS OIDC + S3 State
    participant Infra as AWS Resources (il-central-1)

    Dev->>GH: Open PR or Push to prod (or workflow_dispatch for dev/prod)
    GH->>GH: detect-env (resolves dev or prod)
    GH->>GH: terraform fmt -check -recursive
    GH->>AWS: Assume gha-setandzip-terraform-role via OIDC
    GH->>AWS: terraform init (key=setandzip/ENV/terraform.tfstate)
    GH->>GH: terraform validate + Checkov IaC security scan
    GH->>AWS: terraform plan -var-file=environments/ENV.tfvars -out=tfplan

    alt Pull Request
        GH->>Dev: Post Terraform Plan as PR comment (no apply)
    else Push / Manual Dispatch
        GH->>GH: Upload tfplan artifact (1-day retention)
        GH->>GH: Wait for GitHub Environment gate (prod approval)
        GH->>AWS: terraform apply -auto-approve tfplan
        AWS->>Infra: Reconcile VPC, SG, EC2, EBS, ECR, S3, SSM, IAM, Budgets
    end
```

> **Note on `dev` trigger:** Push-to-`dev` in `.github/workflows/terraform.yml` is intentionally commented out while active local testing is underway so pushes don't trigger unintended provisioning. Use `workflow_dispatch` (`environment: dev`) for manual `dev` runs, and uncomment `- dev` under `push.branches` once `dev` is provisioned and ready for automated applies.

---

### Flow 3 — EC2 First-Boot Provisioning (`infra/templates/user_data.sh.tftpl`)

Runs automatically via cloud-init on a freshly launched EC2 instance (and is safe on instance replacement):

```mermaid
flowchart TD
    BOOT["EC2 Instance Boot\n(Ubuntu 24.04 ARM64)"] --> SWAP["1. Create 1 GB /swapfile\n(swappiness=10, OOM guard for t4g.micro)"]
    SWAP --> PKGS["2. Install Docker Engine, Compose Plugin,\nAWS CLI v2 (aarch64), jq, unzip"]
    PKGS --> WAIT["3. Poll NVMe symlink by EBS Volume ID\n/dev/disk/by-id/nvme-... (up to 120s)"]
    WAIT --> CHECK{"blkid detects\nexisting filesystem?"}
    CHECK -- "No (First Provision)" --> MKFS["Format ext4 on EBS volume"]
    CHECK -- "Yes (Instance Replaced)" --> KEEP["Preserve existing PostgreSQL data!"]
    MKFS --> MOUNT["4. Add UUID to /etc/fstab &\nmount at /mnt/pgdata (chmod 700 postgres/)"]
    KEEP --> MOUNT
    MOUNT --> FILES["5. Decode base64 deploy configs into /opt/setandzip/deploy/\n(docker-compose.yml, Caddyfile, serve.json, scripts)"]
    FILES --> SYNC["6. Install & run /usr/local/bin/setandzip-sync-env.sh\nPull /setandzip/ENV/* from SSM -> chmod 600 /opt/setandzip/.env"]
    SYNC --> TIMER["7. Enable systemd timer setandzip-pg-backup.timer\n(Daily 03:15 UTC + up to 5m jitter)"]
    TIMER --> READY["Host Ready for First Zero-SSH SSM Deploy"]
```

---

### Flow 4 — Application Build & Zero-SSH Deployment (`.github/workflows/deploy-stack.yml` + `deploy_ec2.sh`)

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant GH as GitHub Actions (deploy-stack.yml)
    participant ECR as Amazon ECR (Private)
    participant SSM as AWS SSM (Run Command)
    participant EC2 as EC2 Host (SetAndZip)

    Dev->>GH: Push to dev/prod (backend/**, frontend/**, deploy/**)
    GH->>GH: detect-env + Run pytest -v (Python 3.12)
    Note over GH: Pipeline aborts immediately if any API test fails

    GH->>ECR: OIDC login via gha-setandzip-ENV-deploy-role
    GH->>ECR: Buildx + QEMU build linux/arm64 & push tag ENV-SHA
    GH->>SSM: aws ssm send-command (AWS-RunShellScript) to EC2_INSTANCE_ID
    SSM->>EC2: Decode updated docker-compose, Caddyfile, serve.json & scripts
    EC2->>EC2: setandzip-sync-env.sh refreshes /opt/setandzip/.env from SSM
    EC2->>ECR: docker login & docker compose pull backend
    EC2->>EC2: docker compose up -d --remove-orphans (enables tailscale profile if TS_AUTHKEY set)
    Note over EC2: Container entrypoint runs alembic upgrade head before Uvicorn starts
    EC2->>EC2: Poll http://127.0.0.1:8080/api/health (up to 60s)
    EC2-->>SSM: Exit 0 (prune dangling images) or Exit 1 (dump last 50 log lines)
    SSM-->>GH: Poll get-command-invocation until Success / Failed
```

---

### Flow 5 — Runtime Request, Auth & Access Paths

```mermaid
flowchart LR
    subgraph Primary["Primary Private Path (Tailnet Users)"]
        U1["User / Admin Device\n(Connected to Tailscale)"] --> TS["Tailscale Container\nHTTPS :443 (Auto TLS)\nsetandzip-ENV.tailnet.ts.net"]
    end

    subgraph Fallback["Zero-Public-Port Operator Fallback"]
        U2["Operator Laptop\n(aws ssm start-session)"] --> SSMTUN["SSM Port Forward\nlocalhost:8080 -> 127.0.0.1:8080"]
    end

    TS --> CADDY["Caddy 2.9\n(Compression + Security Headers\n+ PWA no-cache)"]
    SSMTUN --> CADDY

    CADDY --> FASTAPI["FastAPI + Uvicorn (:8000)"]

    FASTAPI --> SPA["Static PWA Assets\n/, /i18n-extra.js, /sw.js"]
    FASTAPI --> API["Authenticated REST API\n/api/* (HttpOnly JWT Cookie)"]
    FASTAPI --> SHARE["No-Login Guest Links\n/s/{token} & /api/shared/{token}\n(192-bit token, 14d expiry, noindex)"]
    FASTAPI --> OPS["404-Cloaked Ops Console\n/{ADMIN_PORTAL_SLUG} & /api/ops/*\n(Admin role required; 404 otherwise)"]

    API --> DB[("PostgreSQL 17\n/mnt/pgdata/postgres")]
    SHARE --> DB
    OPS --> DB
```

**Security Highlights at the Application Edge:**
- **Session Auth**: HttpOnly JWT cookie (`SameSite=Lax`, `Secure=true` in `prod`), signed with the 48-character SSM `JWT_SECRET`.
- **Ops Cloaking**: Requests to `/admin`, `/admin.html`, wrong portal slugs, or non-admin sessions hitting `/{ADMIN_PORTAL_SLUG}` receive an identical `HTTP 404` response with `Cache-Control: no-store` and `X-Robots-Tag: noindex`.
- **Scoped Guest Links (`/s/{token}`)**: 192-bit random URL-safe tokens scoped strictly to a single trip (and optional traveler/bag/essential or store filter), auto-expiring after 14 days, revocable in 1 click, and served with `noindex, nofollow, noarchive`.

---

### Flow 6 — Automated Daily Backup & Disaster Recovery (`backup_pg.sh`)

```mermaid
sequenceDiagram
    participant Timer as systemd Timer (03:15 UTC)
    participant Script as backup_pg.sh
    participant PG as postgres:17-alpine
    participant S3 as S3 Backup Bucket (AES-256)

    Timer->>Script: Trigger setandzip-pg-backup.service (+0–300s jitter)
    Script->>PG: docker compose exec -T db pg_dump -Fc
    PG-->>Script: Custom-format compressed dump -> /tmp/setandzip-TIMESTAMP.dump
    Script->>Script: Verify dump file is non-empty (trap deletes temp file on EXIT)
    Script->>S3: aws s3 cp --sse AES256 -> s3://BUCKET/pg-backups/setandzip-TIMESTAMP.dump
    Note over S3: Versioned, TLS-only, auto-expires after 14d (dev) / 30d (prod)
```

#### Disaster Recovery Scenarios
1. **EC2 Instance Failure / Replacement (RPO = 0, RTO ~3–5 min)**:
   - Terraform launches a new Graviton EC2 instance and re-attaches the existing encrypted `pgdata` EBS volume (`prevent_destroy = true`).
   - `user_data.sh.tftpl` detects the existing `ext4` filesystem via `blkid`, skips formatting, mounts `/mnt/pgdata`, syncs secrets from SSM, and the next SSM deploy starts containers with **zero data loss**.
2. **Logical Database Corruption / Accidental Deletion (RPO ≤ 24h)**:
   - Connect via `aws ssm start-session --target <instance-id>`.
   - Download the latest verified dump from `s3://setandzip-{env}-pgbackups-{account_id}/pg-backups/`.
   - Restore cleanly via `docker compose exec -T db pg_restore -U setandzip -d setandzip --clean --if-exists < backup.dump`.

---

## 6. Security & IAM Least-Privilege Matrix

| IAM Principal | Trust / Scope | Allowed Actions | Explicit Boundaries |
| :--- | :--- | :--- | :--- |
| **`setandzip-{env}-ec2-role`** | EC2 Service (`ec2.amazonaws.com`) | `AmazonSSMManagedInstanceCore`, `ecr:GetAuthorizationToken`, `ecr:BatchGetImage` / `GetDownloadUrlForLayer` on `setandzip-{env}-app` only, `ssm:GetParameter*` on `/setandzip/{env}/*` only, `s3:PutObject` / `ListBucket` on `pg-backups/*` only | Cannot push to ECR, cannot read other environments' SSM params, cannot delete S3 backups, cannot modify IAM/VPC. |
| **`gha-setandzip-{env}-deploy-role`** | GitHub OIDC (`repo:migor1/packme_website` + matching `environment:{env}` or branch `{env}`) | `ecr:*` upload/read on `setandzip-{env}-app` only, `ssm:SendCommand` **strictly** to `AWS-RunShellScript` + `aws_instance.app.arn`, `ssm:GetCommandInvocation` | Cannot touch Terraform state, cannot read SSM secrets directly, cannot target any other EC2 instance or environment. |
| **`gha-setandzip-terraform-role`** | GitHub OIDC (`repo:migor1/packme_website` PRs + `main`/`dev`/`prod`) | S3 remote state bucket access + AWS resource provisioning (`ec2`, `ecr`, `s3`, `ssm`, `iam`, `budgets`) | Scoped to a single GitHub repository via OIDC `sub` claim; `prod` applies gated by GitHub Environment reviewers. |

---

## 7. FinOps Cost Estimate (Monthly)

| Resource | `dev` (`t4g.micro`) | `prod` (`t4g.small`) | Notes |
| :--- | :---: | :---: | :--- |
| **EC2 Graviton (24/7)** | ~$7.50 | ~$15.00 | On-demand `il-central-1` estimate (`dev` drops to ~$3.50/mo if stopped overnight) |
| **EBS `gp3` (Root + PG Data)** | ~$2.20 (`25 GB`) | ~$4.80 (`55 GB`) | Encrypted `gp3` |
| **Public IPv4 Address** | ~$3.60 | ~$3.60 | AWS public IPv4 hourly charge (eliminates ~$32/mo NAT Gateway) |
| **ECR + S3 Backups + SSM** | < $0.50 | < $1.00 | Lifecycle caps (5 images, 14–30d dumps), Standard SSM parameters free |
| **Tailscale / Caddy TLS** | $0.00 | $0.00 | Free personal/dev tier + automated TLS |
| **Estimated Monthly Total** | **~$13.50 / mo** | **~$24.50 / mo** | Protected by AWS Budgets (`$15` / `$30`) |

---

## 8. Upgrade Path: Going Public (From Private Tailnet to Public Web Launch)

The current infrastructure is built for **private family/beta access** over Tailscale. When you are ready to open **SetAndZip** to the public web (including public `/s/{token}` guest links without requiring recipients to be on Tailscale), the cleanest upgrade path requires minimal Terraform changes:

1. **Public HTTPS Ingress** *(choose one)*:
   - **Lean Option (Lowest Cost, ~$0 extra)**: Point `setandzip.com` (registered at Cloudflare Registrar or Route 53) to an Elastic IP on EC2, open inbound TCP `80`/`443` in the Security Group (keeping `22` and `5432` permanently closed!), and let **Caddy 2.9** automatically issue & renew Let's Encrypt TLS certificates for `setandzip.com`.
   - **Edge-Hardened Option (Recommended for Public Scale)**: Put **Cloudflare** (Full Strict TLS + free WAF/DDoS + edge caching) or **AWS CloudFront + WAF** in front of Caddy / an ALB.
2. **Application & Cache Tweaks**:
   - Add `/i18n-extra.js` to the `@nocache` matcher in [`deploy/Caddyfile`](../deploy/Caddyfile) so language pack updates revalidate immediately alongside `/sw.js` and `/index.html`.
   - Flip `/setandzip/prod/COOKIE_SECURE` → `true` and `/setandzip/prod/ALLOW_PUBLIC_SIGNUP` → `true` in SSM Parameter Store, then trigger a redeploy.
3. **Future Scale Triggers (Only When Needed)**:
   - **> 200 concurrent users or multi-AZ HA needed**: Move PostgreSQL from local Docker + EBS to **Amazon RDS PostgreSQL 17** (with automated PITR) and move the stateless FastAPI container behind an **ALB + ECS Fargate / Auto Scaling EC2**.
   - **Centralized Observability**: Add CloudWatch Agent or lightweight log shipping from Docker `json-file` logs + an external uptime monitor hitting `/api/health`.

---

## 9. Quick Reference — Infrastructure Repository Map

| Path | Responsibility |
| :--- | :--- |
| [`infra/bootstrap/`](../infra/bootstrap/) | One-time S3 state bucket, GitHub OIDC provider, and Terraform CI role |
| [`infra/network.tf`](../infra/network.tf) | VPC, IGW, public subnet, route table, zero-inbound Security Group |
| [`infra/compute_db.tf`](../infra/compute_db.tf) | Graviton ARM64 EC2 instance, IMDSv2 hardening, persistent encrypted `pgdata` EBS volume |
| [`infra/iam_oidc.tf`](../infra/iam_oidc.tf) | Least-privilege EC2 instance profile & per-environment GitHub OIDC deploy role |
| [`infra/storage_ecr.tf`](../infra/storage_ecr.tf) | Immutable private ECR repository + encrypted, versioned, TLS-only S3 backup bucket |
| [`infra/ssm_parameters.tf`](../infra/ssm_parameters.tf) | Auto-generated & managed runtime secrets under `/setandzip/{env}/*` |
| [`infra/budgets.tf`](../infra/budgets.tf) | Monthly AWS FinOps cost alert guardrails |
| [`infra/templates/user_data.sh.tftpl`](../infra/templates/user_data.sh.tftpl) | First-boot host setup, swapfile, EBS mount, `setandzip-sync-env.sh`, backup timer |
| [`deploy/docker-compose.yml`](../deploy/docker-compose.yml) | Production 4-container stack (`db`, `backend`, `caddy`, `tailscale`) |
| [`deploy/Caddyfile`](../deploy/Caddyfile) | Reverse proxy, security headers, compression, PWA cache policy |
| [`deploy/scripts/deploy_ec2.sh`](../deploy/scripts/deploy_ec2.sh) | Idempotent zero-SSH deploy + healthcheck script invoked by SSM |
| [`deploy/scripts/backup_pg.sh`](../deploy/scripts/backup_pg.sh) | Daily encrypted `pg_dump` upload to S3 |
| [`.github/workflows/terraform.yml`](../.github/workflows/terraform.yml) | IaC format, validate, Checkov scan, plan (PR comment), and apply workflow |
| [`.github/workflows/deploy-stack.yml`](../.github/workflows/deploy-stack.yml) | Backend `pytest`, ARM64 Docker build/push to ECR, and zero-SSH SSM deploy workflow |
