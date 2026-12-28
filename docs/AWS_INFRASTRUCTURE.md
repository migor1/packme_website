# SetAndZip — AWS & Infrastructure Architecture Guide

> **Region:** `il-central-1` (Tel Aviv, pinned AZ `il-central-1a`)  
> **Environments:** Isolated `dev` (`10.20.0.0/16`) and `prod` (`10.30.0.0/16`)  
> **Operating Model:** Public HTTPS via Caddy 2.9 (80/443 Only) · Zero-SSH SSM Operations · Graviton ARM64 · GitHub Actions OIDC

---

## 1. Executive Summary & Core Design Principles

**SetAndZip** is deployed on AWS using a lean, security-first, FinOps-optimized single-node architecture per environment (`dev` and `prod`). Instead of paying for managed NAT Gateways (~$32/mo), Application Load Balancers (~$18/mo), or RDS instances during early rollout, SetAndZip delivers production-grade HTTPS, durability, isolation, and automated delivery for **~$13.50/month in `dev`** and **~$24.50/month in `prod`**:

| Principle | How It Is Enforced in SetAndZip |
| :--- | :--- |
| **Minimal Public Edge (80/443 Only)** | EC2 runs in a public subnet with a static **Elastic IP** (`enable_public_https = true`) so Caddy 2.9 terminates automatic Let's Encrypt HTTPS cleanly on any device without a NAT Gateway or ALB. Only TCP `80` (ACME challenge + redirect) and `443` (HTTPS) are open inbound; **SSH (`22`) and PostgreSQL (`5432`) remain permanently closed**, and outbound egress is scoped to explicit required ports (`443`, `80`, `53`, `123`, optional `41641`). |
| **Zero-SSH Operations** | No EC2 key pairs exist. Deployments and maintenance run exclusively via **AWS Systems Manager (SSM)** (`SendCommand` / `Session Manager`) using short-lived **GitHub Actions OIDC** credentials. |
| **Zero Static AWS Credentials** | GitHub Actions authenticates to AWS via OIDC federation (`token.actions.githubusercontent.com`), supporting both standard and GitHub ID-pinned `sub` claims scoped tightly to repository, branch, and GitHub Environment. |
| **Compute / Data Separation** | PostgreSQL 17 data lives on a dedicated, encrypted **EBS `gp3` volume** (`/mnt/pgdata`) marked `prevent_destroy = true`, completely decoupled from the ephemeral EC2 root volume and backed up daily to encrypted S3. |
| **Graviton ARM64 Efficiency** | Compute runs on `t4g.micro` (`dev`) / `t4g.small` (`prod`) Ubuntu 24.04 ARM64 hosts, paired with native `linux/arm64` Docker images built via Buildx + QEMU and stored in immutable Amazon ECR repositories. |
| **Full Environment Isolation** | `dev` and `prod` use separate VPCs, subnets, Elastic IPs, EC2 hosts, EBS volumes, ECR repos, S3 backup buckets, SSM parameter prefixes (`/setandzip/dev/*` vs. `/setandzip/prod/*`), IAM deploy roles, and Terraform remote state keys. |

---

## 2. High-Level AWS Architecture

```mermaid
flowchart TD
    subgraph External["Users & CI/CD"]
        USER["End Users, Guest Links & Admin\n(Browser / Mobile PWA)"]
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
            SSM["SSM Parameter Store\n/setandzip/ENV/*\n(SecureString Secrets + PUBLIC_SITE)"]
            S3BK["S3 Backup Bucket\nsetandzip-ENV-pgbackups-ACCOUNT\n(AES-256, Versioned, Lifecycle)"]
        end

        subgraph VPC["VPC (dev: 10.20.0.0/16 | prod: 10.30.0.0/16)"]
            IGW["Internet Gateway\n(No NAT Gateway Cost)"]
            EIP["Static Elastic IP\n(aws_eip.app)"]
            subgraph Subnet["Public Subnet (Pinned AZ: il-central-1a)"]
                subgraph SG["Hardened Security Group (Ingress: 80/443 Only | Scoped Egress)"]
                    subgraph EC2["EC2 Graviton ARM64 (Ubuntu 24.04, IMDSv2 Required)"]
                        subgraph Docker["Docker Compose (internal bridge network)"]
                            CADDY["caddy:2.9-alpine\n(:80/:443 Auto Let's Encrypt TLS\n+ 127.0.0.1:8080 Healthcheck)"]
                            TS["tailscale container\n(Optional private profile)"]
                            APP["SetAndZip Backend Container\nFastAPI + Alembic + Frontend PWA\n(non-root appuser :8000)"]
                            PG["postgres:17-alpine\n(shared_buffers=128MB, max_conn=40)"]
                        end
                        CRON["systemd Timer\n03:15 UTC Daily pg_dump"]
                    end
                    EBS["Persistent EBS gp3 Volume\nEncrypted · /mnt/pgdata\n(prevent_destroy = true)"]
                end
            end
        end
    end

    USER -- "Public HTTPS (:443)\n*.sslip.io or setandzip.com" --> EIP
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
    EC2 -- "Pull Secrets at Boot/Deploy" --> SSM
```

---

## 3. Environment Comparison (`dev` vs. `prod`)

Configured via [`infra/environments/dev.tfvars`](../infra/environments/dev.tfvars) and [`infra/environments/prod.tfvars`](../infra/environments/prod.tfvars):

| Dimension | `dev` Environment | `prod` Environment |
| :--- | :--- | :--- |
| **Source Branch** | `dev` | `prod` |
| **AWS Region & AZ** | `il-central-1` (pinned `il-central-1a`) | `il-central-1` (pinned `il-central-1a`) |
| **VPC CIDR / Subnet** | `10.20.0.0/16` / `10.20.1.0/24` | `10.30.0.0/16` / `10.30.1.0/24` |
| **EC2 Instance Type** | `t4g.micro` (2 vCPU, 1 GiB RAM + 1 GB swap) | `t4g.small` (2 vCPU, 2 GiB RAM + 1 GB swap) |
| **Root EBS (`gp3`, encrypted)** | `15 GB` (`delete_on_termination = true`) | `25 GB` (`delete_on_termination = true`) |
| **PG Data EBS (`gp3`, encrypted)** | `10 GB` (`prevent_destroy = true`) | `30 GB` (`prevent_destroy = true`) |
| **Public HTTPS (`enable_public_https`)** | `true` (Elastic IP + Caddy `setandzip-dev-<eip>.sslip.io`) | `true` (Elastic IP + Caddy `public_domain = "setandzip.com"`) |
| **Search-Engine Indexing** | Blocked (`X-Robots-Tag: noindex, nofollow` + `/robots.txt`) | Allowed on public app (`/s/{token}` & Ops stay `noindex`) |
| **FastAPI OpenAPI Docs (`/docs`)** | `404` disabled (`APP_ENV=dev`) | `404` disabled (`APP_ENV=prod`) |
| **Cookie Secure Setting** | `true` over HTTPS (SSM default initializes `false`, flip to `true` once HTTPS active) | `true` (strict HTTPS-only session cookies) |
| **Public Self-Signup** | `true` (4-field signup + IP rate limiting; toggleable via SSM) | `true` (toggleable via SSM) |
| **S3 Backup Retention** | `14 days` (7 days noncurrent) | `30 days` (7 days noncurrent) |
| **ECR Retention Policy** | Keep latest `5` images (`IMMUTABLE` tags) | Keep latest `5` images (`IMMUTABLE` tags) |
| **SSM Parameter Prefix** | `/setandzip/dev/*` | `/setandzip/prod/*` |
| **Terraform State Key** | `setandzip/dev/terraform.tfstate` | `setandzip/prod/terraform.tfstate` |
| **AWS Budget Alert Cap** | `$15 / month` | `$30 / month` |
| **GitHub Approval Gate** | Automatic apply & deploy on push to `dev` | Manual GitHub Environment approval recommended |

---

## 4. Infrastructure Component Deep-Dive

### 4.1 Network Layer (`infra/network.tf`)
- **Single-AZ Public Subnet + IGW + Elastic IP**:
  - Availability zone is explicitly pinned to `${var.aws_region}a` (`il-central-1a`) so AWS adding AZs can never cause Terraform plan drift.
  - `map_public_ip_on_launch = false` on the subnet; public IPv4 is attached explicitly via `aws_eip.app` (avoiding the ~$32/mo NAT Gateway cost while giving a stable IP for DNS / `sslip.io` TLS certificates).
- **Hardened Security Group (`setandzip-{env}-zero-inbound-sg`)**:
  - **Ingress (when `enable_public_https = true`)**: Only TCP `80` (Let's Encrypt ACME HTTP-01 + immediate redirect to HTTPS) and TCP `443` (HTTPS via Caddy). **SSH (`22`) and PostgreSQL (`5432`) are never opened.** *(Setting `enable_public_https = false` drops ingress back to 0 rules for Tailscale/SSM-only mode.)*
  - **Scoped Egress (no unrestricted `-1` / all-ports egress)**:
    - TCP `443` (AWS SSM, ECR, S3, Docker Hub, Let's Encrypt, apt HTTPS)
    - TCP `80` (Ubuntu apt mirrors & OCSP)
    - UDP & TCP `53` (DNS)
    - UDP `123` (NTP time sync)
    - UDP `41641` (optional Tailscale WireGuard)
  - *Implementation note*: The Security Group `description` field is immutable in AWS (`ForceNew` if altered while attached to EC2) and is intentionally kept stable so rule updates always apply in-place cleanly.

### 4.2 Compute, Persistent Storage & Checkov FinOps Policy (`infra/compute_db.tf`)
- **AMI**: Dynamically selects the latest Canonical Ubuntu 24.04 LTS (`noble`) ARM64 `gp3` image (`owners = ["099720109477"]`).
- **IMDSv2 Enforced**: `http_tokens = "required"` with `http_put_response_hop_limit = 2`.
- **Decoupled PostgreSQL Volume**: Dedicated encrypted EBS `gp3` volume attached at `/dev/sdf` and mounted via persistent NVMe serial ID (`/dev/disk/by-id/nvme-Amazon_Elastic_Block_Store_<vol_id>`) onto `/mnt/pgdata`.
  - Protected by `lifecycle { prevent_destroy = true }`.
  - `user_data_replace_on_change = false` prevents accidental instance replacements when editing bootstrap templates.
- **Checkov `$0`-Cost FinOps Policy**:
  - Free-of-charge hardening checks are implemented directly (pinned AZ, `map_public_ip_on_launch = false`, scoped egress ports, IMDSv2, encrypted volumes & buckets).
  - Checks that would incur recurring AWS charges or break single-host HTTPS (paid KMS CMKs `CKV_AWS_189` / `CKV_AWS_337`, paid 1-minute CloudWatch detailed monitoring `CKV_AWS_126`, NAT Gateway + ALB `CKV_AWS_88`, ACME port `80` `CKV_AWS_260`, post-provision `ebs_optimized` replacement `CKV_AWS_135` on Graviton `t4g`) carry explicit inline `# checkov:skip=...` justifications in Terraform.

### 4.3 Container Runtime Stack (`deploy/docker-compose.yml` & `backend/Dockerfile`)
All services communicate strictly over an isolated Docker bridge network (`internal`):

1. **`db` (`postgres:17-alpine`)**:
   - Tuned for compact Graviton RAM (`shared_buffers=128MB`, `max_connections=40`, `work_mem=4MB`).
   - Persists data at `/mnt/pgdata/postgres` (`PGDATA=/var/lib/postgresql/data/pgdata`), with UID/GID `70:70` ownership enforced during boot and every deploy.
   - Verified via `pg_isready` healthcheck with `start_period: 30s` before `backend` starts.
2. **`backend` (Private ECR ARM64 image)**:
   - Built from `python:3.12-slim`, runs as non-root `appuser`, bundles `backend/app`, `backend/migrations` (Alembic `0001`–`0014`), and `frontend/` static assets (`index.html`, `i18n-extra.js`, `features-family.js`, `shared.html`, `ops_console.html`, `sw.js`, `manifest.webmanifest`, `icons/`).
   - Startup command runs `alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'`.
   - Self-monitors via Docker `HEALTHCHECK` hitting `http://127.0.0.1:8000/api/health`.
3. **`caddy` (`caddy:2.9-alpine`)**:
   - Serves `{$PUBLIC_SITE::80}` on ports `80` & `443` with automatic Let's Encrypt TLS certificate issuance/renewal persisted in Docker volumes `caddy_data` and `caddy_config`.
   - Applies `gzip`/`zstd` compression and hardened security headers (`Strict-Transport-Security: max-age=86400`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, `-Server`).
   - Sets `Cache-Control: no-cache, must-revalidate` on PWA shell & script entrypoints (`/`, `/index.html`, `/i18n-extra.js`, `/features-family.js`, `/sw.js`, `/manifest.webmanifest`).
   - Exposes a separate internal `:8080` listener bound strictly to host loopback (`127.0.0.1:8080:8080`) for deploy healthchecks and optional SSM port-forwarding without TLS redirects.
4. **`tailscale` (`tailscale/tailscale:stable`, optional profile `tailscale`)**:
   - Remains disabled unless `TS_AUTHKEY` in SSM is set to a real key, allowing optional private tailnet access alongside or instead of public HTTPS.

### 4.4 Secrets & Configuration (`infra/ssm_parameters.tf`)
All secrets and runtime flags live in **AWS SSM Parameter Store** under `/setandzip/{env}/`. Secret values use `lifecycle { ignore_changes = [value] }` so out-of-band rotation never causes Terraform drift, while `PUBLIC_SITE` is actively managed by Terraform:

| Parameter Path | Type | Provisioning | Purpose |
| :--- | :--- | :--- | :--- |
| `/setandzip/{env}/PUBLIC_SITE` | `String` | Managed by Terraform (`public_domain` or `setandzip-{env}-{eip}.sslip.io` or `:80`) | Hostname served by Caddy with automatic Let's Encrypt TLS |
| `/setandzip/{env}/POSTGRES_PASSWORD` | `SecureString` | Auto-generated (`random_password`, 32 chars) | PostgreSQL 17 password |
| `/setandzip/{env}/JWT_SECRET` | `SecureString` | Auto-generated (`random_password`, 48 chars) | HMAC signing key for HttpOnly JWT session cookies |
| `/setandzip/{env}/ADMIN_PORTAL_SLUG` | `SecureString` | Auto-generated (`ops-<12 random chars>`) | Secret non-obvious URL path for the 404-cloaked Ops Console |
| `/setandzip/{env}/ADMIN_EMAIL` | `SecureString` | Placeholder → updated via AWS CLI/Console | Initial admin login email |
| `/setandzip/{env}/ADMIN_PASSWORD` | `SecureString` | Placeholder → updated via AWS CLI/Console | Initial admin login password |
| `/setandzip/{env}/TS_AUTHKEY` | `SecureString` | Placeholder → optional update via AWS CLI | Optional Tailscale reusable auth key |
| `/setandzip/{env}/COOKIE_SECURE` | `String` | `false` (`dev`) / `true` (`prod`) — set `true` over HTTPS | Enforce `Secure` attribute on auth cookies |
| `/setandzip/{env}/ALLOW_PUBLIC_SIGNUP` | `String` | `true` by default (`var.allow_public_signup`) | Toggle open user registration vs. invite/admin-only |

### 4.5 Container Registry, Backups & FinOps (`infra/storage_ecr.tf`, `infra/budgets.tf`)
- **Amazon ECR (`setandzip-{env}-app`)**: Private repository, `IMMUTABLE` image tags (`{env}-{git_sha}-{run_number}-{run_attempt}` so workflow re-runs never collide), AES-256 encryption, `scan_on_push = true`, lifecycle policy expiring images beyond the **5 most recent**.
- **S3 Backups (`setandzip-{env}-pgbackups-{account_id}`)**: Public access fully blocked, versioning enabled, AES-256 server-side encryption, bucket policy denying any non-TLS (`aws:SecureTransport = false`) request, lifecycle rule expiring dumps after `14` (`dev`) / `30` (`prod`) days and noncurrent versions after `7` days.
- **AWS Budgets**: Sends email alerts at **80% actual** spend and **100% forecasted** spend against the monthly cap (`$15` dev / `$30` prod) whenever `budget_alert_email` is configured.

---

## 5. End-to-End Operational Flows

### Flow 1 — One-Time Account Bootstrap (`infra/bootstrap/`)

Executed **once** with admin AWS credentials before enabling GitHub Actions pipelines (via `terraform apply` or equivalent AWS CLI setup if local Terraform provider binaries are blocked by workstation endpoint policies).

```mermaid
flowchart LR
    DEV["Engineer Workstation\n(Local AWS Admin Creds)"] --> INIT["Bootstrap Setup\n(infra/bootstrap/)"]
    INIT --> S3["Create S3 State Bucket\nsetandzip-tfstate-ACCOUNT-il-central-1\n(Versioned, AES-256, TLS-Only, prevent_destroy)"]
    INIT --> OIDC["Register GitHub OIDC Provider\ntoken.actions.githubusercontent.com"]
    INIT --> ROLE["Create gha-setandzip-terraform-role\n(Scoped to migor1/packme_website)"]
    ROLE --> GH["Store Role ARN & Bucket Name\nin GitHub Secrets / Variables"]
```

- Uses Terraform 1.10+ **native S3 state locking** (`use_lockfile = true` in `infra/backend.tf`) — eliminating DynamoDB lock table overhead.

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
    GH->>AWS: terraform init (key=setandzip/ENV/terraform.tfstate)
    GH->>GH: terraform validate + Checkov IaC scan ($0 FinOps skips)
    GH->>AWS: terraform plan -var-file=environments/ENV.tfvars -out=tfplan

    alt Pull Request
        GH->>Dev: Post Terraform Plan as PR comment (no apply)
    else Push to dev/prod or Manual Dispatch
        GH->>GH: Upload tfplan artifact (1-day retention)
        GH->>GH: Wait for GitHub Environment gate (prod approval)
        GH->>AWS: terraform apply -auto-approve tfplan
        AWS->>Infra: Reconcile VPC, EIP, SG, EC2, EBS, ECR, S3, SSM, IAM, Budgets
    end
```

---

### Flow 3 — EC2 First-Boot Provisioning (`infra/templates/user_data.sh.tftpl`)

Runs automatically via cloud-init on a freshly launched EC2 instance (and preserves data cleanly on instance replacement):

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
    FILES --> SYNC["6. Install & run /usr/local/bin/setandzip-sync-env.sh\nPull /setandzip/ENV/* from SSM -> chmod 600 /opt/setandzip/.env"]
    SYNC --> TIMER["7. Enable systemd timer setandzip-pg-backup.timer\n(Daily 03:15 UTC + up to 5m jitter)"]
    TIMER --> READY["Host Ready for Zero-SSH SSM Deploy"]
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
    GH->>GH: detect-env + Run python -m pytest -v (backend/pytest.ini)
    Note over GH: Pipeline aborts immediately if any API test fails

    GH->>ECR: OIDC login via gha-setandzip-ENV-deploy-role
    GH->>ECR: Buildx + QEMU build linux/arm64 & push tag ENV-SHA-RUN-ATTEMPT
    GH->>SSM: aws ssm send-command (POSIX set -eu via AWS-RunShellScript)
    SSM->>EC2: Decode updated docker-compose, Caddyfile, serve.json & scripts
    EC2->>EC2: setandzip-sync-env.sh refreshes /opt/setandzip/.env from SSM
    EC2->>EC2: Enforce chown -R 70:70 & chmod 700 on /mnt/pgdata/postgres
    EC2->>ECR: docker login & docker compose pull backend
    EC2->>EC2: docker compose up -d --remove-orphans + caddy reload
    Note over EC2: Backend runs alembic upgrade head before Uvicorn starts
    EC2->>EC2: Poll http://127.0.0.1:8080/api/health (up to 60s)
    EC2-->>SSM: Exit 0 (prune dangling images) or Exit 1 (dump last 50 log lines)
    SSM-->>GH: Poll get-command-invocation until Success / Failed
```

---

### Flow 5 — Runtime Request, Auth & Edge Hardening Paths

```mermaid
flowchart LR
    subgraph Primary["Primary Public HTTPS Path"]
        U1["Users, Guest Links & Admin\n(Any Phone / Laptop)"] --> EIP["Static Elastic IP\n(TCP 80 -> 443)"]
    end

    subgraph Fallback["Optional Operator Fallbacks"]
        U2["Operator Laptop\n(aws ssm start-session)"] --> SSMTUN["SSM Port Forward\nlocalhost:8080 -> 127.0.0.1:8080"]
        U3["Tailscale Tailnet\n(Optional Profile)"] --> TS["Tailscale Sidecar"]
    end

    EIP --> CADDY["Caddy 2.9\n(Auto Let's Encrypt TLS + HSTS\n+ Security Headers + PWA no-cache)"]
    SSMTUN --> CADDY
    TS -.-> CADDY

    CADDY --> FASTAPI["FastAPI + Uvicorn (:8000)"]

    FASTAPI --> SPA["Static PWA Assets\n/, /i18n-extra.js, /features-family.js, /sw.js\n(Dynamic absolute og:url & og:image)"]
    FASTAPI --> API["Authenticated REST API\n/api/* (HttpOnly JWT Cookie)"]
    FASTAPI --> SHARE["No-Login Guest Links\n/s/{token} & /api/shared/{token}\n(192-bit token, 14d expiry, noindex)"]
    FASTAPI --> OPS["404-Cloaked Ops Console\n/{ADMIN_PORTAL_SLUG} & /api/ops/*\n(Admin role required; 404 otherwise)"]

    API --> DB[("PostgreSQL 17\n/mnt/pgdata/postgres")]
    SHARE --> DB
    OPS --> DB
```

**Security Highlights at the Application Edge:**
- **Session Auth & Rate-Limited Signup**: HttpOnly JWT cookie (`SameSite=Lax`, `Secure=true` over HTTPS), signed with the 48-character SSM `JWT_SECRET`. Public registration (`POST /api/auth/register`) enforces IP rate limiting and is toggleable at runtime via `ALLOW_PUBLIC_SIGNUP`.
- **Disabled OpenAPI Docs on AWS**: `/docs`, `/redoc`, and `/openapi.json` are enabled only when `APP_ENV` is `local`, `development`, or `test` — returning `HTTP 404` externally on AWS `dev` and `prod`.
- **Search-Engine Indexing Guard on Non-Prod**: Whenever `APP_ENV != "prod"`, FastAPI automatically attaches `X-Robots-Tag: noindex, nofollow`, injects `<meta name="robots" content="noindex, nofollow">` into HTML pages, and serves `Disallow: /` at `GET /robots.txt` so temporary `*.sslip.io` dev URLs are never indexed ahead of `setandzip.com`.
- **Ops Cloaking**: Requests to `/admin`, `/admin.html`, wrong portal slugs, or non-admin sessions hitting `/{ADMIN_PORTAL_SLUG}` receive an identical `HTTP 404` response with `Cache-Control: no-store` and `X-Robots-Tag: noindex`.
- **Scoped Guest Links (`/s/{token}`) & WhatsApp Previews**: 192-bit random URL-safe tokens scoped strictly to a single trip (and optional traveler/bag/essential or store filter), auto-expiring after 14 days, revocable in 1 click, served with `noindex, nofollow, noarchive`, and rendered with dynamic absolute `https://` `og:url` and `og:image` (`/icons/icon-512.png`) tags.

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
   - Terraform launches a new Graviton EC2 instance and re-attaches the existing encrypted `pgdata` EBS volume (`prevent_destroy = true`) and static Elastic IP.
   - `user_data.sh.tftpl` detects the existing `ext4` filesystem via `blkid`, skips formatting, mounts `/mnt/pgdata`, restores `70:70` ownership, syncs secrets from SSM, and the next SSM deploy starts containers with **zero data loss**.
2. **Logical Database Corruption / Accidental Deletion (RPO ≤ 24h)**:
   - Connect via `aws ssm start-session --target <instance-id>`.
   - Download the latest verified dump from `s3://setandzip-{env}-pgbackups-{account_id}/pg-backups/`.
   - Restore cleanly via `docker compose exec -T db pg_restore -U setandzip -d setandzip --clean --if-exists < backup.dump`.

---

## 6. Security & IAM Least-Privilege Matrix

| IAM Principal | Trust / Scope | Allowed Actions | Explicit Boundaries |
| :--- | :--- | :--- | :--- |
| **`setandzip-{env}-ec2-role`** | EC2 Service (`ec2.amazonaws.com`) | `AmazonSSMManagedInstanceCore`, `ecr:GetAuthorizationToken`, `ecr:BatchGetImage` / `GetDownloadUrlForLayer` on `setandzip-{env}-app` only, `ssm:GetParameter*` on `/setandzip/{env}/*` only, `s3:PutObject` / `ListBucket` on `pg-backups/*` only | Cannot push to ECR, cannot read other environments' SSM params, cannot delete S3 backups, cannot modify IAM/VPC. |
| **`gha-setandzip-{env}-deploy-role`** | GitHub OIDC (`repo:migor1/packme_website` + matching `environment:{env}` or branch `{env}`, including ID-pinned `sub` claims `repo:<owner>@<id>/<repo>@<id>:environment:{env}@*`) | `ecr:*` upload/read on `setandzip-{env}-app` only, `ssm:SendCommand` **strictly** to `AWS-RunShellScript` + `aws_instance.app.arn`, `ssm:GetCommandInvocation` | Cannot touch Terraform state, cannot read SSM secrets directly, cannot target any other EC2 instance or environment. |
| **`gha-setandzip-terraform-role`** | GitHub OIDC (`repo:migor1/packme_website` PRs + `main`/`dev`/`prod` + `environment:*`, supporting both standard and ID-pinned `sub` claims) | S3 remote state bucket access + AWS resource provisioning (`ec2`, `ecr`, `s3`, `ssm`, `iam`, `budgets`) | Scoped to a single GitHub repository via OIDC `sub` claim; `prod` applies gated by GitHub Environment reviewers. |

---

## 7. FinOps Cost Estimate (Monthly)

| Resource | `dev` (`t4g.micro`) | `prod` (`t4g.small`) | Notes |
| :--- | :---: | :---: | :--- |
| **EC2 Graviton (24/7)** | ~$7.50 | ~$15.00 | On-demand `il-central-1` estimate (`dev` drops to ~$3.50/mo if stopped overnight) |
| **EBS `gp3` (Root + PG Data)** | ~$2.20 (`25 GB`) | ~$4.80 (`55 GB`) | Encrypted `gp3` (free AWS-managed KMS key) |
| **Static Elastic IPv4 Address** | ~$3.60 | ~$3.60 | AWS public IPv4 hourly charge (eliminates ~$32/mo NAT Gateway + ~$18/mo ALB) |
| **ECR + S3 Backups + SSM** | < $0.50 | < $1.00 | Lifecycle caps (5 images, 14–30d dumps), Standard SSM parameters free |
| **Caddy Auto Let's Encrypt TLS** | $0.00 | $0.00 | Automated issuance & renewal persisted in `caddy_data` |
| **Estimated Monthly Total** | **~$13.50 / mo** | **~$24.50 / mo** | Protected by AWS Budgets (`$15` / `$30`) |

---

## 8. Production Custom-Domain Launch (`setandzip.com`) & Future Scale

Public HTTPS, Caddy automatic Let's Encrypt TLS, PWA `@nocache` headers (including `/i18n-extra.js` and `/features-family.js`), `COOKIE_SECURE=true`, and `ALLOW_PUBLIC_SIGNUP=true` are **already implemented** in the stack. Moving from the `dev` `*.sslip.io` URL to production `setandzip.com` takes just 3 steps:

1. **Provision `prod` & Point DNS**:
   - Register `setandzip.com` (Cloudflare Registrar or AWS Route 53).
   - Set `public_domain = "setandzip.com"` in [`infra/environments/prod.tfvars`](../infra/environments/prod.tfvars) and provision `prod` via Terraform.
   - Create an `A` record for `setandzip.com` (and optionally `www`) pointing to the `prod` `public_ip` output. Caddy 2.9 will automatically obtain and renew the Let's Encrypt certificate for `setandzip.com`.
2. **Optional Edge WAF & DDoS Protection**:
   - Place **Cloudflare** (Free tier: Full Strict TLS + WAF/DDoS protection + edge caching) in front of the Elastic IP once DNS is live.
3. **Future Scale Triggers (Only When Needed)**:
   - **> 200 concurrent users or multi-AZ HA needed**: Move PostgreSQL from local Docker + EBS to **Amazon RDS PostgreSQL 17** (with automated PITR) and move the stateless FastAPI container behind an **ALB + ECS Fargate / Auto Scaling EC2**.
   - **Centralized Observability**: Add CloudWatch Agent or lightweight log shipping from Docker `json-file` logs + an external uptime monitor hitting `/api/health`.

---

## 9. Quick Reference — Infrastructure Repository Map

| Path | Responsibility |
| :--- | :--- |
| [`infra/bootstrap/`](../infra/bootstrap/) | One-time S3 state bucket, GitHub OIDC provider, and Terraform CI role |
| [`infra/network.tf`](../infra/network.tf) | VPC, IGW, pinned-AZ public subnet, Elastic IP, 80/443-only SG + scoped egress |
| [`infra/compute_db.tf`](../infra/compute_db.tf) | Graviton ARM64 EC2 instance, IMDSv2 hardening, persistent encrypted `pgdata` EBS volume |
| [`infra/iam_oidc.tf`](../infra/iam_oidc.tf) | Least-privilege EC2 instance profile & per-environment GitHub OIDC deploy role |
| [`infra/storage_ecr.tf`](../infra/storage_ecr.tf) | Immutable private ECR repository + encrypted, versioned, TLS-only S3 backup bucket |
| [`infra/ssm_parameters.tf`](../infra/ssm_parameters.tf) | Auto-generated secrets & managed `PUBLIC_SITE` under `/setandzip/{env}/*` |
| [`infra/budgets.tf`](../infra/budgets.tf) | Monthly AWS FinOps cost alert guardrails |
| [`infra/templates/user_data.sh.tftpl`](../infra/templates/user_data.sh.tftpl) | First-boot host setup, swapfile, EBS mount (`70:70`), `setandzip-sync-env.sh`, backup timer |
| [`deploy/docker-compose.yml`](../deploy/docker-compose.yml) | Production 4-container stack (`db`, `backend`, `caddy`, optional `tailscale`) |
| [`deploy/Caddyfile`](../deploy/Caddyfile) | Auto-HTTPS reverse proxy, HSTS & security headers, compression, PWA no-cache, `:8080` internal listener |
| [`deploy/scripts/deploy_ec2.sh`](../deploy/scripts/deploy_ec2.sh) | Idempotent zero-SSH deploy + `pgdata` chown + `caddy reload` + healthcheck invoked by SSM |
| [`deploy/scripts/backup_pg.sh`](../deploy/scripts/backup_pg.sh) | Daily encrypted `pg_dump` upload to S3 |
| [`.github/workflows/terraform.yml`](../.github/workflows/terraform.yml) | IaC format, validate, Checkov scan, plan (PR comment), and apply workflow (`dev` & `prod`) |
| [`.github/workflows/deploy-stack.yml`](../.github/workflows/deploy-stack.yml) | Backend `pytest`, ARM64 Docker build/push to ECR, and zero-SSH SSM deploy workflow |
