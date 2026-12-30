"""Pluggable private object storage for DonePacking Wardrobe photos.

Supports:
- 'local': Authenticated local filesystem storage for localhost dev & pytest,
  using the exact same 3-step presigned PUT workflow as cloud storage.
- 's3': Direct browser-to-bucket presigned PUT/GET via boto3 for Cloudflare R2
  ($0 egress, recommended) or a dedicated private AWS S3 bucket.
"""

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import uuid

import jwt

from app.config import get_settings

ALLOWED_IMAGE_CONTENT_TYPES = {"image/webp", "image/jpeg"}
MAX_MAIN_IMAGE_BYTES = 550 * 1024    # 550 KB hard cap (compressed 1080px WebP is ~80-150 KB)
MAX_THUMB_IMAGE_BYTES = 160 * 1024   # 160 KB hard cap (compressed 320px WebP is ~15-30 KB)
UPLOAD_TOKEN_EXPIRE_SECS = 90
PRESIGNED_GET_EXPIRE_SECS = 3600


def _ext_for_content_type(content_type: str) -> str:
    return "jpg" if content_type == "image/jpeg" else "webp"


def build_wardrobe_object_keys(user_id: uuid.UUID, item_id: uuid.UUID, content_type: str = "image/webp") -> tuple[str, str]:
    ext = _ext_for_content_type(content_type)
    prefix = f"users/{user_id}/wardrobe/{item_id}"
    return f"{prefix}_full.{ext}", f"{prefix}_thumb.{ext}"


def validate_user_key_prefix(user_id: uuid.UUID, key: str | None) -> bool:
    if not key:
        return True
    norm = key.strip().lstrip("/")
    if ".." in norm or "\\" in norm:
        return False
    return norm.startswith(f"users/{user_id}/wardrobe/")


def is_valid_image_bytes(data: bytes, content_type: str) -> bool:
    if not data or len(data) < 12:
        return False
    if content_type == "image/webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if content_type == "image/jpeg":
        return data[:3] == b"\xff\xd8\xff"
    return False


class WardrobeStorage:
    def _local_root(self) -> Path:
        settings = get_settings()
        base = Path(settings.wardrobe_local_dir)
        if not base.is_absolute():
            base = Path(__file__).resolve().parents[1] / base
        base.mkdir(parents=True, exist_ok=True)
        return base

    def _safe_local_path(self, key: str) -> Path:
        root = self._local_root().resolve()
        target = (root / key.lstrip("/")).resolve()
        if not target.is_relative_to(root):
            raise ValueError("Invalid storage key path")
        return target

    def _s3_client(self):
        import boto3
        from botocore.config import Config

        settings = get_settings()
        kwargs: dict = {
            "region_name": settings.wardrobe_s3_region or "auto",
            "config": Config(signature_version="s3v4"),
        }
        if settings.wardrobe_s3_endpoint_url.strip():
            kwargs["endpoint_url"] = settings.wardrobe_s3_endpoint_url.strip()
        if settings.wardrobe_s3_access_key_id.strip() and settings.wardrobe_s3_secret_access_key.strip():
            kwargs["aws_access_key_id"] = settings.wardrobe_s3_access_key_id.strip()
            kwargs["aws_secret_access_key"] = settings.wardrobe_s3_secret_access_key.strip()
        return boto3.client("s3", **kwargs)

    @property
    def backend(self) -> str:
        settings = get_settings()
        if settings.wardrobe_storage_backend.lower() in ("s3", "r2") and settings.wardrobe_s3_bucket.strip():
            return "s3"
        return "local"

    def create_local_upload_token(self, user_id: uuid.UUID, key: str, content_type: str, max_bytes: int) -> str:
        settings = get_settings()
        now = datetime.now(timezone.utc)
        payload = {
            "purpose": "wardrobe_upload",
            "sub": str(user_id),
            "key": key,
            "ct": content_type,
            "max": max_bytes,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(seconds=UPLOAD_TOKEN_EXPIRE_SECS)).timestamp()),
        }
        return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

    def verify_local_upload_token(self, token: str) -> dict | None:
        settings = get_settings()
        try:
            data = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
            if data.get("purpose") != "wardrobe_upload":
                return None
            return data
        except jwt.PyJWTError:
            return None

    def create_presigned_upload_urls(
        self,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
        content_type: str = "image/webp",
        main_size: int | None = None,
        thumb_size: int | None = None,
    ) -> dict:
        image_key, thumb_key = build_wardrobe_object_keys(user_id, item_id, content_type)
        if self.backend == "s3":
            settings = get_settings()
            client = self._s3_client()
            bucket = settings.wardrobe_s3_bucket.strip()
            main_params = {"Bucket": bucket, "Key": image_key, "ContentType": content_type}
            thumb_params = {"Bucket": bucket, "Key": thumb_key, "ContentType": content_type}
            if main_size and 0 < main_size <= MAX_MAIN_IMAGE_BYTES:
                main_params["ContentLength"] = main_size
            if thumb_size and 0 < thumb_size <= MAX_THUMB_IMAGE_BYTES:
                thumb_params["ContentLength"] = thumb_size
            image_url = client.generate_presigned_url("put_object", Params=main_params, ExpiresIn=UPLOAD_TOKEN_EXPIRE_SECS)
            thumb_url = client.generate_presigned_url("put_object", Params=thumb_params, ExpiresIn=UPLOAD_TOKEN_EXPIRE_SECS)
            return {
                "item_id": item_id,
                "image_key": image_key,
                "thumb_key": thumb_key,
                "image_upload_url": image_url,
                "thumb_upload_url": thumb_url,
                "content_type": content_type,
                "expires_in": UPLOAD_TOKEN_EXPIRE_SECS,
            }

        tok_main = self.create_local_upload_token(user_id, image_key, content_type, MAX_MAIN_IMAGE_BYTES)
        tok_thumb = self.create_local_upload_token(user_id, thumb_key, content_type, MAX_THUMB_IMAGE_BYTES)
        return {
            "item_id": item_id,
            "image_key": image_key,
            "thumb_key": thumb_key,
            "image_upload_url": f"/api/wardrobe/local-upload?token={tok_main}",
            "thumb_upload_url": f"/api/wardrobe/local-upload?token={tok_thumb}",
            "content_type": content_type,
            "expires_in": UPLOAD_TOKEN_EXPIRE_SECS,
        }

    def save_local_object(self, key: str, data: bytes) -> None:
        target = self._safe_local_path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def read_local_object(self, key: str) -> tuple[bytes, str] | None:
        if not key:
            return None
        try:
            target = self._safe_local_path(key)
        except ValueError:
            return None
        if not target.exists() or not target.is_file():
            return None
        ct = "image/jpeg" if target.suffix.lower() in (".jpg", ".jpeg") else "image/webp"
        return target.read_bytes(), ct

    def get_read_url(self, item_id: uuid.UUID, key: str | None, variant: str = "thumb") -> str | None:
        if not key:
            return None
        if self.backend == "s3":
            settings = get_settings()
            client = self._s3_client()
            return client.generate_presigned_url(
                "get_object",
                Params={"Bucket": settings.wardrobe_s3_bucket.strip(), "Key": key},
                ExpiresIn=PRESIGNED_GET_EXPIRE_SECS,
            )
        return f"/api/wardrobe/media/{item_id}/{variant}"

    def delete_keys(self, keys: list[str | None]) -> None:
        clean = [k.strip() for k in keys if k and k.strip()]
        if not clean:
            return
        if self.backend == "s3":
            try:
                settings = get_settings()
                client = self._s3_client()
                # Batch delete in chunks of 1000 (S3/R2 DeleteObjects limit)
                for i in range(0, len(clean), 1000):
                    chunk = clean[i : i + 1000]
                    client.delete_objects(
                        Bucket=settings.wardrobe_s3_bucket.strip(),
                        Delete={"Objects": [{"Key": k} for k in chunk], "Quiet": True},
                    )
            except Exception:
                pass
            return

        for k in clean:
            try:
                p = self._safe_local_path(k)
                if p.exists() and p.is_file():
                    p.unlink()
            except Exception:
                pass

    def collect_storage_stats(self, referenced_keys: set[str]) -> dict:
        """Audit wardrobe object storage usage and orphaned files (cached by caller)."""
        norm_refs = {k.strip().lstrip("/") for k in referenced_keys if k and k.strip()}
        total_files = 0
        total_bytes = 0
        largest_bytes = 0
        orphan_count = 0
        main_sizes: list[int] = []
        error_msg: str | None = None

        if self.backend == "s3":
            try:
                settings = get_settings()
                client = self._s3_client()
                paginator = client.get_paginator("list_objects_v2")
                for page in paginator.paginate(Bucket=settings.wardrobe_s3_bucket.strip(), Prefix="users/"):
                    for obj in page.get("Contents", []) or []:
                        key = str(obj.get("Key") or "").lstrip("/")
                        size = int(obj.get("Size") or 0)
                        total_files += 1
                        total_bytes += size
                        if size > largest_bytes:
                            largest_bytes = size
                        if "_thumb." not in key:
                            main_sizes.append(size)
                        if key not in norm_refs:
                            orphan_count += 1
            except Exception as exc:
                error_msg = str(exc)[:180]
        else:
            try:
                root = self._local_root().resolve()
                if root.exists():
                    for p in root.rglob("*"):
                        if not p.is_file():
                            continue
                        rel = p.relative_to(root).as_posix()
                        size = p.stat().st_size
                        total_files += 1
                        total_bytes += size
                        if size > largest_bytes:
                            largest_bytes = size
                        if "_thumb." not in rel:
                            main_sizes.append(size)
                        if rel not in norm_refs:
                            orphan_count += 1
            except Exception as exc:
                error_msg = str(exc)[:180]

        avg_kb = round((sum(main_sizes) / len(main_sizes)) / 1024.0, 1) if main_sizes else (
            round((total_bytes / total_files) / 1024.0, 1) if total_files else 0.0
        )

        # Detect whether local uploads directory is backed by a mounted persistent volume
        is_persistent_mount = False
        if self.backend == "s3":
            is_persistent_mount = True
        else:
            env_flag = os.getenv("WARDROBE_STORAGE_PERSISTENT", "").strip().lower()
            if env_flag in ("1", "true", "yes"):
                is_persistent_mount = True
            else:
                try:
                    root = self._local_root().resolve()
                    if os.path.ismount(str(root)):
                        is_persistent_mount = True
                    else:
                        mounts = Path("/proc/mounts")
                        if mounts.exists():
                            root_posix = root.as_posix()
                            for line in mounts.read_text(encoding="utf-8", errors="ignore").splitlines():
                                parts = line.split()
                                if len(parts) >= 2 and parts[1] == root_posix:
                                    is_persistent_mount = True
                                    break
                except Exception:
                    pass

        return {
            "backend": self.backend,
            "is_persistent_mount": is_persistent_mount,
            "total_files": total_files,
            "total_bytes": total_bytes,
            "total_mb": round(total_bytes / (1024.0 * 1024.0), 2),
            "avg_image_kb": avg_kb,
            "largest_image_kb": round(largest_bytes / 1024.0, 1),
            "orphan_count": orphan_count,
            "audited_at": datetime.now(timezone.utc).isoformat(),
            "error": error_msg,
        }


wardrobe_storage = WardrobeStorage()
