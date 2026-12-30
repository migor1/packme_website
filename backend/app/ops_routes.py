"""Admin-only Ops Analytics, Infra/Cost Guardrails, Anonymized Partner Export,
and Lightweight Privacy-Safe Event Instrumentation (`ops_events`)."""

from collections import Counter, defaultdict, deque
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import io
import os
from pathlib import Path
import re
import statistics
import subprocess
import time
from typing import Any, Literal
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import case, func, select, text
from sqlalchemy.orm import Session

from app.auth import get_optional_user, require_admin
from app.config import get_settings
from app.database import engine, get_db
from app.models import (
    ChecklistItem,
    Feedback,
    LaundryBatch,
    MasterList,
    OpsEvent,
    PackingEvent,
    ShoppingItem,
    Trip,
    TripOutfit,
    TripOutfitItem,
    TripShareLink,
    User,
    WardrobeItem,
    utcnow,
)
from app.storage import wardrobe_storage

router = APIRouter(tags=["ops"])

# ==============================================================================
# Server Runtime Health & In-Memory 5xx Ring Buffer (Zero PII)
# ==============================================================================

_APP_START_MONO = time.monotonic()
_APP_START_UTC = utcnow()
_RECENT_5XX: deque[dict[str, Any]] = deque(maxlen=50)
_ANALYTICS_CACHE: dict[tuple[str, bool], tuple[float, dict[str, Any]]] = {}
_CACHE_TTL_SECONDS = 45.0


def _detect_git_sha() -> str:
    env_sha = (
        os.getenv("APP_GIT_SHA")
        or os.getenv("GIT_SHA")
        or os.getenv("APP_VERSION")
        or os.getenv("GITHUB_SHA")
        or ""
    ).strip()
    if env_sha and env_sha.lower() != "local":
        return env_sha[:10]
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(Path(__file__).resolve().parents[2]),
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        return out.decode("utf-8", errors="ignore").strip()[:10] or "local"
    except Exception:
        return "local"


_GIT_SHA = _detect_git_sha()


def record_5xx_error(method: str, path: str, status_code: int) -> None:
    """Store sanitized server 5xx telemetry in memory (never stores query strings or bodies)."""
    clean_path = (path or "/").split("?", 1)[0][:120]
    _RECENT_5XX.appendleft(
        {
            "ts": utcnow().isoformat(),
            "method": (method or "GET")[:10],
            "path": clean_path,
            "status": int(status_code),
        }
    )


def get_process_memory_mb() -> float | None:
    # Linux (/proc/self/status VmRSS)
    try:
        proc_status = Path("/proc/self/status")
        if proc_status.exists():
            for line in proc_status.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("VmRSS:"):
                    kb = int(line.split()[1])
                    return round(kb / 1024.0, 1)
    except Exception:
        pass
    # POSIX resource fallback
    try:
        import resource  # type: ignore

        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # Linux reports KB; macOS reports bytes
        if rss > 10_000_000:
            return round(rss / (1024.0 * 1024.0), 1)
        return round(rss / 1024.0, 1)
    except Exception:
        pass
    # Windows kernel32 K32GetProcessMemoryInfo fallback (64-bit safe handle typing)
    try:
        import ctypes
        from ctypes import wintypes

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        k32.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD]
        k32.K32GetProcessMemoryInfo.restype = wintypes.BOOL
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        if k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            return round(counters.WorkingSetSize / (1024.0 * 1024.0), 1)
    except Exception:
        pass
    return None


def invalidate_ops_cache() -> None:
    _ANALYTICS_CACHE.clear()


# ==============================================================================
# Privacy-Safe Event Ingestion (`POST /api/events`)
# ==============================================================================

ALLOWED_EVENT_NAMES = {
    "to_buy_link_click",
    "share_link_opened",
    "demo_played",
    "demo_completed",
    "checkout_sweep_completed",
    "template_selected",
    "app_visited",
    "wardrobe_item_deleted",
}

ALLOWED_PROP_KEYS = {
    "category",
    "store",
    "destination",
    "trip_type",
    "scope_type",
    "lang",
    "device",
    "theme",
    "mode",
    "template",
    "count",
    "item_name",
}

_TEST_EMAIL_RE = re.compile(
    r"(@(example\.com|test\.local|invalid)$|^(mob_polish|rtl_polish|ux5_verify|dptour|fam_ward|test_|qa_|demo_))",
    re.IGNORECASE,
)
_TEST_TRIP_RE = re.compile(r"(^test\b|\btest$|^demo\b|\bdemo$|^qa\b|^sandbox\b)", re.IGNORECASE)


def is_admin_or_test_user(user: User | None) -> bool:
    if not user:
        return False
    if (user.role or "").lower() == "admin":
        return True
    email = (user.email or "").strip().lower()
    return bool(_TEST_EMAIL_RE.search(email))


def is_test_trip_title(title: str | None, destination: str | None = None) -> bool:
    t = (title or "").strip()
    d = (destination or "").strip()
    return bool(_TEST_TRIP_RE.search(t) or (d and _TEST_TRIP_RE.search(d)))


def hash_session_token(raw_seed: str) -> str:
    salt = get_settings().jwt_secret[:16]
    digest = hashlib.sha256(f"{salt}:{raw_seed}".encode("utf-8", errors="ignore")).hexdigest()
    return digest[:16]


def sanitize_event_props(raw: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {}
    clean: dict[str, Any] = {}
    for k, v in raw.items():
        ks = str(k).strip().lower()
        if ks not in ALLOWED_PROP_KEYS or v is None:
            continue
        if isinstance(v, (int, float, bool)):
            clean[ks] = v
        else:
            s = re.sub(r"\s+", " ", str(v).strip())[:80]
            if s:
                clean[ks] = s
    return clean


def record_ops_event(
    db: Session,
    event_name: str,
    *,
    session_seed: str = "",
    is_admin_or_test: bool = False,
    props: dict[str, Any] | None = None,
    commit: bool = False,
) -> None:
    if event_name not in ALLOWED_EVENT_NAMES:
        return
    try:
        ev = OpsEvent(
            event_name=event_name,
            session_hash=hash_session_token(session_seed or str(uuid.uuid4())),
            is_admin_or_test=bool(is_admin_or_test),
            props=sanitize_event_props(props),
        )
        db.add(ev)
        if commit:
            db.commit()
    except Exception:
        if commit:
            try:
                db.rollback()
            except Exception:
                pass


class OpsEventIn(BaseModel):
    event_name: str = Field(min_length=2, max_length=48)
    session_id: str | None = Field(default=None, max_length=64)
    props: dict[str, Any] = Field(default_factory=dict)


@router.post("/api/events", status_code=status.HTTP_202_ACCEPTED)
def ingest_ops_event(
    payload: OpsEventIn,
    request: Request,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Non-blocking, fire-and-forget anonymous product event collector (zero PII)."""
    ev_name = payload.event_name.strip().lower()
    if ev_name not in ALLOWED_EVENT_NAMES or ev_name == "wardrobe_item_deleted":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported event type")

    seed = payload.session_id or (str(user.id) if user else (request.headers.get("user-agent") or "anon"))
    record_ops_event(
        db,
        ev_name,
        session_seed=seed,
        is_admin_or_test=is_admin_or_test_user(user),
        props=payload.props,
        commit=True,
    )
    return {"ok": True}


# ==============================================================================
# Core Analytics Engine (Zero Fabricated Data, Efficient Bulk Queries)
# ==============================================================================

def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _pct(num: float, denom: float) -> float:
    if denom <= 0:
        return 0.0
    return round((num / denom) * 100.0, 1)


def _delta_pct(curr: float, prev: float | None) -> float | str | None:
    if prev is None:
        return None
    if prev == 0:
        return "new" if curr > 0 else None
    return round(((curr - prev) / prev) * 100.0, 1)


def _delta_pts(curr: float, prev: float | None) -> float | None:
    if prev is None:
        return None
    return round(curr - prev, 1)


def _normalize_label(raw: str | None) -> str:
    return re.sub(r"\s+", " ", (raw or "").strip().lower())


def _display_norm_title(norm_key: str, display_votes: Counter[str]) -> str:
    if display_votes:
        return display_votes.most_common(1)[0][0]
    return norm_key.title()


def _get_db_size_mb(db: Session) -> tuple[str, float | None]:
    dialect = engine.dialect.name
    try:
        if dialect == "postgresql":
            val = db.scalar(text("SELECT pg_database_size(current_database())"))
            if val is not None:
                return "postgresql", round(float(val) / (1024.0 * 1024.0), 2)
            return "postgresql", None
        if dialect == "sqlite":
            db_path = engine.url.database
            if db_path and db_path != ":memory:":
                p = Path(db_path)
                if not p.is_absolute():
                    p = (Path(__file__).resolve().parents[1] / p).resolve()
                if p.exists():
                    return "sqlite", round(p.stat().st_size / (1024.0 * 1024.0), 2)
            return "sqlite", 0.0
    except Exception:
        pass
    return dialect, None


def _verify_portal_slug_and_admin_local(portal_slug: str, user: User | None) -> User:
    expected = get_settings().admin_portal_slug.strip().strip("/")
    provided = portal_slug.strip().strip("/")
    if not expected or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    if not user or not user.is_active or user.role != "admin":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    return user


def compute_ops_analytics(
    db: Session,
    range_key: Literal["7d", "30d", "90d", "all"] = "30d",
    exclude_test: bool = True,
    force: bool = False,
) -> dict[str, Any]:
    cache_key = (range_key, bool(exclude_test))
    now_mono = time.monotonic()
    if not force and cache_key in _ANALYTICS_CACHE:
        cached_at, cached_payload = _ANALYTICS_CACHE[cache_key]
        if (now_mono - cached_at) < _CACHE_TTL_SECONDS:
            return cached_payload

    settings = get_settings()
    now = utcnow()
    days_map = {"7d": 7, "30d": 30, "90d": 90, "all": None}
    range_days = days_map[range_key]
    start_dt = (now - timedelta(days=range_days)) if range_days is not None else None
    prev_start_dt = (start_dt - timedelta(days=range_days)) if (start_dt is not None and range_days is not None) else None

    def _in_range(dt: datetime | None) -> bool:
        t = _as_utc(dt)
        if t is None:
            return False
        return start_dt is None or t >= start_dt

    def _in_prev(dt: datetime | None) -> bool:
        if prev_start_dt is None or start_dt is None:
            return False
        t = _as_utc(dt)
        return t is not None and prev_start_dt <= t < start_dt

    # ------------------------------------------------------------------
    # Efficient Bulk SQL Queries (Zero N+1 Loops!)
    # ------------------------------------------------------------------
    all_users = db.scalars(select(User)).all()
    all_trips = db.scalars(select(Trip)).all()
    all_masters = db.scalars(select(MasterList)).all()
    all_shares = db.scalars(select(TripShareLink)).all()
    all_wardrobe = db.scalars(select(WardrobeItem)).all()
    all_shopping = db.scalars(select(ShoppingItem)).all()
    all_ops_events = db.scalars(select(OpsEvent)).all()

    # Aggregated per-trip checklist stats in ONE cross-DB SQL GROUP BY query (PostgreSQL + SQLite safe)
    ci_agg_rows = db.execute(
        select(
            ChecklistItem.trip_id,
            func.count(ChecklistItem.id),
            func.sum(case((ChecklistItem.status == "packed", 1), else_=0)),
            func.sum(case((ChecklistItem.status == "skipped", 1), else_=0)),
            func.count(ChecklistItem.wardrobe_item_id),
        )
        .where(ChecklistItem.is_return_only == False)  # noqa: E712
        .group_by(ChecklistItem.trip_id)
    ).all()
    trip_ci_stats: dict[uuid.UUID, dict[str, int]] = {}
    for tid, tot, pk, sk, w_linked in ci_agg_rows:
        tot_i, pk_i, sk_i = int(tot or 0), int(pk or 0), int(sk or 0)
        req_i = max(0, tot_i - sk_i)
        trip_ci_stats[tid] = {
            "total": tot_i,
            "packed": pk_i,
            "skipped": sk_i,
            "required": req_i,
            "wardrobe_linked": int(w_linked or 0),
        }

    # Aggregated outfit item counts per outfit in ONE SQL GROUP BY query
    outfit_item_rows = db.execute(
        select(TripOutfit.id, TripOutfit.trip_id, TripOutfit.user_id, TripOutfit.created_at, func.count(TripOutfitItem.wardrobe_item_id))
        .outerjoin(TripOutfitItem, TripOutfit.id == TripOutfitItem.outfit_id)
        .group_by(TripOutfit.id, TripOutfit.trip_id, TripOutfit.user_id, TripOutfit.created_at)
    ).all()

    # Trips with laundry batches (ONE SQL DISTINCT query)
    laundry_trip_ids = set(db.scalars(select(LaundryBatch.trip_id).distinct()).all())

    # Recent user activity timestamps (for WAU/MAU & period activity)
    cut_7d = now - timedelta(days=7)
    cut_30d = now - timedelta(days=30)
    cut_60d = now - timedelta(days=60)
    recent_packing_user_ts = db.execute(
        select(PackingEvent.user_id, PackingEvent.created_at).where(PackingEvent.created_at >= cut_60d)
    ).all()
    recent_ci_user_ts = db.execute(
        select(ChecklistItem.user_id, ChecklistItem.updated_at).where(ChecklistItem.updated_at >= cut_60d)
    ).all()

    # ------------------------------------------------------------------
    # Data Hygiene: Admin & Test Filtering
    # ------------------------------------------------------------------
    excluded_user_ids: set[uuid.UUID] = set()
    for u in all_users:
        if is_admin_or_test_user(u):
            excluded_user_ids.add(u.id)

    hidden_users_count = len(excluded_user_ids)
    filtered_users = [u for u in all_users if not (exclude_test and u.id in excluded_user_ids)]
    valid_user_ids = {u.id for u in filtered_users}

    hidden_trips_count = 0
    filtered_trips: list[Trip] = []
    for tr in all_trips:
        is_test_tr = (tr.user_id in excluded_user_ids) or is_test_trip_title(tr.title, tr.destination)
        if is_test_tr:
            hidden_trips_count += 1
        if exclude_test and is_test_tr:
            continue
        filtered_trips.append(tr)
    valid_trip_ids = {tr.id for tr in filtered_trips}

    master_by_id = {m.id: m for m in all_masters}
    filtered_masters = [m for m in all_masters if m.user_id in valid_user_ids]
    filtered_shares = [s for s in all_shares if s.trip_id in valid_trip_ids and s.user_id in valid_user_ids]
    filtered_wardrobe = [w for w in all_wardrobe if w.user_id in valid_user_ids]
    filtered_shopping = [s for s in all_shopping if s.trip_id in valid_trip_ids and s.user_id in valid_user_ids]
    filtered_events = [e for e in all_ops_events if not (exclude_test and e.is_admin_or_test)]

    # Trips in selected range vs previous range
    trips_in_range = [tr for tr in filtered_trips if _in_range(tr.created_at)]
    trips_in_prev = [tr for tr in filtered_trips if _in_prev(tr.created_at)]
    users_in_range = [u for u in filtered_users if _in_range(u.created_at)]
    users_in_prev = [u for u in filtered_users if _in_prev(u.created_at)]
    events_in_range = [e for e in filtered_events if _in_range(e.created_at)]

    # Map planned outfits (>= 1 garment) per trip
    trip_planned_outfits: Counter[uuid.UUID] = Counter()
    trip_outfit_slots_garments: Counter[uuid.UUID] = Counter()
    for oid, tid, uid, o_ts, g_cnt in outfit_item_rows:
        if tid not in valid_trip_ids:
            continue
        cnt = int(g_cnt or 0)
        if cnt > 0:
            trip_planned_outfits[tid] += 1
            trip_outfit_slots_garments[tid] += cnt

    # ------------------------------------------------------------------
    # Active Users (WAU 7d / MAU 30d / Selected Period)
    # ------------------------------------------------------------------
    user_activity_dates: dict[uuid.UUID, list[datetime]] = defaultdict(list)
    for u in filtered_users:
        for dt_val in (u.created_at, u.last_login_at):
            t = _as_utc(dt_val)
            if t:
                user_activity_dates[u.id].append(t)
    for tr in filtered_trips:
        if tr.user_id not in valid_user_ids:
            continue
        for dt_val in (tr.created_at, tr.updated_at):
            t = _as_utc(dt_val)
            if t:
                user_activity_dates[tr.user_id].append(t)
    for uid, ts in recent_packing_user_ts:
        if uid in valid_user_ids:
            t = _as_utc(ts)
            if t:
                user_activity_dates[uid].append(t)
    for uid, ts in recent_ci_user_ts:
        if uid in valid_user_ids:
            t = _as_utc(ts)
            if t:
                user_activity_dates[uid].append(t)
    for w in filtered_wardrobe:
        for dt_val in (w.created_at, w.last_used_at):
            t = _as_utc(dt_val)
            if t:
                user_activity_dates[w.user_id].append(t)

    wau = sum(1 for uid, dts in user_activity_dates.items() if any(d >= cut_7d for d in dts))
    mau = sum(1 for uid, dts in user_activity_dates.items() if any(d >= cut_30d for d in dts))
    active_in_range = sum(1 for uid, dts in user_activity_dates.items() if any(_in_range(d) for d in dts))
    active_in_prev = (
        sum(1 for uid, dts in user_activity_dates.items() if any(_in_prev(d) for d in dts))
        if prev_start_dt is not None
        else None
    )

    # ------------------------------------------------------------------
    # Section A: Top 6 Executive KPIs
    # ------------------------------------------------------------------
    trips_per_user = Counter(tr.user_id for tr in filtered_trips)
    returning_users_count = sum(1 for uid in valid_user_ids if trips_per_user[uid] >= 2)
    returning_users_pct = _pct(returning_users_count, len(valid_user_ids))

    shares_in_range = [s for s in filtered_shares if _in_range(s.created_at)]
    shares_in_prev = [s for s in filtered_shares if _in_prev(s.created_at)]
    share_open_events_range = [e for e in events_in_range if e.event_name == "share_link_opened"]
    unique_share_opens_range = len({e.session_hash for e in share_open_events_range})
    # Also count share links that have a non-null last_accessed_at in range
    accessed_links_count = sum(1 for s in shares_in_range if s.last_accessed_at is not None)
    unique_opens_display = max(unique_share_opens_range, accessed_links_count)

    # Outfits Adoption % (trips in range with >= 1 planned outfit containing >= 1 garment)
    outfits_trips_range = sum(1 for tr in trips_in_range if trip_planned_outfits[tr.id] >= 1)
    outfits_adoption_pct = _pct(outfits_trips_range, len(trips_in_range))
    outfits_adoption_prev = (
        _pct(sum(1 for tr in trips_in_prev if trip_planned_outfits[tr.id] >= 1), len(trips_in_prev))
        if prev_start_dt is not None and len(trips_in_prev) > 0
        else None
    )

    # Packing Completion % (avg & median across trips in range with >= 1 required item)
    def _trip_completion_pcts(trip_list: list[Trip]) -> list[float]:
        out: list[float] = []
        for tr in trip_list:
            st = trip_ci_stats.get(tr.id)
            if st and st["required"] > 0:
                out.append(min(100.0, round((st["packed"] / st["required"]) * 100.0, 1)))
        return out

    comp_pcts_range = _trip_completion_pcts(trips_in_range)
    comp_pcts_prev = _trip_completion_pcts(trips_in_prev) if prev_start_dt is not None else []
    avg_completion_pct = round(sum(comp_pcts_range) / len(comp_pcts_range), 1) if comp_pcts_range else 0.0
    median_completion_pct = round(statistics.median(comp_pcts_range), 1) if comp_pcts_range else 0.0
    prev_avg_completion = round(sum(comp_pcts_prev) / len(comp_pcts_prev), 1) if comp_pcts_prev else None

    kpis = {
        "total_users": len(filtered_users),
        "new_users_range": len(users_in_range),
        "new_users_delta_pct": _delta_pct(len(users_in_range), len(users_in_prev) if prev_start_dt else None),
        "wau": wau,
        "mau": mau,
        "active_users_range": active_in_range,
        "active_users_delta_pct": _delta_pct(active_in_range, active_in_prev),
        "trips_created_range": len(trips_in_range),
        "trips_created_all_time": len(filtered_trips),
        "trips_delta_pct": _delta_pct(len(trips_in_range), len(trips_in_prev) if prev_start_dt else None),
        "returning_users_count": returning_users_count,
        "returning_users_pct": returning_users_pct,
        "shared_links_range": len(shares_in_range),
        "shared_links_all_time": len(filtered_shares),
        "shared_links_delta_pct": _delta_pct(len(shares_in_range), len(shares_in_prev) if prev_start_dt else None),
        "shared_link_unique_opens": unique_opens_display,
        "outfits_adopted_trips": outfits_trips_range,
        "outfits_adoption_pct": outfits_adoption_pct,
        "outfits_adoption_delta_pts": _delta_pts(outfits_adoption_pct, outfits_adoption_prev),
        "avg_completion_pct": avg_completion_pct,
        "median_completion_pct": median_completion_pct,
        "completion_delta_pts": _delta_pts(avg_completion_pct, prev_avg_completion),
    }

    # ------------------------------------------------------------------
    # Section B: Growth, Usage & Virality
    # ------------------------------------------------------------------
    # Build clean time-series buckets (daily for 7d/30d, weekly for 90d/all)
    series: list[dict[str, Any]] = []
    if range_key in ("7d", "30d"):
        span = 7 if range_key == "7d" else 30
        base_day = (now - timedelta(days=span - 1)).date()
        bmap: dict[str, dict[str, Any]] = {
            (base_day + timedelta(days=i)).isoformat(): {
                "bucket": (base_day + timedelta(days=i)).isoformat(),
                "label": (base_day + timedelta(days=i)).strftime("%d/%m"),
                "new_users": 0,
                "new_trips": 0,
                "completed_trips": 0,
            }
            for i in range(span)
        }
        for u in users_in_range:
            k = (_as_utc(u.created_at) or now).date().isoformat()
            if k in bmap:
                bmap[k]["new_users"] += 1
        for tr in trips_in_range:
            k = (_as_utc(tr.created_at) or now).date().isoformat()
            if k in bmap:
                bmap[k]["new_trips"] += 1
            comp_dt = _as_utc(tr.completed_at)
            if comp_dt and _in_range(comp_dt):
                ck = comp_dt.date().isoformat()
                if ck in bmap:
                    bmap[ck]["completed_trips"] += 1
        series = list(bmap.values())
    else:
        # Weekly buckets (13 weeks for 90d, up to 16 weeks for all-time)
        if range_key == "90d":
            num_weeks = 13
        else:
            earliest_dates = [_as_utc(u.created_at) for u in filtered_users if u.created_at] + [
                _as_utc(tr.created_at) for tr in filtered_trips if tr.created_at
            ]
            earliest = min([d for d in earliest_dates if d], default=now - timedelta(days=28))
            weeks_span = max(4, min(16, int(((now - earliest).days // 7) + 1)))
            num_weeks = weeks_span
        end_monday = (now - timedelta(days=now.weekday())).date()
        start_monday = end_monday - timedelta(weeks=num_weeks - 1)
        wmap: dict[str, dict[str, Any]] = {}
        for i in range(num_weeks):
            wd = start_monday + timedelta(weeks=i)
            wk = wd.isoformat()
            wmap[wk] = {
                "bucket": wk,
                "label": wd.strftime("%d/%m"),
                "new_users": 0,
                "new_trips": 0,
                "completed_trips": 0,
            }

        def _week_key(dt: datetime | None) -> str | None:
            t = _as_utc(dt)
            if not t:
                return None
            m = (t - timedelta(days=t.weekday())).date().isoformat()
            return m if m in wmap else None

        for u in users_in_range:
            wk = _week_key(u.created_at)
            if wk:
                wmap[wk]["new_users"] += 1
        for tr in trips_in_range:
            wk = _week_key(tr.created_at)
            if wk:
                wmap[wk]["new_trips"] += 1
            if tr.completed_at and _in_range(tr.completed_at):
                cwk = _week_key(tr.completed_at)
                if cwk:
                    wmap[cwk]["completed_trips"] += 1
        series = list(wmap.values())

    # Household / Collaboration
    member_counts = [max(1, len(tr.travelers or [])) for tr in trips_in_range]
    avg_members = round(sum(member_counts) / len(member_counts), 2) if member_counts else 0.0
    trips_2plus = sum(1 for c in member_counts if c >= 2)
    shared_trip_ids_range = {s.trip_id for s in filtered_shares if s.trip_id in {t.id for t in trips_in_range}}

    # Templates, Nights & Laundry
    template_counts: Counter[str] = Counter()
    for tr in trips_in_range:
        if tr.source_master_list_id and tr.source_master_list_id in master_by_id:
            tag = master_by_id[tr.source_master_list_id].activity_tag or "custom"
            template_counts[tag] += 1
    for ev in events_in_range:
        if ev.event_name == "template_selected":
            tpl = str((ev.props or {}).get("template") or "").strip()
            if tpl:
                template_counts[tpl] += 1
    if not template_counts:
        # Fallback to saved master list activity tags if trips weren't created from templates directly
        for ml in filtered_masters:
            if _in_range(ml.created_at):
                template_counts[ml.activity_tag or "custom"] += 1

    durations = [
        (tr.end_date - tr.start_date).days
        for tr in trips_in_range
        if tr.start_date and tr.end_date and 0 <= (tr.end_date - tr.start_date).days <= 120
    ]
    avg_nights = round(sum(durations) / len(durations), 1) if durations else None
    laundry_trips_range = sum(1 for tr in trips_in_range if tr.id in laundry_trip_ids)

    # Language, Theme & Device Split
    lang_counter: Counter[str] = Counter()
    dark_count = 0
    light_count = 0
    for u in filtered_users:
        prefs = u.preferences or {}
        lang_val = str(prefs.get("language") or "he").lower()[:5]
        lang_counter[lang_val] += 1
        if prefs.get("dark_mode"):
            dark_count += 1
        else:
            light_count += 1

    visit_events = [e for e in events_in_range if e.event_name == "app_visited"]
    device_sessions: dict[str, str] = {}
    for ev in visit_events:
        dev = str((ev.props or {}).get("device") or "").lower()
        if dev in ("mobile", "desktop"):
            device_sessions[ev.session_hash] = dev
    dev_counts = Counter(device_sessions.values())

    growth = {
        "granularity": "day" if range_key in ("7d", "30d") else "week",
        "series": series,
        "household": {
            "avg_members_per_trip": avg_members,
            "trips_2plus_members": trips_2plus,
            "pct_trips_2plus_members": _pct(trips_2plus, len(trips_in_range)),
            "trips_shared_live_link": len(shared_trip_ids_range),
            "pct_trips_shared_live_link": _pct(len(shared_trip_ids_range), len(trips_in_range)),
        },
        "templates": [{"tag": tag, "count": cnt} for tag, cnt in template_counts.most_common(10)],
        "avg_trip_nights": avg_nights,
        "dated_trips_count": len(durations),
        "laundry_trips_count": laundry_trips_range,
        "pct_trips_laundry": _pct(laundry_trips_range, len(trips_in_range)),
        "language_breakdown": dict(lang_counter),
        "theme_breakdown": {"light": light_count, "dark": dark_count},
        "device_breakdown": {
            "tracked": len(dev_counts) > 0,
            "mobile": dev_counts.get("mobile", 0),
            "desktop": dev_counts.get("desktop", 0),
            "total_sessions": len(dev_counts),
        },
    }

    # ------------------------------------------------------------------
    # Section C: Feature Funnel & Engagement
    # ------------------------------------------------------------------
    garments_per_user = Counter(w.user_id for w in filtered_wardrobe)
    closet_sizes = [cnt for cnt in garments_per_user.values() if cnt > 0]
    cap_80_threshold = int(settings.wardrobe_max_items_per_user * 0.8)
    users_near_cap = sum(1 for c in closet_sizes if c >= cap_80_threshold)

    # Deduplication Value Metric across trips in range (or all filtered trips if range has none)
    dedup_scope_trips = trips_in_range if trips_in_range else filtered_trips
    total_outfit_garment_slots = sum(trip_outfit_slots_garments[tr.id] for tr in dedup_scope_trips)
    # Count distinct garments actually placed across outfits per trip (true unique packed items from outfits)
    unique_garments_per_trip: dict[uuid.UUID, set[uuid.UUID]] = defaultdict(set)
    dedup_trip_id_set = {tr.id for tr in dedup_scope_trips}
    if dedup_trip_id_set:
        pair_rows = db.execute(
            select(TripOutfit.trip_id, TripOutfitItem.wardrobe_item_id)
            .join(TripOutfitItem, TripOutfit.id == TripOutfitItem.outfit_id)
            .where(TripOutfit.trip_id.in_(dedup_trip_id_set))
        ).all()
        for tid, wid in pair_rows:
            unique_garments_per_trip[tid].add(wid)
    unique_packed_garments = sum(len(s) for s in unique_garments_per_trip.values())
    redundant_prevented = max(0, total_outfit_garment_slots - unique_packed_garments)

    # Wardrobe deletion turnover from server-side `wardrobe_item_deleted` events
    deleted_events_all = [e for e in filtered_events if e.event_name == "wardrobe_item_deleted"]
    deleted_garments_total = sum(int((e.props or {}).get("count", 1) or 1) for e in deleted_events_all)
    active_garments_total = len(filtered_wardrobe)
    turnover_denom = active_garments_total + deleted_garments_total

    # Packing & Checkout Sweeps
    trips_80pct_packed = sum(1 for p in comp_pcts_range if p >= 80.0)
    avg_skipped = (
        round(sum(trip_ci_stats.get(tr.id, {}).get("skipped", 0) for tr in trips_in_range) / len(trips_in_range), 1)
        if trips_in_range
        else 0.0
    )
    sweep_events_range = [e for e in events_in_range if e.event_name == "checkout_sweep_completed"]
    home_sweep_completions = sum(1 for e in sweep_events_range if (e.props or {}).get("mode") == "home")
    hotel_sweep_completions = sum(1 for e in sweep_events_range if (e.props or {}).get("mode") == "hotel")
    hotel_checkout_configured = sum(1 for tr in trips_in_range if tr.checkout_date and tr.checkout_time)

    # Demo Video Tour Funnel
    demo_played_ev = [e for e in events_in_range if e.event_name == "demo_played"]
    demo_completed_ev = [e for e in events_in_range if e.event_name == "demo_completed"]
    demo_lang_counts = Counter(str((e.props or {}).get("lang") or "en").lower()[:5] for e in demo_played_ev)

    funnels = {
        "closet_outfits": {
            "users_with_garments": len(closet_sizes),
            "pct_users_with_garments": _pct(len(closet_sizes), len(filtered_users)),
            "active_garments_total": active_garments_total,
            "avg_garments_per_closet": round(sum(closet_sizes) / len(closet_sizes), 1) if closet_sizes else 0.0,
            "median_garments_per_closet": round(statistics.median(closet_sizes), 1) if closet_sizes else 0.0,
            "users_near_cap_80pct": users_near_cap,
            "cap_limit": settings.wardrobe_max_items_per_user,
            "total_outfit_garment_slots": total_outfit_garment_slots,
            "unique_packed_garments": unique_packed_garments,
            "redundant_items_prevented": redundant_prevented,
            "deleted_garments_tracked": len(deleted_events_all) > 0,
            "deleted_garments_count": deleted_garments_total,
            "deleted_vs_active_pct": _pct(deleted_garments_total, turnover_denom) if turnover_denom > 0 else 0.0,
        },
        "packing_sweeps": {
            "trips_80pct_packed": trips_80pct_packed,
            "pct_trips_80pct_packed": _pct(trips_80pct_packed, len(trips_in_range)),
            "avg_skipped_per_trip": avg_skipped,
            "hotel_checkout_configured_trips": hotel_checkout_configured,
            "pct_hotel_checkout_configured": _pct(hotel_checkout_configured, len(trips_in_range)),
            "sweeps_tracked": len(sweep_events_range) > 0,
            "home_sweep_completions": home_sweep_completions,
            "hotel_sweep_completions": hotel_sweep_completions,
        },
        "demo_tour": {
            "tracked": len(demo_played_ev) > 0 or len(demo_completed_ev) > 0,
            "played": len(demo_played_ev),
            "completed": len(demo_completed_ev),
            "completion_rate_pct": _pct(len(demo_completed_ev), len(demo_played_ev)) if demo_played_ev else 0.0,
            "by_language": dict(demo_lang_counts),
        },
    }

    # ------------------------------------------------------------------
    # Section D: B2B / Travel Partner & Monetization Readiness
    # ------------------------------------------------------------------
    shopping_in_range = [s for s in filtered_shopping if _in_range(s.created_at)]
    range_trip_count = len(trips_in_range)

    # Outbound link clicks per normalized item name (from `to_buy_link_click` events)
    click_events_range = [e for e in events_in_range if e.event_name == "to_buy_link_click"]
    clicks_by_item: Counter[str] = Counter()
    for ev in click_events_range:
        nm = _normalize_label((ev.props or {}).get("item_name"))
        if nm:
            clicks_by_item[nm] += 1

    tobuy_trips_by_norm: dict[str, set[uuid.UUID]] = defaultdict(set)
    tobuy_bought_by_norm: Counter[str] = Counter()
    tobuy_total_by_norm: Counter[str] = Counter()
    tobuy_display_votes: dict[str, Counter[str]] = defaultdict(Counter)
    tobuy_store_by_norm: dict[str, Counter[str]] = defaultdict(Counter)

    store_total: Counter[str] = Counter()
    store_bought: Counter[str] = Counter()
    cat_total: Counter[str] = Counter()
    cat_bought: Counter[str] = Counter()

    for si in shopping_in_range:
        norm = _normalize_label(si.title)
        if not norm:
            continue
        tobuy_trips_by_norm[norm].add(si.trip_id)
        tobuy_total_by_norm[norm] += 1
        if si.status == "bought":
            tobuy_bought_by_norm[norm] += 1
        tobuy_display_votes[norm][si.title.strip()] += 1
        st_name = (si.store or "General").strip() or "General"
        cat_name = (si.category or "flight").strip() or "flight"
        tobuy_store_by_norm[norm][st_name] += 1
        store_total[st_name] += 1
        cat_total[cat_name] += 1
        if si.status == "bought":
            store_bought[st_name] += 1
            cat_bought[cat_name] += 1

    top_tobuy_items = []
    for norm, trip_set in sorted(
        tobuy_trips_by_norm.items(),
        key=lambda kv: (-len(kv[1]), -tobuy_total_by_norm[kv[0]], kv[0]),
    )[:20]:
        trips_n = len(trip_set)
        tot_n = tobuy_total_by_norm[norm]
        bought_n = tobuy_bought_by_norm[norm]
        clicks_n = clicks_by_item.get(norm, 0)
        top_tobuy_items.append(
            {
                "item_name": _display_norm_title(norm, tobuy_display_votes[norm]),
                "store": tobuy_store_by_norm[norm].most_common(1)[0][0] if tobuy_store_by_norm[norm] else "General",
                "trips_added": trips_n,
                "pct_of_trips": _pct(trips_n, range_trip_count),
                "pct_bought": _pct(bought_n, tot_n),
                "outbound_clicks": clicks_n,
                "ctr_pct": _pct(clicks_n, tot_n) if clicks_n > 0 else 0.0,
            }
        )

    total_shop_rows = len(shopping_in_range)
    top_stores = [
        {
            "name": name,
            "count": cnt,
            "pct_of_items": _pct(cnt, total_shop_rows),
            "pct_bought": _pct(store_bought[name], cnt),
        }
        for name, cnt in store_total.most_common(10)
    ]
    top_categories = [
        {
            "name": name,
            "count": cnt,
            "pct_of_items": _pct(cnt, total_shop_rows),
            "pct_bought": _pct(cat_bought[name], cnt),
        }
        for name, cnt in cat_total.most_common(10)
    ]

    # Top Destinations & 12-Month Seasonality
    dest_counts: Counter[str] = Counter()
    dest_display: dict[str, Counter[str]] = defaultdict(Counter)
    month_counts: Counter[int] = Counter()
    for tr in trips_in_range:
        dn = _normalize_label(tr.destination)
        if dn:
            dest_counts[dn] += 1
            dest_display[dn][tr.destination.strip()] += 1
        if tr.start_date:
            month_counts[tr.start_date.month] += 1

    top_destinations = [
        {
            "destination": _display_norm_title(dn, dest_display[dn]),
            "trip_count": cnt,
            "pct_of_trips": _pct(cnt, range_trip_count),
        }
        for dn, cnt in dest_counts.most_common(12)
    ]
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seasonality = [
        {"month": m, "label": month_names[m - 1], "trip_count": month_counts.get(m, 0)}
        for m in range(1, 13)
    ]

    event_counts_range = Counter(e.event_name for e in events_in_range)
    excluded_events_count = max(0, len(all_ops_events) - len(events_in_range))
    b2b = {
        "total_shopping_items_range": total_shop_rows,
        "outbound_clicks_total": len(click_events_range),
        "outbound_clicks_tracked": len(click_events_range) > 0,
        "top_tobuy_items": top_tobuy_items,
        "top_stores": top_stores,
        "top_categories": top_categories,
        "top_destinations": top_destinations,
        "seasonality": seasonality,
        "instrumentation": {
            "ops_events_enabled": True,
            "total_events_all": len(all_ops_events),
            "events_in_scope": len(events_in_range),
            "excluded_events_count": excluded_events_count,
            "counts": {name: event_counts_range.get(name, 0) for name in sorted(ALLOWED_EVENT_NAMES)},
        },
    }

    # ------------------------------------------------------------------
    # Section E: Infra, Storage & Cost Guardrails
    # ------------------------------------------------------------------
    referenced_keys: set[str] = set()
    for w in all_wardrobe:
        if w.image_key:
            referenced_keys.add(w.image_key)
        if w.thumb_key:
            referenced_keys.add(w.thumb_key)
    storage_stats = wardrobe_storage.collect_storage_stats(referenced_keys)

    db_engine, db_size_mb = _get_db_size_mb(db)
    table_counts = {
        "users": int(db.scalar(select(func.count()).select_from(User)) or 0),
        "trips": int(db.scalar(select(func.count()).select_from(Trip)) or 0),
        "checklist_items": int(db.scalar(select(func.count()).select_from(ChecklistItem)) or 0),
        "wardrobe_items": int(db.scalar(select(func.count()).select_from(WardrobeItem)) or 0),
        "trip_outfits": int(db.scalar(select(func.count()).select_from(TripOutfit)) or 0),
        "shopping_items": int(db.scalar(select(func.count()).select_from(ShoppingItem)) or 0),
        "trip_share_links": int(db.scalar(select(func.count()).select_from(TripShareLink)) or 0),
        "ops_events": int(db.scalar(select(func.count()).select_from(OpsEvent)) or 0),
        "feedback": int(db.scalar(select(func.count()).select_from(Feedback)) or 0),
    }

    infra = {
        "storage": storage_stats,
        "database": {
            "engine": db_engine,
            "size_mb": db_size_mb,
            "table_counts": table_counts,
        },
        "server": {
            "app_env": settings.app_env,
            "git_sha": _GIT_SHA,
            "started_at": _APP_START_UTC.isoformat(),
            "uptime_seconds": int(time.monotonic() - _APP_START_MONO),
            "memory_rss_mb": get_process_memory_mb(),
            "recent_5xx_count": len(_RECENT_5XX),
            "recent_5xx_errors": list(_RECENT_5XX)[:10],
        },
    }

    payload = {
        "meta": {
            "generated_at": now.isoformat(),
            "range": range_key,
            "exclude_test": bool(exclude_test),
            "hidden_admin_test_users": hidden_users_count if exclude_test else 0,
            "hidden_admin_test_trips": hidden_trips_count if exclude_test else 0,
            "cache_ttl_seconds": int(_CACHE_TTL_SECONDS),
        },
        "kpis": kpis,
        "growth": growth,
        "funnels": funnels,
        "b2b": b2b,
        "infra": infra,
    }
    _ANALYTICS_CACHE[cache_key] = (now_mono, payload)
    return payload


def build_anonymized_partner_snapshot(analytics: dict[str, Any]) -> dict[str, Any]:
    """Strictly aggregated, anonymized B2B partner report.
    Contains ZERO user IDs, ZERO emails, ZERO garment photos, and ZERO private notes."""
    k = analytics["kpis"]
    g = analytics["growth"]
    f = analytics["funnels"]
    b = analytics["b2b"]
    dev = g["device_breakdown"]
    mobile_pct = _pct(dev["mobile"], dev["total_sessions"]) if dev["tracked"] else None

    return {
        "product": "DonePacking (donepacking.app)",
        "generated_at": analytics["meta"]["generated_at"],
        "date_range": analytics["meta"]["range"],
        "admin_and_test_excluded": analytics["meta"]["exclude_test"],
        "summary": {
            "active_users_in_period": k["active_users_range"],
            "wau": k["wau"],
            "mau": k["mau"],
            "trips_created": k["trips_created_range"],
            "trips_created_all_time": k["trips_created_all_time"],
            "returning_users_pct": k["returning_users_pct"],
            "avg_trip_nights": g["avg_trip_nights"],
            "avg_group_size": g["household"]["avg_members_per_trip"],
            "pct_trips_2plus_members": g["household"]["pct_trips_2plus_members"],
            "pct_trips_shared_via_live_link": g["household"]["pct_trips_shared_live_link"],
            "outfits_adoption_pct": k["outfits_adoption_pct"],
            "redundant_pack_items_prevented": f["closet_outfits"]["redundant_items_prevented"],
            "avg_packing_completion_pct": k["avg_completion_pct"],
        },
        "audience": {
            "language_distribution": g["language_breakdown"],
            "mobile_share_pct": mobile_pct,
            "device_sessions": {
                "tracked": dev["tracked"],
                "mobile": dev["mobile"],
                "desktop": dev["desktop"],
            },
        },
        "top_5_templates": g["templates"][:5],
        "top_10_destinations": b["top_destinations"][:10],
        "seasonality_by_start_month": b["seasonality"],
        "top_15_to_buy_items": [
            {
                "item_name": row["item_name"],
                "store": row["store"],
                "trips_added": row["trips_added"],
                "pct_of_trips": row["pct_of_trips"],
                "pct_bought": row["pct_bought"],
                "outbound_clicks": row["outbound_clicks"],
                "ctr_pct": row["ctr_pct"],
            }
            for row in b["top_tobuy_items"][:15]
        ],
        "top_to_buy_stores": b["top_stores"][:8],
    }


def format_partner_snapshot_markdown(snap: dict[str, Any]) -> str:
    s = snap["summary"]
    nights_str = f"{s['avg_trip_nights']} nights" if s["avg_trip_nights"] is not None else "N/A"
    lines = [
        f"# DonePacking — Partner Snapshot ({snap['date_range']})",
        f"_Generated: {snap['generated_at'][:19]} UTC · Admin & test data excluded: {'Yes' if snap['admin_and_test_excluded'] else 'No'}_",
        "",
        "## Executive Metrics",
        f"- **Active Users (period / WAU / MAU):** {s['active_users_in_period']} / {s['wau']} / {s['mau']}",
        f"- **Trips Created:** {s['trips_created']} (All-time: {s['trips_created_all_time']})",
        f"- **Returning Users (2+ trips):** {s['returning_users_pct']}%",
        f"- **Avg. Trip Length:** {nights_str}",
        f"- **Avg. Group Size:** {s['avg_group_size']} ({s['pct_trips_2plus_members']}% family/group trips)",
        f"- **Live Shared Trips:** {s['pct_trips_shared_via_live_link']}%",
        f"- **Outfits & Closet Adoption:** {s['outfits_adoption_pct']}% ({s['redundant_pack_items_prevented']} redundant pack items prevented)",
        f"- **Avg. Packing Completion:** {s['avg_packing_completion_pct']}%",
        "",
        "## Audience Split",
        f"- **Languages:** " + (", ".join(f"{k.upper()}: {v}" for k, v in snap["audience"]["language_distribution"].items()) or "N/A"),
        f"- **Mobile Share:** " + (f"{snap['audience']['mobile_share_pct']}%" if snap["audience"]["mobile_share_pct"] is not None else "Not tracked yet"),
        "",
        "## Top 5 Templates",
    ]
    if snap["top_5_templates"]:
        for row in snap["top_5_templates"]:
            lines.append(f"- {row['tag']}: {row['count']}")
    else:
        lines.append("- No template usage recorded in range")

    lines.append("")
    lines.append("## Top 10 Destinations")
    if snap["top_10_destinations"]:
        for row in snap["top_10_destinations"]:
            lines.append(f"- {row['destination']}: {row['trip_count']} trips ({row['pct_of_trips']}%)")
    else:
        lines.append("- No destinations recorded in range")

    lines.append("")
    lines.append("## Top 15 Pre-Trip `To Buy` Items")
    if snap["top_15_to_buy_items"]:
        lines.append("| Item | Store | Trips | % Trips | % Bought | Clicks | CTR |")
        lines.append("|---|---|---:|---:|---:|---:|---:|")
        for row in snap["top_15_to_buy_items"]:
            lines.append(
                f"| {row['item_name']} | {row['store']} | {row['trips_added']} | {row['pct_of_trips']}% | {row['pct_bought']}% | {row['outbound_clicks']} | {row['ctr_pct']}% |"
            )
    else:
        lines.append("- No pre-trip shopping items recorded in range")

    return "\n".join(lines) + "\n"


def format_partner_snapshot_csv(snap: dict[str, Any]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["section", "metric_or_name", "value", "secondary_value", "notes"])
    for k, v in snap["summary"].items():
        w.writerow(["summary", k, "" if v is None else v, "", snap["date_range"]])
    for lang, cnt in snap["audience"]["language_distribution"].items():
        w.writerow(["language", lang, cnt, "", ""])
    for row in snap["top_5_templates"]:
        w.writerow(["top_template", row["tag"], row["count"], "", ""])
    for row in snap["top_10_destinations"]:
        w.writerow(["top_destination", row["destination"], row["trip_count"], f"{row['pct_of_trips']}%", ""])
    for row in snap["top_15_to_buy_items"]:
        w.writerow(
            [
                "top_to_buy",
                row["item_name"],
                row["trips_added"],
                f"{row['pct_of_trips']}%",
                f"store={row['store']};bought={row['pct_bought']}%;clicks={row['outbound_clicks']};ctr={row['ctr_pct']}%",
            ]
        )
    return buf.getvalue()


def _build_export_response(
    db: Session,
    range_key: Literal["7d", "30d", "90d", "all"],
    exclude_test: bool,
    fmt: Literal["json", "csv", "markdown"],
):
    analytics = compute_ops_analytics(db, range_key=range_key, exclude_test=exclude_test, force=False)
    snap = build_anonymized_partner_snapshot(analytics)
    stamp = utcnow().strftime("%Y%m%d")
    if fmt == "csv":
        return Response(
            content=format_partner_snapshot_csv(snap),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="donepacking-partner-snapshot-{range_key}-{stamp}.csv"'},
        )
    if fmt == "markdown":
        return Response(
            content=format_partner_snapshot_markdown(snap),
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="donepacking-partner-snapshot-{range_key}-{stamp}.md"'},
        )
    return snap


# ==============================================================================
# Admin-Only Analytics & Partner Export Endpoints (403 on /api/ops/*, 404-cloaked on /api/internal/*)
# ==============================================================================

@router.get("/api/ops/analytics", include_in_schema=False)
def get_ops_analytics(
    range_key: Literal["7d", "30d", "90d", "all"] = Query(default="30d", alias="range"),
    exclude_test: bool = Query(default=True),
    force: bool = Query(default=False),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return compute_ops_analytics(db, range_key=range_key, exclude_test=exclude_test, force=force)


@router.get("/api/ops/partner-export", include_in_schema=False)
def get_ops_partner_export(
    range_key: Literal["7d", "30d", "90d", "all"] = Query(default="30d", alias="range"),
    exclude_test: bool = Query(default=True),
    fmt: Literal["json", "csv", "markdown"] = Query(default="json", alias="format"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return _build_export_response(db, range_key=range_key, exclude_test=exclude_test, fmt=fmt)


@router.get("/api/internal/{portal_slug}/analytics", include_in_schema=False)
def get_internal_ops_analytics(
    portal_slug: str,
    range_key: Literal["7d", "30d", "90d", "all"] = Query(default="30d", alias="range"),
    exclude_test: bool = Query(default=True),
    force: bool = Query(default=False),
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin_local(portal_slug, user)
    return compute_ops_analytics(db, range_key=range_key, exclude_test=exclude_test, force=force)


@router.get("/api/internal/{portal_slug}/partner-export", include_in_schema=False)
def get_internal_ops_partner_export(
    portal_slug: str,
    range_key: Literal["7d", "30d", "90d", "all"] = Query(default="30d", alias="range"),
    exclude_test: bool = Query(default=True),
    fmt: Literal["json", "csv", "markdown"] = Query(default="json", alias="format"),
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin_local(portal_slug, user)
    return _build_export_response(db, range_key=range_key, exclude_test=exclude_test, fmt=fmt)
