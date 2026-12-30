# DonePacking (`donepacking.app`) — AWS & Infrastructure Architecture Guide

> **Region:** `il-central-1` (Tel Aviv, pinned AZ `il-central-1a`)  
> **Environments:** Isolated `dev` (`10.20.0.0/16`) and `prod` (`10.30.0.0/16`) + Shared Media Store (`infra/shared_media/`)  
> **Operating Model:** Public HTTPS via Caddy 2.9 (80/443 Only) · Zero-SSH SSM Operations · Graviton ARM64 · GitHub Actions OIDC · Brand-Agnostic Infra Naming

---

## 1. Executive Summary & Core Design Principles

**DonePacking** (`donepacking.app`) is deployed on AWS using a lean, security-first, FinOps-optimized single-node architecture per environment (`dev` and `prod`), paired with a single shared static media S3 bucket (`infra/shared_media/`) for demo video, voiceovers, and subtitles. Instead of paying for managed NAT Gateways (~$32/mo), Application Load Balancers (~$18/mo), or RDS instances during early rollout, DonePacking delivers production-grade HTTPS, durability, automated recovery, and zero-SSH delivery for **~$13.50/month in `dev`** and **~$24.50/month in `prod`**:

| Principle | How It Is Enforced in DonePacking |
| :--- | :--- |
| **Brand-Agnostic Infrastructure** | Infrastructure resource names are decoupled from application rebrands. Existing `dev` AWS identifiers (`setandzip-dev-*`, `/setandzip/dev/*`, `setandzip-dev-<eip>.sslip.io`) remain intentionally untouched to avoid destructive recreates and preserve shared test URLs; shared media (`packing-app-media-*`) and future `prod` resources use generic naming. |
| **Minimal Public Edge (80/443 Only)** | EC2 runs in a public subnet with a static **Elastic IP** (`enable_public_https = true`) so Caddy 2.9 terminates automatic Let's Encrypt HTTPS cleanly on any device without a NAT Gateway or ALB. Only TCP `80` (ACME challenge + redirect) and `443` (HTTPS) are open inbound; **SSH (`22`) and PostgreSQL (`5432`) remain permanently closed**, and outbound egress is scoped to explicit required ports (`443`, `80`, `53`, `123`, optional `41641`). |
| **Zero-SSH Operations** | No EC2 key pairs exist. Deployments and maintenance run exclusively via **AWS Systems Manager (SSM)** (`SendCommand` / `Session Manager`) using short-lived **GitHub Actions OIDC** credentials. |
| **Zero Static AWS Credentials** | GitHub Actions authenticates to AWS via OIDC federation (`token.actions.githubusercontent.com`), supporting both standard and GitHub ID-pinned `sub` claims scoped tightly to repository, branch, and GitHub Environment. |
| **Compute / Data Separation & Resilience** | PostgreSQL 17 data lives on a dedicated, encrypted **EBS `gp3` volume** (`/mnt/pgdata`) marked `prevent_destroy = true`, backed up daily to encrypted S3 (with SNS failure alerts), snapshotted locally before every deploy, and paired with free-tier **CloudWatch EC2 auto-recovery** + automatic container rollback. |
| **Graviton ARM64 Efficiency** | Compute runs on `t4g.micro` (`dev`) / `t4g.small` (`prod`) Ubuntu 24.04 ARM64 hosts, paired with lean `linux/arm64` Docker images (excluding dev/test packages via `requirements-dev.txt` split) stored in immutable Amazon ECR repositories. |
| **Isolated Static Media Store** | Public demo assets (`donepacking-tour.mp4`, 5-language `.mp3` voiceovers, `.vtt` subtitles, poster) live in a dedicated, shared S3 bucket (`packing-app-media-ACCOUNT`) completely isolated from private database backups and Terraform state—keeping Git and Docker images lean. |

---

## 2. High-Level AWS Architecture

```mermaid
flowchart TD
    subgraph External["Users & CI/CD"]
        USER["End Users, Guest Links & Admin\n(Browser / Mobile PWA)"]
        GHA["GitHub Actions + Dependabot\n(OIDC Federation)"]
    end

    subgraph AWSAccount["AWS Account (il-central-1)"]
        subgraph SharedServices["Control Plane, Bootstrap & Shared Media"]
            OIDC["IAM OIDC Provider\ntoken.actions.githubusercontent.com"]
            TFSTATE["S3 Remote State Bucket\nsetandzip-tfstate-ACCOUNT-il-central-1\n(Native S3 Lockfile + TLS-Only)"]
            TFRole["IAM Role\ngha-setandzip-terraform-role"]
            MEDIA["Shared Media S3 Bucket\npacking-app-media-ACCOUNT\n(tour/* Read-Only + CORS + TLS-Only)"]
            BUDGET["AWS Budgets\n80% Actual / 100% Forecast Alerts"]
        end

        subgraph EnvServices["Environment Managed Services (dev / prod)"]
            DeployRole["IAM Role\ngha-ENV-deploy-role"]
            ECR["Amazon ECR (Private)\nIMMUTABLE, Scan-on-Push, Keep 5"]
            SSM["SSM Parameter Store\nSecureString Secrets, PUBLIC_SITE,\nINTRO_VIDEO_URL, ALERT_SNS_TOPIC_ARN"]
            S3BK["S3 Backup Bucket (Private)\nAES-256, Versioned, Lifecycle"]
            CW["CloudWatch Auto-Recover Alarm\nStatusCheckFailed_System ($0/mo)"]
            SNS["SNS Ops Alerts Topic\nEmail on Backup Failure / Host Recovery"]
        end

        subgraph VPC["VPC (dev: 10.20.0.0/16 | prod: 10.30.0.0/16)"]
            IGW["Internet Gateway\n(No NAT Gateway Cost)"]
            EIP["Static Elastic IP\n(aws_eip.app)"]
            subgraph Subnet["Public Subnet (Pinned AZ: il-central-1a)"]
                subgraph SG["Hardened Security Group (Ingress: 80/443 Only | Scoped Egress)"]
                    subgraph EC2["EC2 Graviton ARM64 (Ubuntu 24.04, IMDSv2 Required, Gzipped user_data)"]
                        subgraph Docker["Docker Compose (internal bridge + json-file 10m x 3 log rotation)"]
                            CADDY["caddy:2.9-alpine\n(:80/:443 Auto Let's Encrypt TLS\n+ 127.0.0.1:8080 Healthcheck)"]
                            TS["tailscale container\n(Optional private profile)"]
                            APP["DonePacking Backend Container\nFastAPI + Alembic + Frontend PWA\n(non-root appuser :8000)"]
                            PG["postgres:17-alpine\n(shared_buffers=128MB, max_conn=40)"]
                        end
                        CRON["systemd Timer\n03:15 UTC Daily pg_dump"]
                    end
                    EBS["Persistent EBS gp3 Volume\nEncrypted · /mnt/pgdata\n(+ /mnt/pgdata/pre-deploy/ snapshots)"]
                end
            end
        end
    end

    USER -- "Public HTTPS (:443)\n*.sslip.io (dev) or donepacking.app (prod)" --> EIP
    USER -- "Direct HTTPS + Range + CORS\nDemo Video, 5-Lang Audio & VTTs" --> MEDIA
    EIP --> CADDY
    USER -. "Optional Fallback:\nSSM Port Forward (:8080) or Tailscale" .-> CADDY
    TS -.-> CADDY
    CADDY --> APP
    APP --> PG
    PG --- EBS

    GHA -- "OIDC AssumeRole" --> OIDC
    OIDC --> TFRole
    OIDC --> DeployRole
    TFRole --> TFSTATE
    DeployRole -- "Push linux/arm64 Image" --> ECR
    DeployRole -- "SSM SendCommand (Zero-SSH)" --> EC2

    EC2 -- "Scoped Outbound via IGW" --> IGW
    IGW --> ECR
    IGW --> SSM
    CRON -- "AES-256 pg_dump -Fc" --> S3BK
    CRON -. "On ERR Trap" .-> SNS
    CW -- "ec2:recover + Alert" --> EC2
    CW --> SNS
    EC2 -- "Pull Secrets at Boot/Deploy" --> SSM
```

---

## 3. Environment Comparison (`dev` vs. `prod` vs. `shared_media`)

Configured via [`infra/environments/dev.tfvars`](../infra/environments/dev.tfvars), [`infra/environments/prod.tfvars`](../infra/environments/prod.tfvars), and [`infra/shared_media/main.tf`](../infra/shared_media/main.tf):

| Dimension | `dev` Environment (Live) | `prod` Environment (Planned) | `shared_media` Stack (Live) |
| :--- | :--- | :--- | :--- |
| **Source / Ownership** | Branch `dev` (`infra/`) | Branch `prod` (`infra/`) | Account-wide (`infra/shared_media/`) |
| **AWS Region & AZ** | `il-central-1` (pinned `il-central-1a`) | `il-central-1` (pinned `il-central-1a`) | `il-central-1` |
| **VPC CIDR / Subnet** | `10.20.0.0/16` / `10.20.1.0/24` | `10.30.0.0/16` / `10.30.1.0/24` | N/A (Managed S3) |
| **EC2 Instance Type** | `t4g.micro` (2 vCPU, 1 GiB RAM + 1 GB swap) | `t4g.small` (2 vCPU, 2 GiB RAM + 1 GB swap) | N/A |
| **Termination Protection** | `false` (`dev`) | `true` (`disable_api_termination`) | N/A |
| **Root / PG EBS (`gp3`, enc.)** | `15 GB` root / `10 GB` `pgdata` (`prevent_destroy`) | `25 GB` root / `30 GB` `pgdata` (`prevent_destroy`) | N/A |
| **Public HTTPS Endpoint** | `setandzip-dev-51-84-136-177.sslip.io` *(kept stable for testers)* | `donepacking.app` *(registered on Cloudflare Registrar)* | `packing-app-media-ACCOUNT.s3.il-central-1.amazonaws.com/tour/*` |
| **Search-Engine Indexing** | Blocked (`X-Robots-Tag: noindex, nofollow` + `/robots.txt`) | Allowed on public app (`/s/{token}` & Ops stay `noindex`) | Public static media only (`tour/*`) |
| **FastAPI OpenAPI Docs (`/docs`)** | `404` disabled (`APP_ENV=dev`) | `404` disabled (`APP_ENV=prod`) | N/A |
| **Health Metadata Gating** | Public omits `db_engine`/`app_env`; visible to Admins | Public omits `db_engine`/`app_env`; visible to Admins | N/A |
| **Cookie Secure Setting** | `true` (auto-enabled when `enable_public_https = true`) | `true` (strict HTTPS-only `donepacking_session`) | N/A |
| **CloudWatch Auto-Recover** | Enabled (`StatusCheckFailed_System` → `ec2:recover` + SNS) | Enabled (`StatusCheckFailed_System` → `ec2:recover` + SNS) | N/A |
| **S3 Backup Retention** | `14 days` (7 days noncurrent) + pre-deploy latest `2` local dumps | `30 days` (7 days noncurrent) + pre-deploy latest `2` local dumps | Static assets (no lifecycle expiry) |
| **SSM Parameter Prefix** | `/setandzip/dev/*` *(untouched for zero-downtime `dev`)* | Generic prefix on `prod` provisioning | Exposed via `INTRO_VIDEO_URL` SSM param |
| **Terraform State Key** | `setandzip/dev/terraform.tfstate` | Generic key on `prod` provisioning | `shared/media/terraform.tfstate` |
| **AWS Budget Alert Cap** | `$15 / month` | `$30 / month` | `$0 / month` (100 GB/mo AWS free egress) |

---

## 4. Infrastructure Component Deep-Dive

### 4.1 Network Layer (`infra/network.tf`)
- **Single-AZ Public Subnet + IGW + Elastic IP**:
  - Availability zone is explicitly pinned to `${var.aws_region}a` (`il-central-1a`) so AWS adding AZs cannot cause Terraform plan drift.
  - `map_public_ip_on_launch = false` on the subnet; public IPv4 is attached explicitly via `aws_eip.app` (avoiding the ~$32/mo NAT Gateway cost while giving a stable IP for DNS / TLS certificates).
- **Hardened Security Group**:
  - **Ingress (when `enable_public_https = true`)**: Only TCP `80` (Let's Encrypt ACME HTTP-01 + redirect to HTTPS) and TCP `443` (HTTPS via Caddy). **SSH (`22`) and PostgreSQL (`5432`) are never opened.**
  - **Scoped Egress (no unrestricted `-1` / all-ports egress)**:
    - TCP `443` (AWS SSM, ECR, S3, SNS, Docker Hub, Let's Encrypt, apt HTTPS)
    - TCP `80` (Ubuntu apt mirrors & OCSP)
    - UDP & TCP `53` (DNS), UDP `123` (NTP), UDP `41641` (optional Tailscale WireGuard)
  - *Implementation note*: The Security Group `description` field is immutable in AWS (`ForceNew` if altered while attached to EC2) and is kept stable so rule updates always apply in-place cleanly.

### 4.2 Compute, Storage, Auto-Recovery & Checkov FinOps Policy (`infra/compute_db.tf`)
- **AMI & Lifecycle Guards**:
  - Dynamically resolves Ubuntu 24.04 LTS (`noble`) ARM64 `gp3` (`owners = ["099720109477"]`), protected by `lifecycle { ignore_changes = [ami, user_data, user_data_base64] }` so routine Canonical AMI refreshes or deploy script edits never trigger destructive EC2 replacements or stops.
  - `disable_api_termination = var.environment == "prod"` prevents accidental termination in production.
  - `user_data_base64 = base64gzip(templatefile(...))` compresses bootstrap user data (~17 KB → ~4 KB), staying well under AWS EC2's 16,384-byte `user_data` limit (natively decompressed by Ubuntu 24.04 cloud-init).
- **IMDSv2 Enforced**: `http_tokens = "required"` with `http_put_response_hop_limit = 2`.
- **Decoupled PostgreSQL Volume**: Dedicated encrypted EBS `gp3` volume attached at `/dev/sdf`, mounted via persistent NVMe serial ID onto `/mnt/pgdata` (`prevent_destroy = true`), holding both PostgreSQL data (`/mnt/pgdata/postgres`) and pre-deploy safety snapshots (`/mnt/pgdata/pre-deploy/`).
- **Free-Tier EC2 Auto-Recovery & Ops Alerts ($0/mo)**:
  - `aws_cloudwatch_metric_alarm.ec2_auto_recover` monitors `AWS/EC2` `StatusCheckFailed_System` (`period = 60`, `evaluation_periods = 2`) and triggers `arn:aws:automate:il-central-1:ec2:recover` automatically if underlying AWS hardware fails.
  - When `budget_alert_email` is set, Terraform provisions `aws_sns_topic.ops_alerts` + email subscription and grants the EC2 role scoped `sns:Publish` permission strictly on that topic (used by both the CloudWatch alarm and `backup_pg.sh`'s `ERR` trap).
- **Checkov `$0`-Cost FinOps Policy**:
  - Zero-cost hardening is implemented directly (pinned AZ, `map_public_ip_on_launch = false`, scoped egress, IMDSv2, encrypted volumes/buckets, log rotation, termination protection on `prod`).
  - Checks requiring paid KMS CMKs (`CKV_AWS_26`, `CKV_AWS_189`, `CKV_AWS_337`), paid 1-minute CloudWatch detailed monitoring (`CKV_AWS_126`), NAT Gateway + ALB (`CKV_AWS_88`), ACME port `80` (`CKV_AWS_260`), or destructive post-provision flags (`CKV_AWS_135`) carry explicit inline `# checkov:skip=...` justifications.

### 4.3 Shared Public Media Stack (`infra/shared_media/main.tf`)
- **Purpose**: Hosts large public marketing/onboarding assets shared across both `dev` and `prod`—specifically `donepacking-tour.mp4`, `donepacking-tour-poster.jpg`, 5-language neural voiceover tracks (`tour-audio-{he,en,ru,fr,es}.mp3`), and synced WebVTT subtitles (`tour-{he,en,ru,fr,es}.vtt`)—without polluting Git history, bloating Docker images, or ever relaxing security on `pg_backups` / `tfstate`.
- **Generic Naming & State Isolation**: Managed in an independent Terraform stack (`shared/media/terraform.tfstate`) creating **`packing-app-media-<account_id>`** in `il-central-1` (Tel Aviv).
- **Security & Delivery**:
  - ACLs remain blocked (`block_public_acls = true`, `ignore_public_acls = true`), encryption is AES-256, and bucket policy enforces TLS-only (`DenyInsecureTransport`) while granting `s3:GetObject` **strictly on `tour/*`**.
  - S3 CORS rules (`GET`/`HEAD`, `Access-Control-Allow-Origin: *`, `ExposeHeaders: Content-Length, Content-Range, Accept-Ranges, ETag`) enable HTML5 `<video>`, `<audio>`, HTTP `Range` scrubbing, and `<track crossorigin="anonymous">` subtitles across all origins (`dev`, `prod`, `localhost`).
  - *Future CDN upgrade*: Currently served directly over Tel Aviv S3 HTTPS (\$0/mo within AWS's 100 GB/mo free internet egress). Once `donepacking.app` is live on Cloudflare (or AWS Support enables CloudFront on the account), this bucket can be fronted by Cloudflare CDN (`media.donepacking.app`) or CloudFront OAC with a single SSM URL swap.

### 4.4 Container Runtime Stack (`deploy/docker-compose.yml` & `backend/Dockerfile`)
All services communicate strictly over an isolated Docker bridge network (`internal`) and enforce **`json-file` log rotation (`max-size: 10m`, `max-file: 3`)** via YAML anchor `x-logging: &default-logging` so container logs can never fill the root EBS volume:

1. **`db` (`postgres:17-alpine`)**:
   - Tuned for compact Graviton RAM (`shared_buffers=128MB`, `max_connections=40`, `work_mem=4MB`), persists data at `/mnt/pgdata/postgres` (`UID/GID 70:70`), verified by `pg_isready` before `backend` starts.
2. **`backend` (Private ECR ARM64 image)**:
   - Built from `python:3.12-slim` with production-only `requirements.txt` (`pytest`/`httpx` split out into `requirements-dev.txt`), runs as non-root `appuser`, bundles `backend/app`, `backend/migrations` (`0001`–`0015_token_ver_events`), and `frontend/` assets (excluding binary `.mp4`/`.mp3`/`.jpg` media via `.gitignore`).
   - Receives `INTRO_VIDEO_URL` and `INTRO_VIDEO_POSTER_URL` from `/opt/setandzip/.env`.
   - Startup command runs `alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'`.
3. **`caddy` (`caddy:2.9-alpine`)**:
   - Terminates automatic Let's Encrypt HTTPS for `{$PUBLIC_SITE::80}` on ports `80` & `443`, applies compression + security headers (`Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, `-Server`), sets `Cache-Control: no-cache, must-revalidate` on PWA shell files, and exposes loopback-only `:8080` (`127.0.0.1:8080:8080`) for deploy healthchecks and SSM fallback.
4. **`tailscale` (`tailscale/tailscale:stable`, optional profile `tailscale`)**:
   - Disabled unless `TS_AUTHKEY` is configured in SSM.

### 4.5 Secrets & Configuration (`infra/ssm_parameters.tf`)
All environment secrets and runtime flags live in **AWS SSM Parameter Store** (currently under `/setandzip/dev/*` on `dev`). Secret values use `lifecycle { ignore_changes = [value] }` so out-of-band rotations never drift in Terraform:

| Parameter Name | Type | Provisioning | Purpose |
| :--- | :--- | :--- | :--- |
| `PUBLIC_SITE` | `String` | Managed by Terraform (`public_domain` or `*.sslip.io` or `:80`) | Hostname served by Caddy with automatic Let's Encrypt TLS |
| `POSTGRES_PASSWORD` | `SecureString` | Auto-generated (`random_password`, 32 chars) | PostgreSQL 17 password |
| `JWT_SECRET` | `SecureString` | Auto-generated (`random_password`, 48 chars) | HMAC signing key for HttpOnly `donepacking_session` JWT cookies |
| `ADMIN_PORTAL_SLUG` | `SecureString` | Auto-generated (`ops-<12 random chars>`) | Secret non-obvious URL path for the 404-cloaked Ops Console |
| `ADMIN_EMAIL` | `SecureString` | Updated out-of-band (`admin@donepacking.app` on `dev`) | Initial admin login email (migrates legacy defaults seamlessly) |
| `ADMIN_PASSWORD` | `SecureString` | Auto-generated (`random_password`, 20 chars; rotatable out-of-band) | Initial admin password (guarded against insecure defaults at startup) |
| `TS_AUTHKEY` | `SecureString` | Placeholder → optional update via AWS CLI | Optional Tailscale reusable auth key |
| `COOKIE_SECURE` | `String` | Auto-set `"true"` when `enable_public_https` or `prod` | Enforce `Secure` attribute on auth cookies |
| `ALLOW_PUBLIC_SIGNUP` | `String` | `"true"` by default (`var.allow_public_signup`) | Toggle open self-registration vs. invite/admin-only |
| `ALERT_SNS_TOPIC_ARN` | `String` | Managed by Terraform (`ops_alerts` ARN or `"NONE"`) | Target SNS topic for `backup_pg.sh` failure email alerts |
| `INTRO_VIDEO_URL` | `String` | Set via AWS CLI (`https://packing-app-media-.../tour/donepacking-tour.mp4`) | Shared S3/CDN URL for login **Watch Demo** walkthrough video |
| `INTRO_VIDEO_POSTER_URL` | `String` | Set via AWS CLI (`https://packing-app-media-.../tour/donepacking-tour-poster.jpg`) | Shared S3/CDN poster image for login video modal |

### 4.6 Container Registry, Backups, Dependabot & FinOps
- **Amazon ECR**: Private repository, `IMMUTABLE` tags (`{env}-{git_sha}-{run_number}-{run_attempt}`), AES-256 encryption, `scan_on_push = true`, lifecycle cap keeping latest **5** images.
- **S3 Backups**: Public access fully blocked, versioning enabled, AES-256 SSE, TLS-only policy, lifecycle expiry (`14d` dev / `30d` prod, `7d` noncurrent).
- **Automated Dependency Hygiene (`.github/dependabot.yml`)**: Weekly PR checks for `pip` (`backend/`), `docker` (`backend/`), `terraform` (`infra/`), and `github-actions` (`/`).
- **AWS Budgets**: Email alerts at **80% actual** and **100% forecasted** monthly spend (`$15` dev / `$30` prod).

---

## 5. End-to-End Operational Flows

### Flow 1 — One-Time Account Bootstrap (`infra/bootstrap/`) & Shared Media (`infra/shared_media/`)

```mermaid
flowchart LR
    DEV["Engineer Workstation\n(Local AWS Admin Creds)"] --> INIT["Bootstrap & Shared Stacks\n(infra/bootstrap/ + infra/shared_media/)"]
    INIT --> S3["Create S3 State Bucket\nsetandzip-tfstate-ACCOUNT-il-central-1\n(Versioned, AES-256, TLS-Only, prevent_destroy)"]
    INIT --> MEDIA["Create Shared Media S3 Bucket\npacking-app-media-ACCOUNT\n(AES-256, TLS-Only, tour/* Read + CORS)"]
    INIT --> OIDC["Register GitHub OIDC Provider\ntoken.actions.githubusercontent.com"]
    INIT --> ROLE["Create gha-setandzip-terraform-role\n(ec2, ecr, s3, ssm, iam, budgets, cloudwatch, sns)"]
    ROLE --> GH["Store Role ARN & Bucket Name\nin GitHub Secrets / Variables"]
```

- Uses Terraform 1.10+ **native S3 state locking** (`use_lockfile = true`) across `infra/` and `infra/shared_media/` — zero DynamoDB lock table cost.

---

### Flow 2 — Infrastructure CI/CD Pipeline (`.github/workflows/terraform.yml`)

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant GH as GitHub Actions (terraform.yml)
    participant AWS as AWS OIDC + S3 State
    participant Infra as AWS Resources (il-central-1)

    Dev->>GH: Open PR or Push infra/** to dev/prod (or workflow_dispatch)
    GH->>GH: detect-env (resolves dev or prod)
    GH->>GH: terraform fmt -check -recursive
    GH->>AWS: Assume gha-setandzip-terraform-role via OIDC
    GH->>AWS: terraform init (env-isolated tfstate key)
    GH->>GH: terraform validate + Checkov IaC scan ($0 FinOps skips)
    GH->>AWS: terraform plan -var-file=environments/ENV.tfvars -out=tfplan

    alt Pull Request
        GH->>Dev: Post Terraform Plan as PR comment (no apply)
    else Push to dev/prod or Manual Dispatch
        GH->>GH: Upload tfplan artifact (1-day retention)
        GH->>GH: Wait for GitHub Environment gate (prod approval)
        GH->>AWS: terraform apply -auto-approve tfplan
        AWS->>Infra: Reconcile VPC, EIP, SG, EC2, EBS, ECR, S3, SSM, IAM, CW Alarm, SNS, Budgets
    end
```

---

### Flow 3 — EC2 First-Boot Provisioning (`infra/templates/user_data.sh.tftpl`)

Compressed via `base64gzip(...)` and executed once via cloud-init on fresh EC2 launches (preserving `/mnt/pgdata` seamlessly on replacements):

```mermaid
flowchart TD
    BOOT["EC2 Instance Boot\n(Ubuntu 24.04 ARM64)"] --> SWAP["1. Create 1 GB /swapfile\n(swappiness=10, OOM guard for t4g.micro)"]
    SWAP --> PKGS["2. Install Docker Engine, Compose Plugin,\nAWS CLI v2 (aarch64), jq, unzip"]
    PKGS --> WAIT["3. Poll NVMe symlink by EBS Volume ID\n/dev/disk/by-id/nvme-... (up to 120s)"]
    WAIT --> CHECK{"blkid detects\nexisting filesystem?"}
    CHECK -- "No (First Provision)" --> MKFS["Format ext4 on EBS volume"]
    CHECK -- "Yes (Instance Replaced)" --> KEEP["Preserve existing PostgreSQL data!"]
    MKFS --> MOUNT["4. Add UUID to /etc/fstab &\nmount at /mnt/pgdata (chown 70:70, chmod 700)"]
    KEEP --> MOUNT
    MOUNT --> FILES["5. Decode base64 deploy configs into /opt/setandzip/deploy/\n(docker-compose.yml, Caddyfile, serve.json, scripts)"]
    FILES --> SYNC["6. Install & run /usr/local/bin/setandzip-sync-env.sh\nPull SSM parameters -> chmod 600 /opt/setandzip/.env"]
    SYNC --> TIMER["7. Enable systemd timer setandzip-pg-backup.timer\n(Daily 03:15 UTC + up to 5m jitter)"]
    TIMER --> READY["Host Ready for Zero-SSH SSM Deploy"]
```

---

### Flow 4 — Application Build, Pre-Deploy Snapshot & Auto-Rollback (`.github/workflows/deploy-stack.yml` + `deploy_ec2.sh`)

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant GH as GitHub Actions (deploy-stack.yml)
    participant ECR as Amazon ECR (Private)
    participant SSM as AWS SSM (Run Command)
    participant EC2 as EC2 Host (DonePacking)

    Dev->>GH: Push to dev/prod (backend/**, frontend/**, deploy/**)
    GH->>GH: detect-env + pip install -r requirements-dev.txt + python -m pytest -v
    Note over GH: Pipeline aborts immediately if any API/security test fails

    GH->>ECR: OIDC login via env deploy role
    GH->>ECR: Buildx + QEMU build linux/arm64 (prod requirements.txt only) & push tag
    GH->>SSM: aws ssm send-command (POSIX set -eu via AWS-RunShellScript)
    SSM->>EC2: Decode updated docker-compose, Caddyfile, serve.json & scripts
    EC2->>EC2: Capture PREV_IMAGE & refresh /opt/setandzip/.env from SSM
    EC2->>EC2: Take pre-migration pg_dump snapshot -> /mnt/pgdata/pre-deploy/ (keep latest 2)
    EC2->>ECR: docker login & docker compose pull backend
    EC2->>EC2: docker compose up -d --remove-orphans + caddy reload
    Note over EC2: Backend runs alembic upgrade head (transactional DDL) & startup secret guard
    EC2->>EC2: Poll http://127.0.0.1:8080/api/health (up to 60s)

    alt Healthy
        EC2-->>SSM: Prune dangling images & Exit 0
    else Container Unhealthy or Startup Failure
        EC2->>EC2: Dump last 50 log lines & automatically rollback to PREV_IMAGE
        EC2-->>SSM: Service restored on PREV_IMAGE; Exit 1 to alert CI operator
    end
    SSM-->>GH: Poll get-command-invocation until Success / Failed
```

---

### Flow 5 — Runtime Request, Auth & Security Hardening Paths

```mermaid
flowchart LR
    subgraph Primary["Primary Public HTTPS Paths"]
        U1["Users, Guest Links & Admin\n(Any Phone / Laptop)"] --> EIP["Static Elastic IP\n(TCP 80 -> 443)"]
        U1 -- "Video / 5-Lang MP3 / VTT" --> MEDIA["Shared Media S3\npacking-app-media-ACCOUNT\n(tour/* HTTPS + CORS)"]
    end

    subgraph Fallback["Optional Operator Fallbacks"]
        U2["Operator Laptop\n(aws ssm start-session)"] --> SSMTUN["SSM Port Forward\nlocalhost:8080 -> 127.0.0.1:8080"]
        U3["Tailscale Tailnet\n(Optional Profile)"] --> TS["Tailscale Sidecar"]
    end

    EIP --> CADDY["Caddy 2.9\n(Auto Let's Encrypt TLS + HSTS\n+ Security Headers + PWA no-cache)"]
    SSMTUN --> CADDY
    TS -.-> CADDY

    CADDY --> FASTAPI["FastAPI + Uvicorn (:8000)\n(Startup Secret Guard)"]

    FASTAPI --> SPA["Static PWA Assets\n/, /i18n-extra.js, /features-family.js, /sw.js\n(Dynamic absolute og:url & og:image)"]
    FASTAPI --> API["Authenticated REST API\n/api/* (donepacking_session JWT Cookie\n+ token_version revocation + rate limits)"]
    FASTAPI --> SHARE["No-Login Guest Links\n/s/{token} & /api/shared/{token}\n(192-bit token, 14d expiry, live sync, noindex)"]
    FASTAPI --> OPS["404-Cloaked Ops Console\n/{ADMIN_PORTAL_SLUG} & /api/internal/*\n(Admin role required; 404 otherwise)"]

    API --> DB[("PostgreSQL 17\n/mnt/pgdata/postgres")]
    SHARE --> DB
    OPS --> DB
```

**Security Highlights at the Application Edge:**
- **Session Auth & Revocation**: HttpOnly `donepacking_session` JWT cookie (`SameSite=Lax`, `Secure=true` over HTTPS) embedding server-side `users.token_version`. Changing password automatically revokes all other active devices while keeping the current device logged in, and `POST /api/auth/logout-all` revokes every active session immediately.
- **Brute-Force & Abuse Rate Limiting**: Failed logins are rate-limited per IP (`12 / 15m`) and per email (`8 / 15m`) returning `HTTP 429`, alongside registration (`5 / 15m`) and feedback (`5 / 10m`) rate limiters with automatic stale-bucket pruning.
- **Startup Secret Guard & Health Gating**: On non-local environments (`APP_ENV` not in `local`/`development`/`test`), FastAPI refuses to boot if `JWT_SECRET` or `ADMIN_PASSWORD` uses a weak default placeholder. `GET /api/health` returns only `status`, `service` (`donepacking-api`), and `db_connected` publicly—hiding `db_engine` and `app_env` except for authenticated admins.
- **User Privacy Self-Service**: Authenticated users can download a complete portable JSON archive (`GET /api/users/me/export` → `donepacking-my-data.json`) or permanently delete their account with password confirmation (`DELETE /api/users/me`, blocking deletion of the sole active admin).
- **Disabled OpenAPI Docs & Non-Prod Indexing Guard**: `/docs`, `/redoc`, and `/openapi.json` return `404` on AWS `dev`/`prod`; non-prod serves `X-Robots-Tag: noindex, nofollow`, `<meta name="robots" content="noindex, nofollow">`, and `Disallow: /` at `/robots.txt`.
- **Ops Cloaking & Scoped Guest Links (`/s/{token}`)**: Ops routes return identical `404` to non-admins; 192-bit guest share tokens expire after 14 days, are 1-click revocable, auto-sync cleanly, and serve absolute `https://` Open Graph tags for WhatsApp previews.

---

### Flow 6 — Automated Daily Backup, SNS Failure Alerts & Disaster Recovery (`backup_pg.sh`)

```mermaid
sequenceDiagram
    participant Timer as systemd Timer (03:15 UTC)
    participant Script as backup_pg.sh
    participant PG as postgres:17-alpine
    participant S3 as S3 Backup Bucket (AES-256)
    participant SNS as SNS Ops Alerts (Email)

    Timer->>Script: Trigger setandzip-pg-backup.service (+0–300s jitter)
    Script->>PG: docker compose exec -T db pg_dump -Fc
    PG-->>Script: Compressed custom-format dump -> /tmp/setandzip-TIMESTAMP.dump
    alt Dump & Upload Succeed
        Script->>S3: aws s3 cp --sse AES256 -> s3://BUCKET/pg-backups/
        Note over S3: Versioned, TLS-only, expires after 14d (dev) / 30d (prod)
    else Any Error (ERR Trap)
        Script->>SNS: aws sns publish failure alert (host, UTC time, exit code)
    end
```

#### Disaster Recovery Scenarios
1. **Underlying AWS Host Hardware Failure (RPO = 0, RTO ~2–3 min, Automated)**:
   - CloudWatch alarm `StatusCheckFailed_System` triggers `arn:aws:automate:il-central-1:ec2:recover`, migrating the instance onto healthy hardware automatically with its Elastic IP, EBS volumes, and state intact, and emails the operator via SNS.
2. **EC2 Instance Replacement (RPO = 0, RTO ~3–5 min)**:
   - Terraform launches a new Graviton EC2 instance and re-attaches the existing encrypted `pgdata` EBS volume (`prevent_destroy = true`) and static Elastic IP; `user_data` preserves the existing `ext4` filesystem without formatting.
3. **Bad Deployment or Failed Migration (RPO = 0, RTO < 60s, Automated)**:
   - `deploy_ec2.sh` snapshots the database into `/mnt/pgdata/pre-deploy/` before running migrations and automatically rolls back to `PREV_IMAGE` if startup/healthcheck fails (PostgreSQL transactional DDL rolls back failed Alembic steps automatically).
4. **Logical Database Corruption / Accidental Deletion (RPO ≤ 24h)**:
   - Connect via `aws ssm start-session --target <instance-id>`, pull either the latest local `/mnt/pgdata/pre-deploy/*.dump` or daily S3 dump from `pg-backups/`, and restore via `docker compose exec -T db pg_restore -U setandzip -d setandzip --clean --if-exists < backup.dump`.

---

## 6. Security & IAM Least-Privilege Matrix

| IAM Principal | Trust / Scope | Allowed Actions | Explicit Boundaries |
| :--- | :--- | :--- | :--- |
| **`setandzip-{env}-ec2-role`** | EC2 Service (`ec2.amazonaws.com`) | `AmazonSSMManagedInstanceCore`, `ecr:GetAuthorizationToken`, ECR pull on env repo only, `ssm:GetParameter*` on env prefix only, `s3:PutObject`/`ListBucket` on `pg-backups/*` only, and conditional `sns:Publish` strictly on the env `ops-alerts` topic ARN | Cannot push to ECR, cannot read other environments' SSM params, cannot delete S3 backups, cannot modify IAM/VPC, cannot write to `packing-app-media-*`. |
| **`gha-setandzip-{env}-deploy-role`** | GitHub OIDC (`repo:migor1/packme_website` + matching `environment:{env}` or branch `{env}`, supporting ID-pinned `sub` claims) | `ecr:*` upload/read on env repo only, `ssm:SendCommand` strictly to `AWS-RunShellScript` + `aws_instance.app.arn`, `ssm:GetCommandInvocation` | Cannot touch Terraform state, cannot read SSM secrets directly, cannot target any other EC2 instance or environment. |
| **`gha-setandzip-terraform-role`** | GitHub OIDC (`repo:migor1/packme_website` PRs + `main`/`dev`/`prod` + `environment:*`) | S3 remote state bucket access + AWS resource provisioning (`ec2`, `ecr`, `s3`, `ssm`, `iam`, `budgets`, `cloudwatch`, `sns`) | Scoped to a single GitHub repository via OIDC `sub` claim; `prod` applies gated by GitHub Environment reviewers. |

---

## 7. FinOps Cost Estimate (Monthly)

| Resource | `dev` (`t4g.micro`) | `prod` (`t4g.small`) | Notes |
| :--- | :---: | :---: | :--- |
| **EC2 Graviton (24/7)** | ~$7.50 | ~$15.00 | On-demand `il-central-1` estimate (`dev` drops to ~$3.50/mo if stopped overnight) |
| **EBS `gp3` (Root + PG Data)** | ~$2.20 (`25 GB`) | ~$4.80 (`55 GB`) | Encrypted `gp3` (free AWS-managed KMS key) |
| **Static Elastic IPv4 Address** | ~$3.60 | ~$3.60 | AWS public IPv4 hourly charge (eliminates ~$32/mo NAT Gateway + ~$18/mo ALB) |
| **ECR + S3 Backups + SSM** | < $0.50 | < $1.00 | Lifecycle caps (5 images, 14–30d dumps), Standard SSM parameters free |
| **Shared Media S3 (`packing-app-media-*`)** | $0.00 | $0.00 | ~8 MB stored; 100 GB/mo AWS free egress (~12,500 full demo plays/mo) |
| **CloudWatch Auto-Recover + SNS Alerts** | $0.00 | $0.00 | Within AWS Always Free tier (10 alarms + 1,000 email notifications/mo) |
| **Caddy Auto Let's Encrypt TLS** | $0.00 | $0.00 | Automated issuance & renewal persisted in `caddy_data` |
| **Estimated Monthly Total** | **~$13.50 / mo** | **~$24.50 / mo** | Protected by AWS Budgets (`$15` / `$30`) |

---

## 8. Production Custom-Domain Launch (`donepacking.app`) & Future Scale

The **`donepacking.app`** domain is already registered on **Cloudflare Registrar** (note: `.app` is on Google's HSTS preload list, enforcing HTTPS globally). Remaining pre-launch stages:

1. **Stage 3 — Frontend Production Build & CSP (on `dev` before cutting `prod`)**:
   - Replace the Tailwind Play CDN with a compiled static CSS bundle, split `frontend/index.html` into modular JS/CSS assets, and enforce a strict `Content-Security-Policy` header in Caddy without `unsafe-eval`.
2. **Stage 4 — Provision `prod` for `donepacking.app` & Edge Hardening**:
   - Provision `prod` using **generic / brand-agnostic AWS resource naming** with `public_domain = "donepacking.app"`, `disable_api_termination = true`, and `t4g.small` (`30 GB` `pgdata`).
   - Point Cloudflare DNS (`donepacking.app` + optional `media.donepacking.app` fronting `packing-app-media-ACCOUNT`) to the `prod` Elastic IP with **Cloudflare Proxied WAF + Full (Strict) TLS** (Cloudflare Origin Certificate in Caddy), restrict EC2 ports `80`/`443` strictly to Cloudflare IP ranges, and enable **Cloudflare Turnstile** anti-bot protection on public signup.
   - Verify `donepacking.app` in **Amazon SES** (`DKIM`/`SPF`/`DMARC` TXT/CNAME records in Cloudflare) to enable transactional password-reset and email-verification flows.
3. **Future Scale Triggers (Only When Needed)**:
   - **> 200 concurrent users or multi-AZ HA needed**: Move PostgreSQL from local Docker + EBS to **Amazon RDS PostgreSQL 17** (with automated PITR) and move the stateless FastAPI container behind an **ALB + ECS Fargate / Auto Scaling EC2**.

---

## 9. Quick Reference — Infrastructure Repository Map

| Path | Responsibility |
| :--- | :--- |
| [`infra/bootstrap/`](../infra/bootstrap/) | One-time S3 state bucket, GitHub OIDC provider, and Terraform CI role (`cloudwatch`/`sns` included) |
| [`infra/shared_media/`](../infra/shared_media/) | Shared brand-agnostic Media S3 bucket (`packing-app-media-ACCOUNT`, `tour/*` read + CORS) across `dev` & `prod` |
| [`infra/network.tf`](../infra/network.tf) | VPC, IGW, pinned-AZ public subnet, Elastic IP, 80/443-only SG + scoped egress |
| [`infra/compute_db.tf`](../infra/compute_db.tf) | Graviton ARM64 EC2 (gzipped `user_data_base64`, `ignore_changes`, `prod` termination protection), `pgdata` EBS, CloudWatch auto-recover alarm, SNS ops alerts |
| [`infra/iam_oidc.tf`](../infra/iam_oidc.tf) | Least-privilege EC2 instance profile (+ scoped `sns:Publish`) & per-environment GitHub OIDC deploy role |
| [`infra/storage_ecr.tf`](../infra/storage_ecr.tf) | Immutable private ECR repository + encrypted, versioned, TLS-only S3 backup bucket |
| [`infra/ssm_parameters.tf`](../infra/ssm_parameters.tf) | Auto-generated secrets (`POSTGRES_PASSWORD`, `JWT_SECRET`, `ADMIN_PASSWORD`, `ADMIN_PORTAL_SLUG`), `PUBLIC_SITE`, `ALERT_SNS_TOPIC_ARN` |
| [`infra/budgets.tf`](../infra/budgets.tf) | Monthly AWS FinOps cost alert guardrails |
| [`infra/templates/user_data.sh.tftpl`](../infra/templates/user_data.sh.tftpl) | First-boot host setup, swapfile, EBS mount (`70:70`), `setandzip-sync-env.sh`, backup timer |
| [`deploy/docker-compose.yml`](../deploy/docker-compose.yml) | Production 4-container stack (`db`, `backend`, `caddy`, optional `tailscale`) with `10m × 3` log rotation & `INTRO_VIDEO_*` env vars |
| [`deploy/Caddyfile`](../deploy/Caddyfile) | Auto-HTTPS reverse proxy, HSTS & security headers, compression, PWA no-cache, `:8080` internal listener |
| [`deploy/scripts/deploy_ec2.sh`](../deploy/scripts/deploy_ec2.sh) | Idempotent zero-SSH deploy + pre-migration `pg_dump` snapshot + `caddy reload` + 60s healthcheck + automatic image rollback |
| [`deploy/scripts/backup_pg.sh`](../deploy/scripts/backup_pg.sh) | Daily encrypted `pg_dump` upload to S3 with `ERR`-trap SNS email alerting |
| [`.github/workflows/terraform.yml`](../.github/workflows/terraform.yml) | IaC format, validate, Checkov scan, plan (PR comment), and apply workflow (`dev` & `prod`) |
| [`.github/workflows/deploy-stack.yml`](../.github/workflows/deploy-stack.yml) | Backend `pytest` (`requirements-dev.txt`), lean ARM64 Docker build/push to ECR, and zero-SSH SSM deploy |
| [`.github/dependabot.yml`](../.github/dependabot.yml) | Weekly automated dependency update PRs (`pip`, `docker`, `terraform`, `github-actions`) |
