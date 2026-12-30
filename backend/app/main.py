from collections import Counter, defaultdict, deque
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import hmac
import json
import mimetypes
from pathlib import Path
import secrets
import time
import uuid

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, select, text, update
from sqlalchemy.orm import Session, selectinload

from app.auth import (
    clear_session_cookie,
    create_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    require_admin,
    set_session_cookie,
    verify_password,
)
from app.config import get_settings
from app.database import Base, SessionLocal, engine, get_db
from app.models import (
    ChecklistItem,
    Feedback,
    LaundryBatch,
    LaundryBatchItem,
    MasterList,
    MasterListItem,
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
from app.presets import (
    ALL_PRESET_ITEMS_BY_KEY,
    LanguageCode,
    compose_preset_items,
    list_preset_catalog,
    list_preset_library,
)
from app.schemas import (
    ActivityTagStat,
    AdminCreateUserRequest,
    AdminUpdateUserRequest,
    AuthStatusResponse,
    CategoryStat,
    ChangePasswordRequest,
    ChecklistItemBulkCreate,
    ChecklistItemCreate,
    ChecklistItemOutfitRef,
    ChecklistItemResponse,
    ChecklistItemUpdate,
    CreateTripFromMasterRequest,
    DailyActivityPoint,
    DeleteAccountRequest,
    FeedbackCreate,
    FeedbackMineResponse,
    LaundryBatchCreate,
    LaundryBatchItemResponse,
    LaundryBatchResponse,
    LaundryBatchUpdate,
    LaundryNextHotelResponse,
    LoginRequest,
    MasterListCreate,
    MasterListDetailResponse,
    MasterListFromPresetsRequest,
    MasterListItemCreate,
    MasterListItemResponse,
    MasterListItemUpdate,
    MasterListReorderRequest,
    MasterListSummaryResponse,
    MasterListUpdate,
    OpsFeedbackItem,
    OpsFeedbackListResponse,
    OpsFeedbackStats,
    OpsFeedbackUpdate,
    PresetComposeRequest,
    PresetPreviewItem,
    PresetPreviewResponse,
    PruneFromMasterRequest,
    PruningSuggestion,
    RegisterRequest,
    SharedItemPatchRequest,
    SharedTripPayloadResponse,
    ShoppingItemCreate,
    ShoppingItemResponse,
    ShoppingItemUpdate,
    ShoppingPackAllBoughtResponse,
    ShoppingPackInTripRequest,
    SiteTelemetryResponse,
    SkippedItemStat,
    TripCreate,
    TripDetailResponse,
    TripProgressSummary,
    TripResetRequest,
    TripScaleQuantitiesRequest,
    TripShareLinkCreate,
    TripShareLinkResponse,
    TripSummaryResponse,
    TripUpdate,
    UserPreferencesUpdate,
    UserResponse,
    UserStatsResponse,
    UserUsageRow,
)
from app.seed import (
    bootstrap_admin_user,
    create_starter_workspace_for_user,
    seed_default_items_for_master_list,
    seed_default_items_for_trip,
)
from app.storage import wardrobe_storage
from app.wardrobe_routes import router as wardrobe_router
from app.ops_routes import (
    is_admin_or_test_user,
    record_5xx_error,
    record_ops_event,
    router as ops_router,
)

CATEGORY_ORDER = ["clothing", "electronics", "toiletries", "flight"]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    if settings.app_env.lower() not in ("local", "development", "test"):
        insecure_jwt = (
            not settings.jwt_secret
            or len(settings.jwt_secret) < 24
            or settings.jwt_secret.startswith("dev-only-change-me")
            or settings.jwt_secret.startswith("change-me")
        )
        insecure_admin = settings.admin_password in ("ChangeMe123!", "ChangeMeImmediately123!", "")
        if insecure_jwt:
            raise RuntimeError("Refusing to start: JWT_SECRET is missing or uses an insecure default.")
        if insecure_admin:
            raise RuntimeError("Refusing to start: ADMIN_PASSWORD uses an insecure default placeholder.")

    if settings.database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
        # Ensure local preview SQLite tables pick up lightweight additive columns seamlessly
        with engine.begin() as conn:
            user_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()}
            if user_cols and "token_version" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN token_version INTEGER NOT NULL DEFAULT 1"))
            cols = {row[1] for row in conn.execute(text("PRAGMA table_info(checklist_items)")).fetchall()}
            if "errand_tag" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN errand_tag VARCHAR(20)"))
            if "is_return_only" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN is_return_only BOOLEAN NOT NULL DEFAULT 0"))
            if "traveler" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN traveler VARCHAR(60)"))
            if "qty_required" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN qty_required INTEGER NOT NULL DEFAULT 1"))
            if "qty_packed" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN qty_packed INTEGER NOT NULL DEFAULT 0"))
            if "bag_type" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN bag_type VARCHAR(24)"))
            if "is_essential" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN is_essential BOOLEAN NOT NULL DEFAULT 0"))
            if "bag_id" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN bag_id VARCHAR(40)"))
            if "wardrobe_item_id" not in cols:
                conn.execute(text("ALTER TABLE checklist_items ADD COLUMN wardrobe_item_id CHAR(32)"))
            lb_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(laundry_batches)")).fetchall()}
            if lb_cols and "expected_timezone" not in lb_cols:
                conn.execute(
                    text("ALTER TABLE laundry_batches ADD COLUMN expected_timezone VARCHAR(64) NOT NULL DEFAULT ''")
                )
            tr_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(trips)")).fetchall()}
            if tr_cols and "timezone" not in tr_cols:
                conn.execute(
                    text("ALTER TABLE trips ADD COLUMN timezone VARCHAR(64) NOT NULL DEFAULT ''")
                )
            if tr_cols and "checkout_date" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN checkout_date VARCHAR(10)"))
            if tr_cols and "checkout_time" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN checkout_time VARCHAR(5)"))
            if tr_cols and "checkout_alert_mins" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN checkout_alert_mins INTEGER DEFAULT 60"))
            if tr_cols and "checkout_remind_60m" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN checkout_remind_60m BOOLEAN NOT NULL DEFAULT 1"))
            if tr_cols and "checkout_remind_15m" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN checkout_remind_15m BOOLEAN NOT NULL DEFAULT 1"))
            if tr_cols and "travelers" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN travelers JSON NOT NULL DEFAULT '[]'"))
            if tr_cols and "next_time_note" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN next_time_note TEXT NOT NULL DEFAULT ''"))
            if tr_cols and "bags" not in tr_cols:
                conn.execute(text("ALTER TABLE trips ADD COLUMN bags JSON NOT NULL DEFAULT '[]'"))
            ml_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(master_lists)")).fetchall()}
            if ml_cols and "next_time_note" not in ml_cols:
                conn.execute(text("ALTER TABLE master_lists ADD COLUMN next_time_note TEXT NOT NULL DEFAULT ''"))
    db = SessionLocal()
    try:
        bootstrap_admin_user(db)
    finally:
        db.close()
    yield


_initial_settings = get_settings()
_expose_docs = _initial_settings.app_env.lower() in ("local", "development", "test")
app = FastAPI(
    title="DonePacking Packing Checklist API",
    version="2.2.0",
    lifespan=lifespan,
    docs_url="/docs" if _expose_docs else None,
    redoc_url="/redoc" if _expose_docs else None,
    openapi_url="/openapi.json" if _expose_docs else None,
)
app.include_router(wardrobe_router)
app.include_router(ops_router)


@app.middleware("http")
async def add_env_robots_header(request: Request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        record_5xx_error(request.method, request.url.path, 500)
        raise
    if response.status_code >= 500:
        record_5xx_error(request.method, request.url.path, response.status_code)
    if get_settings().app_env.lower() != "prod" and "x-robots-tag" not in response.headers:
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


@app.get("/robots.txt", include_in_schema=False)
def serve_robots_txt():
    if get_settings().app_env.lower() == "prod":
        body = "User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /s/\n"
    else:
        body = "User-agent: *\nDisallow: /\n"
    return PlainTextResponse(content=body, media_type="text/plain")


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _verify_portal_slug_and_admin(portal_slug: str, user: User | None) -> User:
    """Defense-in-depth gate: requires BOTH constant-time secret slug match AND verified Admin JWT.
    Returns generic 404 Not Found on any failure so scanners get zero signal."""
    expected = get_settings().admin_portal_slug.strip().strip("/")
    provided = portal_slug.strip().strip("/")
    if not expected or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    if not user or not user.is_active or user.role != "admin":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    return user


# ==============================================================================
# Helper Functions
# ==============================================================================

def compute_trip_progress(items: list[ChecklistItem]) -> TripProgressSummary:
    outbound = [i for i in items if not getattr(i, "is_return_only", False)]
    total = len(outbound)
    packed = sum(1 for i in outbound if i.status == "packed")
    skipped = sum(1 for i in outbound if i.status == "skipped")
    pending = sum(1 for i in outbound if i.status == "pending")
    active_required = max(0, total - skipped)
    if active_required > 0:
        percent = round((packed / active_required) * 100)
    elif total > 0 and skipped == total:
        percent = 100
    else:
        percent = 0
    return TripProgressSummary(
        total=total,
        packed=packed,
        pending=pending,
        skipped=skipped,
        active_required=active_required,
        readiness_percent=percent,
    )


def sync_trip_completion_timestamp(trip: Trip, items: list[ChecklistItem]) -> None:
    progress = compute_trip_progress(items)
    if progress.active_required > 0 and progress.packed == progress.active_required:
        if trip.completed_at is None:
            trip.completed_at = utcnow()
    else:
        trip.completed_at = None
    trip.updated_at = utcnow()


def serialize_trip_summary(trip: Trip) -> TripSummaryResponse:
    return TripSummaryResponse(
        id=trip.id,
        source_master_list_id=trip.source_master_list_id,
        source_master_list_title=trip.source_master_list.title if trip.source_master_list else None,
        source_master_next_time_note=(trip.source_master_list.next_time_note or "") if trip.source_master_list else None,
        title=trip.title,
        destination=trip.destination,
        timezone=trip.timezone or "",
        checkout_date=trip.checkout_date,
        checkout_time=trip.checkout_time,
        checkout_alert_mins=trip.checkout_alert_mins,
        checkout_remind_60m=bool(trip.checkout_remind_60m) if trip.checkout_remind_60m is not None else True,
        checkout_remind_15m=bool(trip.checkout_remind_15m) if trip.checkout_remind_15m is not None else True,
        start_date=trip.start_date,
        end_date=trip.end_date,
        travelers=list(trip.travelers or []),
        bags=list(trip.bags or []),
        next_time_note=trip.next_time_note or "",
        status=trip.status,
        created_at=trip.created_at,
        updated_at=trip.updated_at,
        completed_at=trip.completed_at,
        progress=compute_trip_progress(trip.items),
    )


def serialize_laundry_batch(batch: LaundryBatch) -> LaundryBatchResponse:
    is_short = (
        batch.returned_count is not None
        and batch.returned_count < batch.expected_count
    )
    linked = []
    for li in batch.linked_items:
        if li.item is not None:
            linked.append(
                LaundryBatchItemResponse(
                    item_id=li.item_id,
                    item_text=li.item.text,
                    preset_key=li.item.preset_key,
                    qty_sent=li.qty_sent,
                )
            )
    return LaundryBatchResponse(
        id=batch.id,
        trip_id=batch.trip_id,
        hotel_label=batch.hotel_label,
        source_type=batch.source_type,
        vendor_name=batch.vendor_name,
        ticket_number=batch.ticket_number,
        expected_at=_as_utc(batch.expected_at),
        expected_timezone=batch.expected_timezone or "",
        expected_count=batch.expected_count,
        returned_count=batch.returned_count,
        is_short_count=is_short,
        payment_status=batch.payment_status,
        status=batch.status,
        notes=batch.notes,
        created_at=_as_utc(batch.created_at) or utcnow(),
        updated_at=_as_utc(batch.updated_at) or utcnow(),
        linked_items=linked,
    )


def _default_store_for_category(category: str | None) -> str:
    mapping = {
        "toiletries": "Pharmacy",
        "electronics": "Electronics",
        "clothing": "Clothing",
        "flight": "General",
        "ski_gear": "Outdoor & Gear",
        "beach_gear": "Outdoor & Gear",
        "baby_gear": "Baby & Kids",
        "food_drinks": "Supermarket",
        "sports_gear": "Outdoor & Gear",
    }
    return mapping.get((category or "").lower(), "General")


def serialize_shopping_item(si: ShoppingItem) -> ShoppingItemResponse:
    linked = si.trip_item
    return ShoppingItemResponse(
        id=si.id,
        trip_id=si.trip_id,
        trip_item_id=si.trip_item_id,
        trip_item_status=linked.status if linked else None,
        trip_item_original_order=linked.original_order if linked else None,
        trip_item_preset_key=linked.preset_key if linked else None,
        title=si.title,
        category=si.category,
        store=si.store or "General",
        buy_channel=si.buy_channel or "in_store",
        quantity=si.quantity,
        est_price=si.est_price,
        currency=si.currency or "USD",
        spec_note=si.spec_note or "",
        status=si.status,
        bought_at=_as_utc(si.bought_at),
        created_at=_as_utc(si.created_at) or utcnow(),
        updated_at=_as_utc(si.updated_at) or utcnow(),
    )


def serialize_trip_detail(trip: Trip) -> TripDetailResponse:
    summary = serialize_trip_summary(trip)
    active_batches = [
        serialize_laundry_batch(b)
        for b in (trip.laundry_batches or [])
        if b.status != "archived"
    ]
    # Auto-hide any linked shopping item whose Active Trip row was marked Not Needed (skipped)
    visible_shopping = [
        serialize_shopping_item(si)
        for si in (trip.shopping_items or [])
        if not (si.trip_item is not None and si.trip_item.status == "skipped")
    ]
    # Build O(N) lookup of outfit references per wardrobe_item_id on this trip
    outfit_refs_by_wi: dict[uuid.UUID, list[ChecklistItemOutfitRef]] = defaultdict(list)
    for o in (trip.outfits or []):
        for link in (o.items or []):
            outfit_refs_by_wi[link.wardrobe_item_id].append(
                ChecklistItemOutfitRef(outfit_id=o.id, day_index=o.day_index, occasion=o.occasion)
            )

    serialized_items: list[ChecklistItemResponse] = []
    for ci in trip.items:
        resp = ChecklistItemResponse.model_validate(ci)
        if ci.wardrobe_item_id and ci.wardrobe_item is not None:
            wi = ci.wardrobe_item
            resp.wardrobe_thumb_url = wardrobe_storage.get_read_url(wi.id, wi.thumb_key or wi.image_key, "thumb")
            resp.wardrobe_image_url = wardrobe_storage.get_read_url(wi.id, wi.image_key, "full")
        if ci.wardrobe_item_id:
            resp.outfit_refs = outfit_refs_by_wi.get(ci.wardrobe_item_id, [])
        serialized_items.append(resp)

    return TripDetailResponse(
        **summary.model_dump(),
        items=serialized_items,
        laundry_batches=active_batches,
        shopping_items=visible_shopping,
    )


def serialize_master_summary(ml: MasterList) -> MasterListSummaryResponse:
    return MasterListSummaryResponse(
        id=ml.id,
        title=ml.title,
        description=ml.description,
        activity_tag=ml.activity_tag,
        profile_tags=ml.profile_tags or {},
        next_time_note=ml.next_time_note or "",
        item_count=len(ml.items),
        created_at=ml.created_at,
        updated_at=ml.updated_at,
    )


def serialize_master_detail(ml: MasterList) -> MasterListDetailResponse:
    summary = serialize_master_summary(ml)
    return MasterListDetailResponse(
        **summary.model_dump(),
        items=[MasterListItemResponse.model_validate(i) for i in ml.items],
    )


def get_owned_trip_or_404(db: Session, trip_id: uuid.UUID, user: User) -> Trip:
    stmt = (
        select(Trip)
        .options(
            selectinload(Trip.items).selectinload(ChecklistItem.wardrobe_item),
            selectinload(Trip.source_master_list),
            selectinload(Trip.laundry_batches)
            .selectinload(LaundryBatch.linked_items)
            .selectinload(LaundryBatchItem.item),
            selectinload(Trip.shopping_items).selectinload(ShoppingItem.trip_item),
            selectinload(Trip.outfits).selectinload(TripOutfit.items),
        )
        .where(Trip.id == trip_id, Trip.user_id == user.id)
    )
    trip = db.scalar(stmt)
    if not trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return trip


def get_owned_shopping_item_or_404(db: Session, shopping_id: uuid.UUID, user: User) -> ShoppingItem:
    stmt = (
        select(ShoppingItem)
        .options(selectinload(ShoppingItem.trip_item))
        .where(ShoppingItem.id == shopping_id, ShoppingItem.user_id == user.id)
    )
    si = db.scalar(stmt)
    if not si:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shopping item not found")
    return si


def get_owned_laundry_batch_or_404(db: Session, batch_id: uuid.UUID, user: User) -> LaundryBatch:
    stmt = (
        select(LaundryBatch)
        .options(selectinload(LaundryBatch.linked_items).selectinload(LaundryBatchItem.item))
        .where(LaundryBatch.id == batch_id, LaundryBatch.user_id == user.id)
    )
    batch = db.scalar(stmt)
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laundry batch not found")
    return batch


def get_owned_master_or_404(db: Session, master_id: uuid.UUID, user: User) -> MasterList:
    stmt = (
        select(MasterList)
        .options(selectinload(MasterList.items))
        .where(MasterList.id == master_id, MasterList.user_id == user.id)
    )
    ml = db.scalar(stmt)
    if not ml:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Master list not found")
    return ml


# ==============================================================================
# Health Check
# ==============================================================================

@app.get("/api/health")
def health_check(
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    db.execute(text("SELECT 1"))
    settings = get_settings()
    payload: dict = {
        "status": "ok",
        "service": "donepacking-api",
        "db_connected": True,
    }
    if settings.app_env.lower() in ("local", "development", "test") or (user is not None and user.role == "admin"):
        dialect = engine.dialect.name.lower()
        if "postgres" in dialect:
            db_engine = "PostgreSQL"
        elif "sqlite" in dialect:
            db_engine = "SQLite (Local)"
        else:
            db_engine = dialect.upper()
        payload["db_engine"] = db_engine
        payload["app_env"] = settings.app_env
    return payload


# ==============================================================================
# Authentication & Current User Routes
# ==============================================================================

@app.get("/api/auth/me", response_model=AuthStatusResponse)
def auth_me(user: User | None = Depends(get_optional_user)):
    settings = get_settings()
    portal_path = (
        f"/{settings.admin_portal_slug.strip().strip('/')}"
        if (user is not None and user.role == "admin")
        else None
    )
    media_dir = _frontend_dir / "media"
    video_url = settings.intro_video_url.strip() or (
        "/media/donepacking-tour.mp4" if (media_dir / "donepacking-tour.mp4").exists() else None
    )
    poster_url = settings.intro_video_poster_url.strip() or (
        "/media/donepacking-tour-poster.jpg" if (media_dir / "donepacking-tour-poster.jpg").exists() else None
    )
    return AuthStatusResponse(
        authenticated=user is not None,
        allow_public_signup=settings.allow_public_signup,
        user=UserResponse.model_validate(user) if user else None,
        admin_portal_path=portal_path,
        intro_video_url=video_url,
        intro_video_poster_url=poster_url,
    )


_LOGIN_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
_LOGIN_IP_LIMIT = 12
_LOGIN_EMAIL_LIMIT = 8
_LOGIN_RATE_WINDOW_SECS = 900  # 15 minutes


def _prune_rate_buckets(buckets: dict[str, deque[float]], window_secs: int, now: float) -> None:
    if len(buckets) < 256:
        return
    stale_keys = [k for k, q in buckets.items() if not q or (now - q[-1]) > window_secs]
    for k in stale_keys:
        buckets.pop(k, None)


def _check_login_rate_limit(ip_key: str, email_key: str) -> None:
    now = time.monotonic()
    _prune_rate_buckets(_LOGIN_RATE_BUCKETS, _LOGIN_RATE_WINDOW_SECS, now)
    for key, limit in ((ip_key, _LOGIN_IP_LIMIT), (email_key, _LOGIN_EMAIL_LIMIT)):
        bucket = _LOGIN_RATE_BUCKETS.get(key)
        if not bucket:
            continue
        while bucket and (now - bucket[0]) > _LOGIN_RATE_WINDOW_SECS:
            bucket.popleft()
        if not bucket:
            _LOGIN_RATE_BUCKETS.pop(key, None)
            continue
        if len(bucket) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed login attempts. Please try again in a few minutes.",
            )


def _record_failed_login(ip_key: str, email_key: str) -> None:
    now = time.monotonic()
    _LOGIN_RATE_BUCKETS[ip_key].append(now)
    _LOGIN_RATE_BUCKETS[email_key].append(now)


@app.post("/api/auth/login", response_model=UserResponse)
def auth_login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    client_ip = request.client.host if request.client else "unknown"
    ip_key = f"ip:{client_ip}"
    email_key = f"email:{email}"
    _check_login_rate_limit(ip_key, email_key)

    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(payload.password, user.password_hash):
        _record_failed_login(ip_key, email_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled. Contact administrator.",
        )

    _LOGIN_RATE_BUCKETS.pop(email_key, None)
    user.last_login_at = utcnow()
    db.commit()
    db.refresh(user)

    token = create_access_token(user)
    set_session_cookie(response, token, persistent=payload.remember_me)
    return UserResponse.model_validate(user)


_REGISTER_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
_REGISTER_RATE_LIMIT = 5
_REGISTER_RATE_WINDOW_SECS = 900  # 5 registrations per IP per 15 minutes


def _enforce_register_rate_limit(key: str) -> None:
    now = time.monotonic()
    _prune_rate_buckets(_REGISTER_RATE_BUCKETS, _REGISTER_RATE_WINDOW_SECS, now)
    bucket = _REGISTER_RATE_BUCKETS[key]
    while bucket and (now - bucket[0]) > _REGISTER_RATE_WINDOW_SECS:
        bucket.popleft()
    if len(bucket) >= _REGISTER_RATE_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many signup attempts. Please try again in a few minutes.",
        )
    bucket.append(now)


@app.post("/api/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def auth_register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    if not settings.allow_public_signup:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public signup is currently disabled.",
        )

    client_ip = request.client.host if request.client else "unknown"
    _enforce_register_rate_limit(f"ip:{client_ip}")

    email = payload.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

    chosen_lang = payload.lang or "he"
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name.strip(),
        role="user",
        is_active=True,
        preferences={
            "dark_mode": bool(payload.dark_mode),
            "sound_enabled": True,
            "current_view": "categorized",
            "language": chosen_lang,
        },
        last_login_at=utcnow(),
    )
    db.add(user)
    db.flush()
    create_starter_workspace_for_user(db, user, lang=chosen_lang)
    db.commit()
    db.refresh(user)

    token = create_access_token(user)
    set_session_cookie(response, token, persistent=True)
    return UserResponse.model_validate(user)


@app.post("/api/auth/logout")
def auth_logout(response: Response):
    clear_session_cookie(response)
    return {"ok": True}


@app.post("/api/auth/logout-all")
def auth_logout_all(
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user.token_version = int(getattr(user, "token_version", 1) or 1) + 1
    db.commit()
    clear_session_cookie(response)
    return {"ok": True}


@app.post("/api/auth/change-password")
def change_password(
    payload: ChangePasswordRequest,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    user.password_hash = hash_password(payload.new_password)
    user.token_version = int(getattr(user, "token_version", 1) or 1) + 1
    db.commit()
    db.refresh(user)
    # Re-issue a fresh token for this device while revoking all other sessions
    set_session_cookie(response, create_access_token(user), persistent=True)
    return {"ok": True}


@app.get("/api/users/me/export")
def export_my_data(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    master_lists = db.scalars(
        select(MasterList).options(selectinload(MasterList.items)).where(MasterList.user_id == user.id)
    ).all()
    trips = db.scalars(
        select(Trip)
        .options(
            selectinload(Trip.items),
            selectinload(Trip.shopping_items),
            selectinload(Trip.laundry_batches),
        )
        .where(Trip.user_id == user.id)
    ).all()
    export_payload = {
        "exported_at": utcnow().isoformat(),
        "user": {
            "email": user.email,
            "display_name": user.display_name,
            "role": user.role,
            "preferences": user.preferences or {},
            "created_at": user.created_at.isoformat() if user.created_at else None,
        },
        "master_lists": [
            {
                "id": str(ml.id),
                "title": ml.title,
                "description": ml.description,
                "activity_tag": ml.activity_tag,
                "next_time_note": ml.next_time_note,
                "items": [
                    {
                        "text": mi.text,
                        "category": mi.category,
                        "note": mi.note,
                        "preset_key": mi.preset_key,
                    }
                    for mi in ml.items
                ],
            }
            for ml in master_lists
        ],
        "trips": [
            {
                "id": str(tr.id),
                "title": tr.title,
                "destination": tr.destination,
                "timezone": tr.timezone,
                "start_date": tr.start_date.isoformat() if tr.start_date else None,
                "end_date": tr.end_date.isoformat() if tr.end_date else None,
                "status": tr.status,
                "travelers": tr.travelers or [],
                "bags": tr.bags or [],
                "next_time_note": tr.next_time_note,
                "items": [
                    {
                        "text": it.text,
                        "category": it.category,
                        "status": it.status,
                        "qty_required": it.qty_required,
                        "qty_packed": it.qty_packed,
                        "traveler": it.traveler,
                        "bag_type": it.bag_type,
                        "bag_id": it.bag_id,
                        "is_essential": it.is_essential,
                        "note": it.note,
                    }
                    for it in tr.items
                ],
                "shopping_items": [
                    {
                        "title": si.title,
                        "category": si.category,
                        "store": si.store,
                        "buy_channel": si.buy_channel,
                        "quantity": si.quantity,
                        "est_price": si.est_price,
                        "currency": si.currency,
                        "status": si.status,
                        "spec_note": si.spec_note,
                    }
                    for si in tr.shopping_items
                ],
            }
            for tr in trips
        ],
    }
    return Response(
        content=json.dumps(export_payload, ensure_ascii=False, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="donepacking-my-data.json"'},
    )


@app.delete("/api/users/me")
def delete_my_account(
    payload: DeleteAccountRequest,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    if user.role == "admin":
        active_admins = (
            db.scalar(
                select(func.count())
                .select_from(User)
                .where(User.role == "admin", User.is_active.is_(True), User.id != user.id)
            )
            or 0
        )
        if active_admins == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete the only active administrator account.",
            )
    # Purge private wardrobe photos from object storage and clean child rows (SQLite parity)
    user_wardrobe = db.scalars(select(WardrobeItem).where(WardrobeItem.user_id == user.id)).all()
    wardrobe_keys: list[str | None] = []
    for wi in user_wardrobe:
        wardrobe_keys.append(wi.image_key)
        wardrobe_keys.append(wi.thumb_key)
    db.execute(delete(TripShareLink).where(TripShareLink.user_id == user.id))
    db.execute(delete(PackingEvent).where(PackingEvent.user_id == user.id))
    db.execute(update(Feedback).where(Feedback.user_id == user.id).values(user_id=None))
    db.delete(user)
    db.commit()
    wardrobe_storage.delete_keys(wardrobe_keys)
    clear_session_cookie(response)
    return {"ok": True}


@app.patch("/api/users/me/preferences", response_model=UserResponse)
def update_preferences(
    payload: UserPreferencesUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = dict(user.preferences or {})
    prefs.update(payload.model_dump(exclude_none=True))
    user.preferences = prefs
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


# ==============================================================================
# Private Owner Operations & Telemetry Routes (404-Cloaked by Secret Slug + Admin JWT)
# ==============================================================================

@app.get(
    "/api/internal/{portal_slug}/telemetry",
    response_model=SiteTelemetryResponse,
    include_in_schema=False,
)
def ops_site_telemetry(
    portal_slug: str,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin(portal_slug, user)
    settings = get_settings()
    now = utcnow()
    cut_24h = now - timedelta(hours=24)
    cut_7d = now - timedelta(days=7)
    cut_30d = now - timedelta(days=30)
    cut_14d = (now - timedelta(days=13)).date()

    users = db.scalars(select(User).order_by(User.created_at.asc())).all()
    master_lists = db.scalars(select(MasterList)).all()
    trips = db.scalars(select(Trip).options(selectinload(Trip.items))).all()
    events = db.scalars(select(PackingEvent)).all()

    masters_per_user: Counter[uuid.UUID] = Counter(ml.user_id for ml in master_lists)
    trips_per_user: Counter[uuid.UUID] = Counter(t.user_id for t in trips)
    items_per_user: Counter[uuid.UUID] = Counter()
    actions_per_user: Counter[uuid.UUID] = Counter(e.user_id for e in events)
    latest_event_per_user: dict[uuid.UUID, datetime] = {}

    actions_24h = 0
    actions_7d = 0
    daily_buckets: dict[str, int] = {
        (cut_14d + timedelta(days=offset)).isoformat(): 0 for offset in range(14)
    }

    for ev in events:
        ev_ts = _as_utc(ev.created_at)
        if ev_ts:
            prev = latest_event_per_user.get(ev.user_id)
            if prev is None or ev_ts > prev:
                latest_event_per_user[ev.user_id] = ev_ts
            if ev_ts >= cut_24h:
                actions_24h += 1
            if ev_ts >= cut_7d:
                actions_7d += 1
            day_key = ev_ts.date().isoformat()
            if day_key in daily_buckets:
                daily_buckets[day_key] += 1

    total_items = 0
    packed_items = 0
    pending_items = 0
    skipped_items = 0
    completed_trips = 0

    for t in trips:
        prog = compute_trip_progress(t.items)
        total_items += prog.total
        packed_items += prog.packed
        pending_items += prog.pending
        skipped_items += prog.skipped
        items_per_user[t.user_id] += prog.total
        if prog.active_required > 0 and prog.packed == prog.active_required:
            completed_trips += 1

    lang_counts: Counter[str] = Counter()
    dark_mode_users = 0
    active_24h = 0
    active_7d = 0
    active_30d = 0
    user_rows: list[UserUsageRow] = []

    for u in users:
        prefs = u.preferences or {}
        lang = str(prefs.get("language") or "he")
        dark = bool(prefs.get("dark_mode", False))
        lang_counts[lang] += 1
        if dark:
            dark_mode_users += 1

        last_login = _as_utc(u.last_login_at)
        last_ev = latest_event_per_user.get(u.id)
        last_seen = max([d for d in (last_login, last_ev) if d is not None], default=None)
        if last_seen:
            if last_seen >= cut_24h:
                active_24h += 1
            if last_seen >= cut_7d:
                active_7d += 1
            if last_seen >= cut_30d:
                active_30d += 1

        user_rows.append(
            UserUsageRow(
                id=u.id,
                email=u.email,
                display_name=u.display_name,
                role=u.role,
                is_active=u.is_active,
                language=lang,
                dark_mode=dark,
                master_lists_count=masters_per_user[u.id],
                trips_count=trips_per_user[u.id],
                items_count=items_per_user[u.id],
                packing_actions_count=actions_per_user[u.id],
                created_at=_as_utc(u.created_at) or utcnow(),
                last_login_at=_as_utc(u.last_login_at),
            )
        )

    tag_counts = Counter(ml.activity_tag or "custom" for ml in master_lists)
    template_popularity = [
        ActivityTagStat(tag=tag, count=cnt) for tag, cnt in tag_counts.most_common()
    ]

    return SiteTelemetryResponse(
        app_env=settings.app_env,
        total_users=len(users),
        enabled_users=sum(1 for u in users if u.is_active),
        disabled_users=sum(1 for u in users if not u.is_active),
        active_users_24h=active_24h,
        active_users_7d=active_7d,
        active_users_30d=active_30d,
        total_master_lists=len(master_lists),
        total_trips=len(trips),
        active_trips=sum(1 for t in trips if t.status == "active"),
        archived_trips=sum(1 for t in trips if t.status == "archived"),
        completed_trips=completed_trips,
        total_checklist_items=total_items,
        packed_items=packed_items,
        pending_items=pending_items,
        skipped_items=skipped_items,
        total_packing_actions=len(events),
        packing_actions_24h=actions_24h,
        packing_actions_7d=actions_7d,
        language_breakdown=dict(lang_counts),
        dark_mode_users=dark_mode_users,
        template_popularity=template_popularity,
        daily_activity_14d=[
            DailyActivityPoint(day=d, actions=c) for d, c in daily_buckets.items()
        ],
        users=user_rows,
    )


@app.get(
    "/api/internal/{portal_slug}/users",
    response_model=list[UserResponse],
    include_in_schema=False,
)
def ops_list_users(
    portal_slug: str,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin(portal_slug, user)
    users = db.scalars(select(User).order_by(User.created_at.asc())).all()
    return [UserResponse.model_validate(u) for u in users]


@app.post(
    "/api/internal/{portal_slug}/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def ops_create_user(
    portal_slug: str,
    payload: AdminCreateUserRequest,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin(portal_slug, user)
    email = payload.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

    new_user = User(
        email=email,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name.strip(),
        role=payload.role,
        is_active=True,
        preferences={"dark_mode": False, "sound_enabled": True, "current_view": "categorized", "language": "he"},
    )
    db.add(new_user)
    db.flush()
    create_starter_workspace_for_user(db, new_user)
    db.commit()
    db.refresh(new_user)
    return UserResponse.model_validate(new_user)


@app.patch(
    "/api/internal/{portal_slug}/users/{user_id}",
    response_model=UserResponse,
    include_in_schema=False,
)
def ops_update_user(
    portal_slug: str,
    user_id: uuid.UUID,
    payload: AdminUpdateUserRequest,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    admin = _verify_portal_slug_and_admin(portal_slug, user)
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if target.id == admin.id and payload.is_active is False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot disable current admin")

    # Guardrail: never allow disabling or demoting the last enabled admin account
    will_lose_admin = target.role == "admin" and target.is_active and (
        payload.is_active is False or (payload.role is not None and payload.role != "admin")
    )
    if will_lose_admin:
        active_admins = (
            db.scalar(
                select(func.count())
                .select_from(User)
                .where(User.role == "admin", User.is_active.is_(True))
            )
            or 0
        )
        if active_admins <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot disable or demote the last enabled admin account.",
            )

    if payload.display_name is not None:
        target.display_name = payload.display_name.strip()
    if payload.role is not None:
        target.role = payload.role
    if payload.is_active is not None:
        target.is_active = payload.is_active
    if payload.new_password is not None:
        target.password_hash = hash_password(payload.new_password)

    db.commit()
    db.refresh(target)
    return UserResponse.model_validate(target)


# ==============================================================================
# Private Feedback & Admin-Only Ops Feedback Inbox Routes
# ==============================================================================

_FEEDBACK_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
_FEEDBACK_RATE_LIMIT = 5
_FEEDBACK_RATE_WINDOW_SECS = 600  # 5 submissions per 10 minutes


def _enforce_feedback_rate_limit(key: str) -> None:
    now = time.monotonic()
    _prune_rate_buckets(_FEEDBACK_RATE_BUCKETS, _FEEDBACK_RATE_WINDOW_SECS, now)
    bucket = _FEEDBACK_RATE_BUCKETS[key]
    while bucket and (now - bucket[0]) > _FEEDBACK_RATE_WINDOW_SECS:
        bucket.popleft()
    if len(bucket) >= _FEEDBACK_RATE_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many feedback submissions. Please try again in a few minutes.",
        )
    bucket.append(now)


def _serialize_ops_feedback(fb: Feedback) -> OpsFeedbackItem:
    return OpsFeedbackItem(
        id=fb.id,
        user_id=fb.user_id,
        user_display_name=fb.user.display_name if fb.user else "Guest / Deleted User",
        user_email=fb.user.email if fb.user else "—",
        type=fb.type,
        rating=fb.rating,
        message=fb.message or "",
        page_context=fb.page_context or "",
        meta_json=fb.meta_json or {},
        allow_public=bool(fb.allow_public),
        visibility=fb.visibility or "private",
        status=fb.status or "new",
        admin_note=fb.admin_note or "",
        created_at=_as_utc(fb.created_at) or utcnow(),
        updated_at=_as_utc(fb.updated_at) or utcnow(),
    )


def _build_ops_feedback_response(db: Session) -> OpsFeedbackListResponse:
    rows = db.scalars(
        select(Feedback)
        .options(selectinload(Feedback.user))
        .order_by(Feedback.created_at.desc())
    ).all()

    now = utcnow()
    cutoff_7d = now - timedelta(days=7)

    rated = [r.rating for r in rows if r.rating is not None]
    recent_rated = [
        r.rating
        for r in rows
        if r.rating is not None and (_as_utc(r.created_at) or now) >= cutoff_7d
    ]
    avg_rating = round(sum(rated) / len(rated), 1) if rated else None
    recent_7d_avg = round(sum(recent_rated) / len(recent_rated), 1) if recent_rated else None

    new_rows = [r for r in rows if r.status == "new"]
    suggestions = [r for r in rows if r.type == "suggestion"]
    bugs = [r for r in rows if r.type == "bug"]
    opt_ins = [r for r in rows if r.allow_public]

    stats = OpsFeedbackStats(
        total=len(rows),
        avg_rating=avg_rating,
        rating_count=len(rated),
        recent_7d_avg_rating=recent_7d_avg,
        new_count=len(new_rows),
        new_bugs=sum(1 for r in new_rows if r.type == "bug"),
        new_suggestions=sum(1 for r in new_rows if r.type == "suggestion"),
        suggestions_count=len(suggestions),
        planned_count=sum(1 for r in suggestions if r.status == "planned"),
        reviewed_count=sum(1 for r in suggestions if r.status == "reviewed"),
        bugs_count=len(bugs),
        opt_in_count=len(opt_ins),
        approved_public_count=sum(1 for r in opt_ins if r.visibility == "public_approved"),
        pending_public_count=sum(1 for r in opt_ins if r.visibility != "public_approved"),
    )
    return OpsFeedbackListResponse(
        stats=stats,
        items=[_serialize_ops_feedback(r) for r in rows],
    )


@app.post("/api/feedback", response_model=FeedbackMineResponse, status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: FeedbackCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    client_ip = request.client.host if request.client else "unknown"
    _enforce_feedback_rate_limit(f"user:{user.id}")
    _enforce_feedback_rate_limit(f"ip:{client_ip}")

    # Keep meta_json strictly bounded to safe scalar fields
    raw_meta = payload.meta_json if isinstance(payload.meta_json, dict) else {}
    safe_meta = {
        k: str(raw_meta[k])[:80]
        for k in ("lang", "theme", "viewport", "app_version")
        if k in raw_meta and raw_meta[k] is not None
    }

    fb = Feedback(
        user_id=user.id,
        type=payload.type,
        rating=payload.rating,
        message=(payload.message or "").strip()[:2000],
        page_context=(payload.page_context or "").strip()[:64],
        meta_json=safe_meta,
        allow_public=bool(payload.allow_public),
        visibility="private",
        status="new",
        admin_note="",
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return FeedbackMineResponse(
        id=fb.id,
        type=fb.type,
        rating=fb.rating,
        message=fb.message,
        status=fb.status,
        allow_public=bool(fb.allow_public),
        created_at=_as_utc(fb.created_at) or utcnow(),
    )


@app.get("/api/feedback/mine", response_model=list[FeedbackMineResponse])
def list_my_feedback(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.scalars(
        select(Feedback)
        .where(Feedback.user_id == user.id)
        .order_by(Feedback.created_at.desc())
        .limit(20)
    ).all()
    return [
        FeedbackMineResponse(
            id=fb.id,
            type=fb.type,
            rating=fb.rating,
            message=fb.message,
            status=fb.status,
            allow_public=bool(fb.allow_public),
            created_at=_as_utc(fb.created_at) or utcnow(),
        )
        for fb in rows
    ]


@app.get(
    "/api/internal/{portal_slug}/feedback",
    response_model=OpsFeedbackListResponse,
    include_in_schema=False,
)
def ops_list_feedback(
    portal_slug: str,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin(portal_slug, user)
    return _build_ops_feedback_response(db)


@app.patch(
    "/api/internal/{portal_slug}/feedback/{feedback_id}",
    response_model=OpsFeedbackItem,
    include_in_schema=False,
)
def ops_update_feedback(
    portal_slug: str,
    feedback_id: uuid.UUID,
    payload: OpsFeedbackUpdate,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _verify_portal_slug_and_admin(portal_slug, user)
    fb = db.scalar(
        select(Feedback).options(selectinload(Feedback.user)).where(Feedback.id == feedback_id)
    )
    if not fb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found")

    if payload.status is not None:
        fb.status = payload.status
    if payload.visibility is not None:
        # Guardrail: never approve public quote if user did not opt in
        if payload.visibility == "public_approved" and not fb.allow_public:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot approve public quote without user consent.",
            )
        fb.visibility = payload.visibility
    if payload.admin_note is not None:
        fb.admin_note = payload.admin_note.strip()[:2000]

    fb.updated_at = utcnow()
    db.commit()
    db.refresh(fb)
    return _serialize_ops_feedback(fb)


@app.get("/api/ops/feedback", response_model=OpsFeedbackListResponse, include_in_schema=False)
def admin_list_feedback(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return _build_ops_feedback_response(db)


@app.patch("/api/ops/feedback/{feedback_id}", response_model=OpsFeedbackItem, include_in_schema=False)
def admin_update_feedback(
    feedback_id: uuid.UUID,
    payload: OpsFeedbackUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    fb = db.scalar(
        select(Feedback).options(selectinload(Feedback.user)).where(Feedback.id == feedback_id)
    )
    if not fb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found")
    if payload.status is not None:
        fb.status = payload.status
    if payload.visibility is not None:
        if payload.visibility == "public_approved" and not fb.allow_public:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot approve public quote without user consent.",
            )
        fb.visibility = payload.visibility
    if payload.admin_note is not None:
        fb.admin_note = payload.admin_note.strip()[:2000]
    fb.updated_at = utcnow()
    db.commit()
    db.refresh(fb)
    return _serialize_ops_feedback(fb)


# ==============================================================================
# Composable Pre-Defined Presets Library Routes
# ==============================================================================

@app.get("/api/presets/catalog")
def presets_catalog(
    lang: LanguageCode = Query(default="he"),
    _user: User = Depends(get_current_user),
):
    return list_preset_catalog(lang=lang)


@app.get("/api/presets/library")
def presets_library(
    lang: LanguageCode = Query(default="he"),
    _user: User = Depends(get_current_user),
):
    """Grouped pre-defined item library for '+ Add Item' autocomplete & bulk picker."""
    return {"groups": list_preset_library(lang=lang)}


@app.get("/api/presets/translations")
def presets_translations(user: User = Depends(get_current_user)):
    """Return translation map for preset_keys so frontend renders items natively in he/ru/en.
    Private owner classic_* keys are only returned to admin accounts."""
    return {
        key: {"text": entry["text"], "note": entry["note"]}
        for key, entry in ALL_PRESET_ITEMS_BY_KEY.items()
        if user.role == "admin" or not key.startswith("classic_")
    }


@app.post("/api/presets/preview", response_model=PresetPreviewResponse)
def presets_preview(
    payload: PresetComposeRequest,
    _user: User = Depends(get_current_user),
):
    composed = compose_preset_items(
        activity=payload.activity,
        gender=payload.gender,
        age_group=payload.age_group,
        with_kids=payload.with_kids,
        include_core=payload.include_core,
        lang=payload.lang,
        excluded_keys=payload.excluded_keys,
    )
    return PresetPreviewResponse(
        activity=payload.activity,
        profile_tags={
            "gender": payload.gender,
            "age_group": payload.age_group,
            "with_kids": payload.with_kids,
        },
        total_items=len(composed),
        items=[PresetPreviewItem(**i) for i in composed],
    )


# ==============================================================================
# Personal Master Lists (Reusable Templates) Routes
# ==============================================================================

@app.get("/api/master-lists", response_model=list[MasterListSummaryResponse])
def list_master_lists(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(MasterList)
        .options(selectinload(MasterList.items))
        .where(MasterList.user_id == user.id)
        .order_by(MasterList.updated_at.desc())
    )
    lists = db.scalars(stmt).all()
    return [serialize_master_summary(ml) for ml in lists]


@app.post("/api/master-lists", response_model=MasterListDetailResponse, status_code=status.HTTP_201_CREATED)
def create_master_list(
    payload: MasterListCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = MasterList(
        user_id=user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        activity_tag=payload.activity_tag,
        profile_tags={},
    )
    db.add(ml)
    db.flush()
    if payload.seed_defaults:
        seed_default_items_for_master_list(db, ml)
    db.commit()
    refreshed = get_owned_master_or_404(db, ml.id, user)
    return serialize_master_detail(refreshed)


@app.post("/api/master-lists/from-presets", status_code=status.HTTP_201_CREATED)
def create_master_list_from_presets(
    payload: MasterListFromPresetsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Clone a composed preset (Activity + Demographic layers) into a Personal Master List,
    and optionally launch an Active Trip from it in the same click."""
    composed = compose_preset_items(
        activity=payload.activity,
        gender=payload.gender,
        age_group=payload.age_group,
        with_kids=payload.with_kids,
        include_core=payload.include_core,
        lang=payload.lang,
        excluded_keys=payload.excluded_keys,
    )

    ml = MasterList(
        user_id=user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        activity_tag=payload.activity,
        profile_tags={
            "gender": payload.gender,
            "age_group": payload.age_group,
            "with_kids": payload.with_kids,
        },
    )
    db.add(ml)
    db.flush()

    for entry in composed:
        db.add(
            MasterListItem(
                master_list_id=ml.id,
                user_id=user.id,
                original_order=entry["original_order"],
                preset_key=entry["preset_key"],
                text=entry["text"],
                category=entry["category"],
                note=entry["note"],
            )
        )

    created_trip_id: uuid.UUID | None = None
    if payload.also_start_trip:
        trip = Trip(
            user_id=user.id,
            source_master_list_id=ml.id,
            title=(payload.trip_title or payload.title).strip(),
            destination=payload.trip_destination.strip(),
            timezone=payload.trip_timezone.strip(),
            start_date=payload.trip_start_date,
            end_date=payload.trip_end_date,
            status="active",
        )
        db.add(trip)
        db.flush()
        for entry in composed:
            db.add(
                ChecklistItem(
                    trip_id=trip.id,
                    user_id=user.id,
                    original_order=entry["original_order"],
                    preset_key=entry["preset_key"],
                    text=entry["text"],
                    category=entry["category"],
                    status="pending",
                    note=entry["note"],
                )
            )
        created_trip_id = trip.id

    db.commit()
    refreshed_master = get_owned_master_or_404(db, ml.id, user)
    refreshed_trip = get_owned_trip_or_404(db, created_trip_id, user) if created_trip_id else None

    return {
        "master_list": serialize_master_detail(refreshed_master).model_dump(),
        "trip": serialize_trip_detail(refreshed_trip).model_dump() if refreshed_trip else None,
    }


@app.get("/api/master-lists/{master_id}", response_model=MasterListDetailResponse)
def get_master_list(
    master_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = get_owned_master_or_404(db, master_id, user)
    return serialize_master_detail(ml)


@app.patch("/api/master-lists/{master_id}", response_model=MasterListSummaryResponse)
def update_master_list(
    master_id: uuid.UUID,
    payload: MasterListUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = get_owned_master_or_404(db, master_id, user)
    if payload.title is not None:
        ml.title = payload.title.strip()
    if payload.description is not None:
        ml.description = payload.description.strip()
    if payload.next_time_note is not None:
        ml.next_time_note = payload.next_time_note.strip()
    ml.updated_at = utcnow()
    db.commit()
    refreshed = get_owned_master_or_404(db, master_id, user)
    return serialize_master_summary(refreshed)


@app.delete("/api/master-lists/{master_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_master_list(
    master_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = get_owned_master_or_404(db, master_id, user)
    db.delete(ml)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/api/master-lists/{master_id}/items",
    response_model=MasterListItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_master_list_item(
    master_id: uuid.UUID,
    payload: MasterListItemCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = get_owned_master_or_404(db, master_id, user)
    max_order = max((i.original_order or 0 for i in ml.items), default=0)
    item = MasterListItem(
        master_list_id=ml.id,
        user_id=user.id,
        original_order=max_order + 1,
        text=payload.text.strip(),
        category=payload.category,
        note=payload.note.strip(),
    )
    ml.updated_at = utcnow()
    db.add(item)
    db.commit()
    db.refresh(item)
    return MasterListItemResponse.model_validate(item)


@app.patch("/api/master-list-items/{item_id}", response_model=MasterListItemResponse)
def update_master_list_item(
    item_id: uuid.UUID,
    payload: MasterListItemUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(MasterListItem).where(MasterListItem.id == item_id, MasterListItem.user_id == user.id)
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    if payload.text is not None:
        item.text = payload.text.strip()
        item.preset_key = None  # User customized text -> preserve verbatim
    if payload.category is not None:
        item.category = payload.category
    if payload.note is not None:
        item.note = payload.note.strip()
    item.updated_at = utcnow()
    db.commit()
    db.refresh(item)
    return MasterListItemResponse.model_validate(item)


@app.delete("/api/master-list-items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_master_list_item(
    item_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(MasterListItem).where(MasterListItem.id == item_id, MasterListItem.user_id == user.id)
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/api/master-lists/{master_id}/reorder", response_model=MasterListDetailResponse)
def reorder_master_list_items(
    master_id: uuid.UUID,
    payload: MasterListReorderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = get_owned_master_or_404(db, master_id, user)
    by_id = {item.id: item for item in ml.items}
    order = 1
    seen: set[uuid.UUID] = set()
    for item_id in payload.item_ids:
        item = by_id.get(item_id)
        if item and item_id not in seen:
            item.original_order = order
            order += 1
            seen.add(item_id)
    for item in ml.items:
        if item.id not in seen:
            item.original_order = order
            order += 1
    ml.updated_at = utcnow()
    db.commit()
    db.expire(ml, ["items"])
    refreshed = get_owned_master_or_404(db, master_id, user)
    return serialize_master_detail(refreshed)


@app.post(
    "/api/master-lists/{master_id}/create-trip",
    response_model=TripDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_trip_from_master(
    master_id: uuid.UUID,
    payload: CreateTripFromMasterRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Launch an Active Trip Instance directly from a Personal Master List (linked for Smart Sync-Back)."""
    ml = get_owned_master_or_404(db, master_id, user)
    trip = Trip(
        user_id=user.id,
        source_master_list_id=ml.id,
        title=payload.title.strip(),
        destination=payload.destination.strip(),
        timezone=payload.timezone.strip(),
        start_date=payload.start_date,
        end_date=payload.end_date,
        travelers=list((user.preferences or {}).get("family_members") or []),
        status="active",
    )
    db.add(trip)
    db.flush()

    for src in ml.items:
        db.add(
            ChecklistItem(
                trip_id=trip.id,
                user_id=user.id,
                original_order=src.original_order,
                preset_key=src.preset_key,
                text=src.text,
                category=src.category,
                status="pending",
                note=src.note,
            )
        )

    db.commit()
    refreshed = get_owned_trip_or_404(db, trip.id, user)
    return serialize_trip_detail(refreshed)


# ==============================================================================
# Active Trips Routes
# ==============================================================================

@app.get("/api/trips", response_model=list[TripSummaryResponse])
def list_trips(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(Trip)
        .options(selectinload(Trip.items), selectinload(Trip.source_master_list))
        .where(Trip.user_id == user.id)
        .order_by(Trip.status.asc(), Trip.updated_at.desc())
    )
    trips = db.scalars(stmt).all()
    return [serialize_trip_summary(t) for t in trips]


@app.post("/api/trips", response_model=TripDetailResponse, status_code=status.HTTP_201_CREATED)
def create_trip(
    payload: TripCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    initial_travelers = (
        [t.model_dump() for t in payload.travelers]
        if payload.travelers is not None
        else list((user.preferences or {}).get("family_members") or [])
    )
    trip = Trip(
        user_id=user.id,
        source_master_list_id=payload.source_master_list_id,
        title=payload.title.strip(),
        destination=payload.destination.strip(),
        timezone=payload.timezone.strip(),
        start_date=payload.start_date,
        end_date=payload.end_date,
        travelers=initial_travelers,
        status="active",
    )
    db.add(trip)
    db.flush()

    if payload.source_master_list_id:
        ml = get_owned_master_or_404(db, payload.source_master_list_id, user)
        for src in ml.items:
            db.add(
                ChecklistItem(
                    trip_id=trip.id,
                    user_id=user.id,
                    original_order=src.original_order,
                    preset_key=src.preset_key,
                    text=src.text,
                    category=src.category,
                    status="pending",
                    note=src.note,
                )
            )
    elif payload.clone_from_trip_id:
        source_trip = get_owned_trip_or_404(db, payload.clone_from_trip_id, user)
        trip.source_master_list_id = source_trip.source_master_list_id
        if payload.travelers is None and source_trip.travelers:
            trip.travelers = list(source_trip.travelers)
        if source_trip.bags:
            trip.bags = [dict(b) for b in source_trip.bags]
        for src in source_trip.items:
            if getattr(src, "is_return_only", False):
                continue
            db.add(
                ChecklistItem(
                    trip_id=trip.id,
                    user_id=user.id,
                    original_order=src.original_order,
                    preset_key=src.preset_key,
                    text=src.text,
                    category=src.category,
                    status="pending",
                    traveler=src.traveler,
                    qty_required=src.qty_required or 1,
                    qty_packed=0,
                    bag_type=src.bag_type,
                    bag_id=src.bag_id,
                    is_essential=bool(src.is_essential),
                    note=src.note,
                )
            )
    elif payload.seed_defaults:
        seed_default_items_for_trip(db, trip)

    db.commit()
    refreshed = get_owned_trip_or_404(db, trip.id, user)
    return serialize_trip_detail(refreshed)


@app.get("/api/trips/{trip_id}", response_model=TripDetailResponse)
def get_trip(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    return serialize_trip_detail(trip)


@app.patch("/api/trips/{trip_id}", response_model=TripSummaryResponse)
def update_trip(
    trip_id: uuid.UUID,
    payload: TripUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    if payload.title is not None:
        trip.title = payload.title.strip()
    if payload.destination is not None:
        trip.destination = payload.destination.strip()
    if payload.timezone is not None:
        trip.timezone = payload.timezone.strip()
    if "checkout_date" in payload.model_fields_set:
        trip.checkout_date = payload.checkout_date.strip() if payload.checkout_date else None
    if "checkout_time" in payload.model_fields_set:
        trip.checkout_time = payload.checkout_time.strip() if payload.checkout_time else None
    if "checkout_alert_mins" in payload.model_fields_set:
        trip.checkout_alert_mins = payload.checkout_alert_mins
    if payload.checkout_remind_60m is not None:
        trip.checkout_remind_60m = payload.checkout_remind_60m
    if payload.checkout_remind_15m is not None:
        trip.checkout_remind_15m = payload.checkout_remind_15m
    if payload.start_date is not None:
        trip.start_date = payload.start_date
    if payload.end_date is not None:
        trip.end_date = payload.end_date
    if payload.travelers is not None:
        trip.travelers = [{"name": t.name.strip(), "color": t.color.strip()} for t in payload.travelers if t.name.strip()]
    if payload.bags is not None:
        clean_bags: list[dict] = []
        seen_bag_ids: set[str] = set()
        for b in payload.bags:
            nm = b.name.strip()
            if not nm or b.id in seen_bag_ids:
                continue
            seen_bag_ids.add(b.id)
            clean_bags.append({"id": b.id, "name": nm, "type": b.type})
        trip.bags = clean_bags
        bag_types = {b["id"]: b["type"] for b in clean_bags}
        for it in trip.items:
            if it.bag_id and it.bag_id not in bag_types:
                it.bag_id = None  # bag deleted -> falls back to its generic bag_type tag
            elif it.bag_id:
                it.bag_type = bag_types[it.bag_id]
    if payload.next_time_note is not None:
        trip.next_time_note = payload.next_time_note.strip()
        if payload.sync_next_time_to_master and trip.source_master_list_id:
            ml = db.scalar(
                select(MasterList).where(
                    MasterList.id == trip.source_master_list_id,
                    MasterList.user_id == user.id,
                )
            )
            if ml:
                ml.next_time_note = trip.next_time_note
                ml.updated_at = utcnow()
    if payload.status is not None:
        trip.status = payload.status
    trip.updated_at = utcnow()
    db.commit()
    refreshed = get_owned_trip_or_404(db, trip_id, user)
    return serialize_trip_summary(refreshed)


@app.delete("/api/trips/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    # Detach historical packing events so behavioral skip-nudge insights survive trip deletion
    events_for_trip = db.scalars(
        select(PackingEvent).where(PackingEvent.trip_id == trip.id, PackingEvent.user_id == user.id)
    ).all()
    for ev in events_for_trip:
        ev.trip_id = None
    db.delete(trip)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/trips/{trip_id}/reset", response_model=TripDetailResponse)
def reset_trip(
    trip_id: uuid.UUID,
    payload: TripResetRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)

    if payload.mode == "full":
        for item in list(trip.items):
            if getattr(item, "is_return_only", False):
                db.delete(item)
                continue
            item.status = "pending"
            item.qty_packed = 0
            item.errand_tag = None
    elif payload.mode == "unpack_only":
        for item in list(trip.items):
            if getattr(item, "is_return_only", False):
                db.delete(item)
                continue
            if item.status == "packed" or (item.qty_packed or 0) > 0:
                item.status = "pending"
                item.qty_packed = 0
    elif payload.mode == "check_all_active":
        for item in trip.items:
            if getattr(item, "is_return_only", False):
                continue
            if item.status != "skipped":
                item.status = "packed"
                item.qty_packed = max(1, item.qty_required or 1)
    elif payload.mode == "remove_skipped":
        for item in list(trip.items):
            if getattr(item, "is_return_only", False):
                continue
            if item.status == "skipped":
                db.delete(item)
        db.flush()
    elif payload.mode == "restore_defaults":
        for item in list(trip.items):
            db.delete(item)
        db.flush()
        if trip.source_master_list_id:
            ml = get_owned_master_or_404(db, trip.source_master_list_id, user)
            for src in ml.items:
                db.add(
                    ChecklistItem(
                        trip_id=trip.id,
                        user_id=user.id,
                        original_order=src.original_order,
                        preset_key=src.preset_key,
                        text=src.text,
                        category=src.category,
                        status="pending",
                        note=src.note,
                    )
                )
        else:
            seed_default_items_for_trip(db, trip)
        db.flush()

    db.refresh(trip, attribute_names=["items"])
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()

    refreshed = get_owned_trip_or_404(db, trip_id, user)
    return serialize_trip_detail(refreshed)


# ==============================================================================
# Checklist Items Routes (With Smart Sync-Back to Personal Master List)
# ==============================================================================

@app.post("/api/trips/{trip_id}/items", response_model=ChecklistItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(
    trip_id: uuid.UUID,
    payload: ChecklistItemCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    if payload.is_return_only:
        req = max(1, payload.qty_required or 1)
        item = ChecklistItem(
            trip_id=trip.id,
            user_id=user.id,
            original_order=None,
            text=payload.text.strip(),
            category=payload.category,
            status="packed",
            errand_tag=None,
            is_return_only=True,
            traveler=payload.traveler.strip() if payload.traveler else None,
            qty_required=req,
            qty_packed=req,
            bag_type=payload.bag_type,
            bag_id=payload.bag_id,
            is_essential=bool(payload.is_essential),
            note=payload.note.strip(),
        )
        db.add(item)
    else:
        outbound_items = [i for i in trip.items if not getattr(i, "is_return_only", False)]
        max_order = max((i.original_order or 0 for i in outbound_items), default=43)
        req = max(1, payload.qty_required or 1)
        packed_q = max(0, min(req, payload.qty_packed or 0))
        init_status = "packed" if packed_q >= req and payload.qty_packed > 0 else "pending"
        item = ChecklistItem(
            trip_id=trip.id,
            user_id=user.id,
            original_order=max_order + 1,
            preset_key=payload.preset_key.strip() if payload.preset_key else None,
            text=payload.text.strip(),
            category=payload.category,
            status=init_status,
            errand_tag=None if init_status == "packed" else payload.errand_tag,
            is_return_only=False,
            traveler=payload.traveler.strip() if payload.traveler else None,
            qty_required=req,
            qty_packed=packed_q,
            bag_type=payload.bag_type,
            bag_id=payload.bag_id,
            is_essential=bool(payload.is_essential),
            note=payload.note.strip(),
        )
        db.add(item)

        # Smart Sync-Back: optionally add the new item to the linked Personal Master List too
        if payload.sync_to_master and trip.source_master_list_id:
            ml = get_owned_master_or_404(db, trip.source_master_list_id, user)
            ml_max = max((m.original_order or 0 for m in ml.items), default=0)
            exists = any(m.text.strip().lower() == payload.text.strip().lower() for m in ml.items)
            if not exists:
                db.add(
                    MasterListItem(
                        master_list_id=ml.id,
                        user_id=user.id,
                        original_order=ml_max + 1,
                        preset_key=payload.preset_key.strip() if payload.preset_key else None,
                        text=payload.text.strip(),
                        category=payload.category,
                        note=payload.note.strip(),
                    )
                )
                ml.updated_at = utcnow()

    db.flush()
    db.refresh(trip, attribute_names=["items"])
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    db.refresh(item)
    return ChecklistItemResponse.model_validate(item)


@app.post(
    "/api/trips/{trip_id}/items/bulk",
    response_model=list[ChecklistItemResponse],
    status_code=status.HTTP_201_CREATED,
)
def bulk_create_items(
    trip_id: uuid.UUID,
    payload: ChecklistItemBulkCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Bulk-add items from pre-defined lists or Master Lists in one transaction (auto-skips duplicates)."""
    trip = get_owned_trip_or_404(db, trip_id, user)
    outbound_items = [i for i in trip.items if not getattr(i, "is_return_only", False)]
    max_order = max((i.original_order or 0 for i in outbound_items), default=43)
    existing_keys = {i.preset_key for i in outbound_items if i.preset_key}
    existing_texts = {i.text.strip().lower() for i in outbound_items}

    ml = None
    ml_max = 0
    ml_texts: set[str] = set()
    if any(it.sync_to_master for it in payload.items) and trip.source_master_list_id:
        ml = get_owned_master_or_404(db, trip.source_master_list_id, user)
        ml_max = max((m.original_order or 0 for m in ml.items), default=0)
        ml_texts = {m.text.strip().lower() for m in ml.items}

    created: list[ChecklistItem] = []
    for entry in payload.items:
        clean_text = entry.text.strip()
        if not clean_text:
            continue
        clean_key = entry.preset_key.strip() if entry.preset_key else None
        if (clean_key and clean_key in existing_keys) or clean_text.lower() in existing_texts:
            continue
        max_order += 1
        req = max(1, entry.qty_required or 1)
        new_item = ChecklistItem(
            trip_id=trip.id,
            user_id=user.id,
            original_order=max_order,
            preset_key=clean_key,
            text=clean_text,
            category=entry.category,
            status="pending",
            errand_tag=entry.errand_tag,
            is_return_only=False,
            traveler=entry.traveler.strip() if entry.traveler else None,
            qty_required=req,
            qty_packed=0,
            bag_type=entry.bag_type,
            bag_id=entry.bag_id,
            is_essential=bool(entry.is_essential),
            note=entry.note.strip(),
        )
        db.add(new_item)
        created.append(new_item)
        if clean_key:
            existing_keys.add(clean_key)
        existing_texts.add(clean_text.lower())

        if ml is not None and entry.sync_to_master and clean_text.lower() not in ml_texts:
            ml_max += 1
            db.add(
                MasterListItem(
                    master_list_id=ml.id,
                    user_id=user.id,
                    original_order=ml_max,
                    preset_key=clean_key,
                    text=clean_text,
                    category=entry.category,
                    note=entry.note.strip(),
                )
            )
            ml_texts.add(clean_text.lower())
            ml.updated_at = utcnow()

    db.flush()
    db.refresh(trip, attribute_names=["items"])
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    for it in created:
        db.refresh(it)
    return [ChecklistItemResponse.model_validate(it) for it in created]


@app.post("/api/trips/{trip_id}/scale-quantities", response_model=TripDetailResponse)
def scale_trip_item_quantities(
    trip_id: uuid.UUID,
    payload: TripScaleQuantitiesRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Bulk update qty_required across selected trip items (used by Scale by Nights)."""
    trip = get_owned_trip_or_404(db, trip_id, user)
    by_id = {it.id: it for it in trip.items}
    now = utcnow()
    for entry in payload.items:
        item = by_id.get(entry.item_id)
        if not item or item.status == "skipped":
            continue
        new_req = max(1, min(99, entry.qty_required))
        old_req = max(1, item.qty_required or 1)
        old_pk = item.qty_packed or 0
        if item.status == "packed":
            # Preserve how many were already packed if scaling up; clamp if scaling down
            kept_pk = min(new_req, max(old_pk, old_req))
            item.qty_required = new_req
            item.qty_packed = kept_pk
            if kept_pk < new_req:
                item.status = "pending"
        else:
            item.qty_required = new_req
            item.qty_packed = min(old_pk, new_req)
            if item.qty_packed >= new_req and old_pk > 0:
                item.status = "packed"
        item.updated_at = now

    db.flush()
    db.refresh(trip, attribute_names=["items"])
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    refreshed = get_owned_trip_or_404(db, trip.id, user)
    return serialize_trip_detail(refreshed)


@app.patch("/api/items/{item_id}", response_model=ChecklistItemResponse)
def update_item(
    item_id: uuid.UUID,
    payload: ChecklistItemUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ChecklistItem).where(ChecklistItem.id == item_id, ChecklistItem.user_id == user.id)
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    old_status = item.status
    if payload.text is not None:
        if payload.text.strip() != item.text:
            item.preset_key = None
        item.text = payload.text.strip()
    if payload.category is not None:
        item.category = payload.category
    if payload.note is not None:
        item.note = payload.note.strip()
    if "errand_tag" in payload.model_fields_set:
        item.errand_tag = payload.errand_tag
    if payload.is_return_only is not None:
        item.is_return_only = payload.is_return_only
    if "traveler" in payload.model_fields_set:
        item.traveler = payload.traveler.strip() if payload.traveler else None
    if "bag_type" in payload.model_fields_set:
        item.bag_type = payload.bag_type or None
    if "bag_id" in payload.model_fields_set:
        item.bag_id = payload.bag_id or None
    if payload.is_essential is not None:
        item.is_essential = bool(payload.is_essential)

    req_changed = payload.qty_required is not None
    packed_changed = payload.qty_packed is not None
    if req_changed:
        item.qty_required = max(1, payload.qty_required)
        item.qty_packed = min(item.qty_packed or 0, item.qty_required)
    if packed_changed:
        item.qty_packed = max(0, min(item.qty_required or 1, payload.qty_packed))

    # Determine target status from explicit status OR partial-packing threshold
    target_status = payload.status
    if target_status is None and payload.is_essential is True and item.status == "skipped":
        target_status = "pending"
    if target_status is None and (packed_changed or req_changed) and item.status != "skipped":
        if (item.qty_packed or 0) >= (item.qty_required or 1):
            target_status = "packed"
        elif item.status == "packed":
            target_status = "pending"

    if item.is_essential and target_status == "skipped":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Essential items cannot be marked Not Needed. Unstar it first.",
        )

    if target_status is not None:
        if target_status == "packed" and not packed_changed:
            item.qty_packed = max(1, item.qty_required or 1)
        elif target_status == "pending" and not packed_changed and old_status == "packed":
            item.qty_packed = 0
        elif target_status == "skipped" and not packed_changed:
            item.qty_packed = 0

    if target_status is not None and target_status != old_status:
        item.status = target_status
        if target_status == "packed":
            item.errand_tag = None
            linked_shops = db.scalars(
                select(ShoppingItem).where(
                    ShoppingItem.trip_item_id == item.id,
                    ShoppingItem.user_id == user.id,
                )
            ).all()
            for si in linked_shops:
                if si.status != "bought":
                    si.status = "bought"
                    si.bought_at = utcnow()
                    si.updated_at = utcnow()
        elif target_status == "skipped" and item.errand_tag == "to_buy":
            item.errand_tag = None
        db.add(
            PackingEvent(
                user_id=user.id,
                trip_id=item.trip_id,
                item_id=item.id,
                item_text=item.text,
                category=item.category,
                from_status=old_status,
                to_status=target_status,
            )
        )

    item.updated_at = utcnow()
    db.flush()

    trip = get_owned_trip_or_404(db, item.trip_id, user)
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    db.refresh(item)
    return ChecklistItemResponse.model_validate(item)


@app.delete("/api/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: uuid.UUID,
    sync_to_master: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ChecklistItem).where(ChecklistItem.id == item_id, ChecklistItem.user_id == user.id)
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    trip_id = item.trip_id
    item_text = item.text
    item_preset_key = item.preset_key

    trip = get_owned_trip_or_404(db, trip_id, user)
    if sync_to_master and trip.source_master_list_id:
        ml = get_owned_master_or_404(db, trip.source_master_list_id, user)
        for m_item in list(ml.items):
            if (item_preset_key and m_item.preset_key == item_preset_key) or (
                m_item.text.strip().lower() == item_text.strip().lower()
            ):
                db.delete(m_item)
                ml.updated_at = utcnow()

    db.delete(item)
    db.flush()
    refreshed_trip = get_owned_trip_or_404(db, trip_id, user)
    sync_trip_completion_timestamp(refreshed_trip, refreshed_trip.items)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==============================================================================
# Hotel & External Laundry Return Verification Routes
# ==============================================================================

@app.get("/api/trips/{trip_id}/laundry-batches", response_model=list[LaundryBatchResponse])
def list_laundry_batches(
    trip_id: uuid.UUID,
    include_archived: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    return [
        serialize_laundry_batch(b)
        for b in trip.laundry_batches
        if include_archived or b.status != "archived"
    ]


@app.post(
    "/api/trips/{trip_id}/laundry-batches",
    response_model=LaundryBatchResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_laundry_batch(
    trip_id: uuid.UUID,
    payload: LaundryBatchCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    batch = LaundryBatch(
        trip_id=trip.id,
        user_id=user.id,
        hotel_label=payload.hotel_label.strip(),
        source_type=payload.source_type,
        vendor_name=payload.vendor_name.strip(),
        ticket_number=payload.ticket_number.strip(),
        expected_at=_as_utc(payload.expected_at),
        expected_timezone=payload.expected_timezone.strip(),
        expected_count=payload.expected_count,
        returned_count=None,
        payment_status=payload.payment_status,
        status="out",
        notes=payload.notes.strip(),
    )
    db.add(batch)
    db.flush()

    owned_item_ids = {i.id for i in trip.items}
    seen_ids: set[uuid.UUID] = set()
    for li in payload.linked_items:
        if li.item_id in owned_item_ids and li.item_id not in seen_ids:
            seen_ids.add(li.item_id)
            db.add(LaundryBatchItem(batch_id=batch.id, item_id=li.item_id, qty_sent=li.qty_sent))

    db.commit()
    refreshed = get_owned_laundry_batch_or_404(db, batch.id, user)
    return serialize_laundry_batch(refreshed)


@app.patch("/api/laundry-batches/{batch_id}", response_model=LaundryBatchResponse)
def update_laundry_batch(
    batch_id: uuid.UUID,
    payload: LaundryBatchUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    batch = get_owned_laundry_batch_or_404(db, batch_id, user)
    fields = payload.model_fields_set

    if payload.hotel_label is not None:
        batch.hotel_label = payload.hotel_label.strip()
    if payload.source_type is not None:
        batch.source_type = payload.source_type
    if payload.vendor_name is not None:
        batch.vendor_name = payload.vendor_name.strip()
    if payload.ticket_number is not None:
        batch.ticket_number = payload.ticket_number.strip()
    if "expected_at" in fields:
        batch.expected_at = _as_utc(payload.expected_at)
    if payload.expected_timezone is not None:
        batch.expected_timezone = payload.expected_timezone.strip()
    if payload.expected_count is not None:
        batch.expected_count = payload.expected_count
    if "returned_count" in fields:
        batch.returned_count = payload.returned_count
    if payload.payment_status is not None:
        batch.payment_status = payload.payment_status
    if payload.notes is not None:
        batch.notes = payload.notes.strip()
    if payload.status is not None:
        batch.status = payload.status
        if payload.status in ("returned", "verified_packed") and batch.returned_count is None:
            batch.returned_count = batch.expected_count

    batch.updated_at = utcnow()
    db.commit()
    refreshed = get_owned_laundry_batch_or_404(db, batch.id, user)
    return serialize_laundry_batch(refreshed)


@app.delete("/api/laundry-batches/{batch_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_laundry_batch(
    batch_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    batch = get_owned_laundry_batch_or_404(db, batch_id, user)
    db.delete(batch)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/trips/{trip_id}/laundry-batches/next-hotel", response_model=LaundryNextHotelResponse)
def advance_laundry_batches_next_hotel(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Archive verified_packed batches from the previous hotel while preserving any unreturned/out batches."""
    trip = get_owned_trip_or_404(db, trip_id, user)
    archived_count = 0
    carried_over_count = 0

    for b in trip.laundry_batches:
        if b.status == "verified_packed":
            b.status = "archived"
            b.updated_at = utcnow()
            archived_count += 1
        elif b.status in ("out", "returned"):
            carried_over_count += 1

    db.commit()
    refreshed_trip = get_owned_trip_or_404(db, trip_id, user)
    remaining = [
        serialize_laundry_batch(b)
        for b in refreshed_trip.laundry_batches
        if b.status != "archived"
    ]
    return LaundryNextHotelResponse(
        archived_count=archived_count,
        carried_over_count=carried_over_count,
        batches=remaining,
    )


# ==============================================================================
# Dedicated "To Buy" Shopping Errands Routes (Orthogonal to 3-State Packing)
# ==============================================================================

@app.get("/api/trips/{trip_id}/shopping-items", response_model=list[ShoppingItemResponse])
def list_shopping_items(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    return [
        serialize_shopping_item(si)
        for si in (trip.shopping_items or [])
        if not (si.trip_item is not None and si.trip_item.status == "skipped")
    ]


@app.post(
    "/api/trips/{trip_id}/shopping-items",
    response_model=ShoppingItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_shopping_item(
    trip_id: uuid.UUID,
    payload: ShoppingItemCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    linked_item: ChecklistItem | None = None

    if payload.trip_item_id is not None:
        linked_item = db.scalar(
            select(ChecklistItem).where(
                ChecklistItem.id == payload.trip_item_id,
                ChecklistItem.trip_id == trip.id,
                ChecklistItem.user_id == user.id,
            )
        )
        if not linked_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip item not found")

        existing = db.scalar(
            select(ShoppingItem)
            .options(selectinload(ShoppingItem.trip_item))
            .where(ShoppingItem.trip_item_id == linked_item.id, ShoppingItem.user_id == user.id)
        )
        if existing:
            if existing.status != "to_buy":
                existing.status = "to_buy"
                existing.bought_at = None
                existing.updated_at = utcnow()
            linked_item.errand_tag = "to_buy"
            db.commit()
            db.refresh(existing)
            return serialize_shopping_item(existing)

    title = (payload.title or (linked_item.text if linked_item else "")).strip()
    if not title:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Title is required")

    category = payload.category or (linked_item.category if linked_item else "flight")
    store = (payload.store or _default_store_for_category(category)).strip() or "General"
    spec_note = payload.spec_note.strip() if payload.spec_note else (linked_item.note.strip() if linked_item else "")

    si = ShoppingItem(
        trip_id=trip.id,
        user_id=user.id,
        trip_item_id=linked_item.id if linked_item else None,
        title=title,
        category=category,
        store=store,
        buy_channel=payload.buy_channel,
        quantity=payload.quantity,
        est_price=payload.est_price,
        currency=(payload.currency or "USD").strip().upper()[:8] or "USD",
        spec_note=spec_note,
        status="to_buy",
    )
    db.add(si)
    if linked_item is not None and linked_item.status == "pending":
        linked_item.errand_tag = "to_buy"
        linked_item.updated_at = utcnow()
    db.commit()
    refreshed = get_owned_shopping_item_or_404(db, si.id, user)
    return serialize_shopping_item(refreshed)


@app.patch("/api/shopping-items/{shopping_id}", response_model=ShoppingItemResponse)
def update_shopping_item(
    shopping_id: uuid.UUID,
    payload: ShoppingItemUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    si = get_owned_shopping_item_or_404(db, shopping_id, user)
    fields = payload.model_fields_set

    if payload.title is not None:
        si.title = payload.title.strip()
    if payload.category is not None:
        si.category = payload.category
    if payload.store is not None:
        si.store = payload.store.strip() or "General"
    if payload.buy_channel is not None:
        si.buy_channel = payload.buy_channel
    if payload.quantity is not None:
        si.quantity = payload.quantity
    if "est_price" in fields:
        si.est_price = payload.est_price
    if payload.currency is not None:
        si.currency = payload.currency.strip().upper()[:8] or "USD"
    if payload.spec_note is not None:
        si.spec_note = payload.spec_note.strip()
    if payload.status is not None and payload.status != si.status:
        si.status = payload.status
        si.bought_at = utcnow() if payload.status == "bought" else None
        if si.trip_item is not None:
            if payload.status == "bought" and si.trip_item.errand_tag == "to_buy":
                si.trip_item.errand_tag = None
                si.trip_item.updated_at = utcnow()
            elif payload.status == "to_buy" and si.trip_item.status == "pending":
                si.trip_item.errand_tag = "to_buy"
                si.trip_item.updated_at = utcnow()

    si.updated_at = utcnow()
    db.commit()
    refreshed = get_owned_shopping_item_or_404(db, si.id, user)
    return serialize_shopping_item(refreshed)


@app.delete("/api/shopping-items/{shopping_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_shopping_item(
    shopping_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    si = get_owned_shopping_item_or_404(db, shopping_id, user)
    if si.trip_item is not None and si.trip_item.errand_tag == "to_buy":
        si.trip_item.errand_tag = None
        si.trip_item.updated_at = utcnow()
    db.delete(si)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/shopping-items/{shopping_id}/pack-in-trip", response_model=TripDetailResponse)
def pack_shopping_item_in_trip(
    shopping_id: uuid.UUID,
    payload: ShoppingPackInTripRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Bridge a bought shopping item into Active Trip as 'packed' (or optionally add standalone item to trip)."""
    si = get_owned_shopping_item_or_404(db, shopping_id, user)
    trip = get_owned_trip_or_404(db, si.trip_id, user)

    si.status = "bought"
    if si.bought_at is None:
        si.bought_at = utcnow()
    si.updated_at = utcnow()

    if si.trip_item is not None:
        old_status = si.trip_item.status
        si.trip_item.status = "packed"
        si.trip_item.errand_tag = None
        si.trip_item.updated_at = utcnow()
        if old_status != "packed":
            db.add(
                PackingEvent(
                    user_id=user.id,
                    trip_id=trip.id,
                    item_id=si.trip_item.id,
                    item_text=si.trip_item.text,
                    category=si.trip_item.category,
                    from_status=old_status,
                    to_status="packed",
                )
            )
    elif payload.add_to_trip:
        max_order = max((i.original_order or 0 for i in trip.items), default=0)
        new_item = ChecklistItem(
            trip_id=trip.id,
            user_id=user.id,
            original_order=max_order + 1,
            text=si.title,
            category=si.category or "flight",
            status="packed",
            note=si.spec_note or "",
        )
        db.add(new_item)
        db.flush()
        si.trip_item_id = new_item.id
        db.add(
            PackingEvent(
                user_id=user.id,
                trip_id=trip.id,
                item_id=new_item.id,
                item_text=new_item.text,
                category=new_item.category,
                from_status="pending",
                to_status="packed",
            )
        )

    db.flush()
    db.refresh(trip, attribute_names=["items"])
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    refreshed = get_owned_trip_or_404(db, trip.id, user)
    return serialize_trip_detail(refreshed)


@app.post("/api/trips/{trip_id}/shopping-items/pack-all-bought", response_model=ShoppingPackAllBoughtResponse)
def pack_all_bought_shopping_items(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Footer Sync Bridge: mark all bought linked shopping items that are still unpacked in Active Trip as packed."""
    trip = get_owned_trip_or_404(db, trip_id, user)
    packed_count = 0

    for si in trip.shopping_items or []:
        if si.status == "bought" and si.trip_item is not None and si.trip_item.status == "pending":
            si.trip_item.status = "packed"
            si.trip_item.errand_tag = None
            si.trip_item.updated_at = utcnow()
            db.add(
                PackingEvent(
                    user_id=user.id,
                    trip_id=trip.id,
                    item_id=si.trip_item.id,
                    item_text=si.trip_item.text,
                    category=si.trip_item.category,
                    from_status="pending",
                    to_status="packed",
                )
            )
            packed_count += 1

    db.flush()
    db.refresh(trip, attribute_names=["items"])
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    refreshed = get_owned_trip_or_404(db, trip.id, user)
    return ShoppingPackAllBoughtResponse(
        packed_count=packed_count,
        trip=serialize_trip_detail(refreshed),
    )


# ==============================================================================
# User Packing Stats & Behavioral Pruning Suggestions
# ==============================================================================

@app.get("/api/stats", response_model=UserStatsResponse)
def get_user_stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trips = db.scalars(
        select(Trip)
        .options(selectinload(Trip.items), selectinload(Trip.source_master_list))
        .where(Trip.user_id == user.id)
    ).all()
    master_lists = db.scalars(
        select(MasterList).options(selectinload(MasterList.items)).where(MasterList.user_id == user.id)
    ).all()

    total_trips = len(trips)
    active_trips = sum(1 for t in trips if t.status == "active")
    archived_trips = sum(1 for t in trips if t.status == "archived")

    readiness_scores: list[int] = []
    completed_trips = 0
    total_packed = 0
    total_skipped = 0
    total_pending = 0
    skipped_trips_by_item: dict[tuple[str, str], set[str]] = defaultdict(set)
    skipped_display_text: dict[tuple[str, str], str] = {}
    skipped_master_link: dict[tuple[str, str], tuple[uuid.UUID, str]] = {}
    category_buckets: dict[str, dict[str, int]] = {
        cat: {"total": 0, "packed": 0, "skipped": 0, "pending": 0} for cat in CATEGORY_ORDER
    }

    master_items_by_ml: dict[uuid.UUID, set[str]] = {
        ml.id: {mi.text.strip().lower() for mi in ml.items} for ml in master_lists
    }
    master_by_norm_text: dict[str, tuple[uuid.UUID, str]] = {}
    for ml in master_lists:
        for mi in ml.items:
            master_by_norm_text.setdefault(mi.text.strip().lower(), (ml.id, ml.title))

    trips_by_id = {t.id: t for t in trips}

    for trip in trips:
        prog = compute_trip_progress(trip.items)
        readiness_scores.append(prog.readiness_percent)
        if prog.active_required > 0 and prog.packed == prog.active_required:
            completed_trips += 1
        total_packed += prog.packed
        total_skipped += prog.skipped
        total_pending += prog.pending

        for item in trip.items:
            if getattr(item, "is_return_only", False):
                continue
            bucket = category_buckets.setdefault(
                item.category, {"total": 0, "packed": 0, "skipped": 0, "pending": 0}
            )
            bucket["total"] += 1
            if item.status == "packed":
                bucket["packed"] += 1
            elif item.status == "skipped":
                bucket["skipped"] += 1
                norm_text = item.text.strip().lower()
                norm_key = (norm_text, item.category)
                skipped_display_text.setdefault(norm_key, item.text)
                skipped_trips_by_item[norm_key].add(f"trip:{trip.id}")
                if (
                    trip.source_master_list_id
                    and trip.source_master_list
                    and norm_text in master_items_by_ml.get(trip.source_master_list_id, set())
                ):
                    skipped_master_link[norm_key] = (trip.source_master_list_id, trip.source_master_list.title)
                elif norm_text in master_by_norm_text:
                    skipped_master_link.setdefault(norm_key, master_by_norm_text[norm_text])
            else:
                bucket["pending"] += 1

    # Also evaluate historical PackingEvent transitions so 'Remove skipped' and deleted trips
    # still contribute accurately to behavioral skip-pruning nudges (latest status per item wins).
    user_events = db.scalars(
        select(PackingEvent)
        .where(PackingEvent.user_id == user.id)
        .order_by(PackingEvent.created_at.asc(), PackingEvent.id.asc())
    ).all()
    latest_event_by_item: dict[tuple[str, str], PackingEvent] = {}
    for ev in user_events:
        ev_item_key = (str(ev.trip_id or "deleted"), str(ev.item_id or ev.id))
        latest_event_by_item[ev_item_key] = ev

    for ev in latest_event_by_item.values():
        if ev.to_status != "skipped":
            continue
        norm_text = ev.item_text.strip().lower()
        norm_key = (norm_text, ev.category)
        skipped_display_text.setdefault(norm_key, ev.item_text)
        trip_bucket_id = f"trip:{ev.trip_id}" if ev.trip_id else f"deleted_item:{ev.item_id or ev.id}"
        skipped_trips_by_item[norm_key].add(trip_bucket_id)
        if ev.trip_id and ev.trip_id in trips_by_id:
            tr_obj = trips_by_id[ev.trip_id]
            if (
                tr_obj.source_master_list_id
                and tr_obj.source_master_list
                and norm_text in master_items_by_ml.get(tr_obj.source_master_list_id, set())
            ):
                skipped_master_link[norm_key] = (tr_obj.source_master_list_id, tr_obj.source_master_list.title)
        if norm_text in master_by_norm_text:
            skipped_master_link.setdefault(norm_key, master_by_norm_text[norm_text])

    skipped_counter: Counter[tuple[str, str]] = Counter(
        {k: len(trip_set) for k, trip_set in skipped_trips_by_item.items() if trip_set}
    )

    avg_readiness = round(sum(readiness_scores) / len(readiness_scores)) if readiness_scores else 0
    total_packing_actions = len(user_events)

    top_skipped = [
        SkippedItemStat(text=skipped_display_text.get((norm_t, cat_val), norm_t), category=cat_val, skip_count=cnt)
        for (norm_t, cat_val), cnt in skipped_counter.most_common(6)
    ]

    # Behavioral Pruning Suggestions: items skipped across >= 2 trips that still exist in a Master List
    pruning_suggestions: list[PruningSuggestion] = []
    for (norm_t, cat_val), cnt in skipped_counter.most_common(5):
        if cnt >= 2:
            ml_info = skipped_master_link.get((norm_t, cat_val))
            pruning_suggestions.append(
                PruningSuggestion(
                    text=skipped_display_text.get((norm_t, cat_val), norm_t),
                    category=cat_val,
                    skip_count=cnt,
                    master_list_id=ml_info[0] if ml_info else None,
                    master_list_title=ml_info[1] if ml_info else None,
                )
            )

    category_breakdown: list[CategoryStat] = []
    for cat, counts in category_buckets.items():
        req = max(0, counts["total"] - counts["skipped"])
        pct = round((counts["packed"] / req) * 100) if req > 0 else (100 if counts["total"] > 0 else 0)
        category_breakdown.append(
            CategoryStat(
                category=cat,
                total=counts["total"],
                packed=counts["packed"],
                skipped=counts["skipped"],
                pending=counts["pending"],
                readiness_percent=pct,
            )
        )

    return UserStatsResponse(
        total_trips=total_trips,
        total_master_lists=len(master_lists),
        active_trips=active_trips,
        archived_trips=archived_trips,
        completed_trips=completed_trips,
        average_readiness_percent=avg_readiness,
        total_items_packed=total_packed,
        total_items_skipped=total_skipped,
        total_items_pending=total_pending,
        total_packing_actions=total_packing_actions,
        top_skipped_items=top_skipped,
        pruning_suggestions=pruning_suggestions,
        category_breakdown=category_breakdown,
    )


@app.post("/api/stats/prune-from-master")
def prune_item_from_master(
    payload: PruneFromMasterRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ml = get_owned_master_or_404(db, payload.master_list_id, user)
    target = payload.item_text.strip().lower()
    removed = 0
    for m_item in list(ml.items):
        if m_item.text.strip().lower() == target:
            db.delete(m_item)
            removed += 1
    if removed:
        ml.updated_at = utcnow()
        db.commit()
    return {"removed": removed}


# ==============================================================================
# Scoped No-Login Guest Share Links (Family Handoff)
# ==============================================================================

def _serialize_share_link(link: TripShareLink) -> TripShareLinkResponse:
    return TripShareLinkResponse(
        id=link.id,
        token=link.token,
        url_path=f"/s/{link.token}",
        scope_type=link.scope_type,
        traveler_filter=link.traveler_filter,
        store_filter=link.store_filter,
        bag_filter=link.bag_filter,
        essential_only=bool(link.essential_only),
        label=link.label or "",
        lang=link.lang or "en",
        allow_edit=bool(link.allow_edit),
        expires_at=_as_utc(link.expires_at) or utcnow(),
        created_at=_as_utc(link.created_at) or utcnow(),
        last_accessed_at=_as_utc(link.last_accessed_at),
    )


def _get_valid_share_link_or_404(db: Session, token: str) -> TripShareLink:
    clean = (token or "").strip()
    if not clean or len(clean) > 64:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Share link not found or expired")
    stmt = (
        select(TripShareLink)
        .options(
            selectinload(TripShareLink.user),
            selectinload(TripShareLink.trip).selectinload(Trip.items),
            selectinload(TripShareLink.trip)
            .selectinload(Trip.shopping_items)
            .selectinload(ShoppingItem.trip_item),
        )
        .where(TripShareLink.token == clean)
    )
    link = db.scalar(stmt)
    if not link or link.is_revoked or link.trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Share link not found or expired")
    exp = _as_utc(link.expires_at)
    if exp is not None and exp <= utcnow():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Share link has expired")
    return link


def _item_matches_share_scope(item: ChecklistItem, link: TripShareLink) -> bool:
    if getattr(item, "is_return_only", False):
        return False
    if link.traveler_filter == "__shared__":
        if item.traveler:
            return False
    elif link.traveler_filter:
        if item.traveler != link.traveler_filter:
            return False
    if link.bag_filter and item.bag_type != link.bag_filter:
        return False
    if link.essential_only and not item.is_essential:
        return False
    return True


def _shop_matches_share_scope(si: ShoppingItem, link: TripShareLink) -> bool:
    if si.trip_item is not None and si.trip_item.status == "skipped":
        return False
    if link.store_filter and (si.store or "General") != link.store_filter:
        return False
    return True


@app.post(
    "/api/trips/{trip_id}/share-links",
    response_model=TripShareLinkResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_or_reuse_share_link(
    trip_id: uuid.UUID,
    payload: TripShareLinkCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    now = utcnow()
    norm_traveler = payload.traveler_filter.strip() if payload.traveler_filter else None
    norm_store = payload.store_filter.strip() if payload.store_filter else None
    norm_bag = payload.bag_filter or None

    # Reuse an existing active non-expired link for the exact same scope so repeated clicks stay clean
    existing_links = db.scalars(
        select(TripShareLink).where(
            TripShareLink.trip_id == trip.id,
            TripShareLink.user_id == user.id,
            TripShareLink.is_revoked.is_(False),
            TripShareLink.scope_type == payload.scope_type,
        )
    ).all()
    for ex in existing_links:
        exp = _as_utc(ex.expires_at)
        if exp is not None and exp <= now:
            continue
        if (
            (ex.traveler_filter or None) == norm_traveler
            and (ex.store_filter or None) == norm_store
            and (ex.bag_filter or None) == norm_bag
            and bool(ex.essential_only) == bool(payload.essential_only)
        ):
            ex.label = payload.label.strip() or ex.label
            ex.lang = payload.lang
            ex.allow_edit = bool(payload.allow_edit)
            ex.expires_at = now + timedelta(days=payload.expires_in_days)
            db.commit()
            db.refresh(ex)
            return _serialize_share_link(ex)

    link = TripShareLink(
        token=secrets.token_urlsafe(24),
        trip_id=trip.id,
        user_id=user.id,
        scope_type=payload.scope_type,
        traveler_filter=norm_traveler,
        store_filter=norm_store,
        bag_filter=norm_bag,
        essential_only=bool(payload.essential_only),
        label=payload.label.strip(),
        lang=payload.lang,
        allow_edit=bool(payload.allow_edit),
        is_revoked=False,
        expires_at=now + timedelta(days=payload.expires_in_days),
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return _serialize_share_link(link)


@app.get("/api/trips/{trip_id}/share-links", response_model=list[TripShareLinkResponse])
def list_trip_share_links(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    now = utcnow()
    rows = db.scalars(
        select(TripShareLink)
        .where(
            TripShareLink.trip_id == trip.id,
            TripShareLink.user_id == user.id,
            TripShareLink.is_revoked.is_(False),
        )
        .order_by(TripShareLink.created_at.desc())
    ).all()
    active = [r for r in rows if (_as_utc(r.expires_at) or now) > now]
    return [_serialize_share_link(r) for r in active]


@app.delete("/api/trips/{trip_id}/share-links")
def revoke_all_trip_share_links(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = get_owned_trip_or_404(db, trip_id, user)
    rows = db.scalars(
        select(TripShareLink).where(
            TripShareLink.trip_id == trip.id,
            TripShareLink.user_id == user.id,
            TripShareLink.is_revoked.is_(False),
        )
    ).all()
    for r in rows:
        r.is_revoked = True
    db.commit()
    return {"revoked": len(rows)}


@app.delete("/api/share-links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_single_share_link(
    link_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    link = db.scalar(
        select(TripShareLink).where(TripShareLink.id == link_id, TripShareLink.user_id == user.id)
    )
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Share link not found")
    link.is_revoked = True
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/shared/{token}", response_model=SharedTripPayloadResponse)
def get_shared_trip_view(token: str, request: Request, response: Response, db: Session = Depends(get_db)):
    link = _get_valid_share_link_or_404(db, token)
    link.last_accessed_at = utcnow()
    record_ops_event(
        db,
        "share_link_opened",
        session_seed=f"{token}:{request.headers.get('user-agent', '')[:60]}",
        is_admin_or_test=is_admin_or_test_user(link.user),
        props={"scope_type": link.scope_type},
    )
    db.commit()

    trip = link.trip
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"

    scoped_items: list[ChecklistItemResponse] = []
    scoped_shops: list[ShoppingItemResponse] = []
    used_preset_keys: set[str] = set()

    if link.scope_type == "tobuy":
        for si in trip.shopping_items or []:
            if _shop_matches_share_scope(si, link):
                serialized = serialize_shopping_item(si)
                scoped_shops.append(serialized)
                if serialized.trip_item_preset_key:
                    used_preset_keys.add(serialized.trip_item_preset_key)
    else:
        scoped_item_ids: set[uuid.UUID] = set()
        for item in trip.items or []:
            if _item_matches_share_scope(item, link):
                scoped_items.append(ChecklistItemResponse.model_validate(item))
                scoped_item_ids.add(item.id)
                if item.preset_key:
                    used_preset_keys.add(item.preset_key)
        # Also return linked shopping_items ONLY for scoped checklist items so guest sees To Buy / Bought status
        for si in trip.shopping_items or []:
            if si.trip_item_id and si.trip_item_id in scoped_item_ids:
                scoped_shops.append(serialize_shopping_item(si))

    translations: dict = {}
    for pk in used_preset_keys:
        pitem = ALL_PRESET_ITEMS_BY_KEY.get(pk)
        if pitem:
            translations[pk] = {"text": pitem.get("text", {}), "note": pitem.get("note", {})}

    return SharedTripPayloadResponse(
        trip_title=trip.title,
        destination=trip.destination or "",
        start_date=trip.start_date,
        scope_type=link.scope_type,
        label=link.label or "",
        lang=link.lang or "en",
        allow_edit=bool(link.allow_edit),
        expires_at=_as_utc(link.expires_at) or utcnow(),
        travelers=list(trip.travelers or []),
        bags=list(trip.bags or []),
        custom_categories=list((link.user.preferences or {}).get("custom_categories") or []) if link.user else [],
        items=scoped_items,
        shopping_items=scoped_shops,
        preset_translations=translations,
    )


@app.patch("/api/shared/{token}/items/{item_id}")
def patch_shared_item(
    token: str,
    item_id: uuid.UUID,
    payload: SharedItemPatchRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    link = _get_valid_share_link_or_404(db, token)
    if not link.allow_edit:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This shared link is view-only")

    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"

    trip = link.trip

    if link.scope_type == "tobuy":
        si = db.scalar(
            select(ShoppingItem)
            .options(selectinload(ShoppingItem.trip_item))
            .where(ShoppingItem.id == item_id, ShoppingItem.trip_id == trip.id)
        )
        if not si or not _shop_matches_share_scope(si, link):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found in shared list")
        if payload.status in ("to_buy", "bought"):
            si.status = payload.status
            si.bought_at = utcnow() if payload.status == "bought" else None
            if si.trip_item is not None:
                si.trip_item.errand_tag = "to_buy" if payload.status == "to_buy" else None
                si.trip_item.updated_at = utcnow()
        if payload.quantity is not None:
            si.quantity = max(1, min(99, payload.quantity))
        if payload.spec_note is not None:
            si.spec_note = payload.spec_note.strip()
        si.updated_at = utcnow()
        link.last_accessed_at = utcnow()
        db.commit()
        db.refresh(si)
        return serialize_shopping_item(si)

    # Checklist scope
    item = db.scalar(
        select(ChecklistItem).where(ChecklistItem.id == item_id, ChecklistItem.trip_id == trip.id)
    )
    if not item or not _item_matches_share_scope(item, link):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found in shared list")

    old_status = item.status
    req_changed = payload.qty_required is not None
    packed_changed = payload.qty_packed is not None
    if req_changed:
        item.qty_required = max(1, min(99, payload.qty_required))
        item.qty_packed = min(item.qty_packed or 0, item.qty_required)
    if packed_changed:
        item.qty_packed = max(0, min(item.qty_required or 1, payload.qty_packed))
    if payload.note is not None:
        item.note = payload.note.strip()

    target_status = payload.status if payload.status in ("pending", "packed", "skipped") else None
    if target_status is None and (packed_changed or req_changed) and item.status != "skipped":
        if (item.qty_packed or 0) >= (item.qty_required or 1):
            target_status = "packed"
        elif item.status == "packed":
            target_status = "pending"

    if item.is_essential and target_status == "skipped":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Essential items cannot be marked Not Needed.",
        )

    if target_status is not None:
        if target_status == "packed" and not packed_changed:
            item.qty_packed = max(1, item.qty_required or 1)
        elif target_status == "pending" and not packed_changed and old_status == "packed":
            item.qty_packed = 0
        elif target_status == "skipped" and not packed_changed:
            item.qty_packed = 0

    if target_status is not None and target_status != old_status:
        item.status = target_status
        if target_status == "packed":
            item.errand_tag = None
            linked_shops = db.scalars(
                select(ShoppingItem).where(
                    ShoppingItem.trip_item_id == item.id,
                    ShoppingItem.trip_id == trip.id,
                )
            ).all()
            for si in linked_shops:
                if si.status != "bought":
                    si.status = "bought"
                    si.bought_at = utcnow()
                    si.updated_at = utcnow()
        elif target_status == "skipped" and item.errand_tag == "to_buy":
            item.errand_tag = None
        db.add(
            PackingEvent(
                user_id=trip.user_id,
                trip_id=trip.id,
                item_id=item.id,
                item_text=item.text,
                category=item.category,
                from_status=old_status,
                to_status=target_status,
            )
        )

    item.updated_at = utcnow()
    link.last_accessed_at = utcnow()
    db.flush()
    sync_trip_completion_timestamp(trip, trip.items)
    db.commit()
    db.refresh(item)
    return ChecklistItemResponse.model_validate(item)


# ==============================================================================
# Static Frontend Fallback
# ==============================================================================

# Ensure WebVTT, MP4, & MP3 MIME types are registered across Windows/Linux platforms
mimetypes.add_type("text/vtt", ".vtt")
mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("audio/mpeg", ".mp3")

_frontend_dir = Path(__file__).resolve().parents[1] / "frontend"
if not _frontend_dir.exists():
    _frontend_dir = Path(__file__).resolve().parents[2] / "frontend"

if _frontend_dir.exists():
    if (_frontend_dir / "icons").exists():
        app.mount("/icons", StaticFiles(directory=str(_frontend_dir / "icons")), name="icons")
    if (_frontend_dir / "media").exists():
        app.mount("/media", StaticFiles(directory=str(_frontend_dir / "media")), name="media")

    @app.get("/manifest.webmanifest", include_in_schema=False)
    def serve_manifest():
        return FileResponse(_frontend_dir / "manifest.webmanifest", media_type="application/manifest+json")

    @app.get("/sw.js", include_in_schema=False)
    def serve_sw():
        return FileResponse(_frontend_dir / "sw.js", media_type="application/javascript")

    @app.get("/i18n-extra.js", include_in_schema=False)
    def serve_i18n_extra():
        return FileResponse(_frontend_dir / "i18n-extra.js", media_type="application/javascript")

    @app.get("/features-family.js", include_in_schema=False)
    def serve_features_family():
        return FileResponse(_frontend_dir / "features-family.js", media_type="application/javascript")

    @app.get("/features-wardrobe.js", include_in_schema=False)
    def serve_features_wardrobe():
        return FileResponse(_frontend_dir / "features-wardrobe.js", media_type="application/javascript")

    @app.get("/", include_in_schema=False)
    @app.get("/index.html", include_in_schema=False)
    def serve_index(request: Request):
        html = (_frontend_dir / "index.html").read_text(encoding="utf-8")
        base_url = str(request.base_url).rstrip("/")
        if request.headers.get("x-forwarded-proto") == "https" and base_url.startswith("http://"):
            base_url = "https://" + base_url[len("http://"):]
        og_replacement = (
            f'<meta property="og:url" content="{base_url}/" />\n'
            f'  <meta property="og:image" content="{base_url}/icons/icon-512.png" />'
        )
        html = html.replace('<meta property="og:image" content="/icons/icon-512.png" />', og_replacement, 1)
        if get_settings().app_env.lower() != "prod":
            html = html.replace(
                '<meta name="viewport"',
                '<meta name="robots" content="noindex, nofollow" />\n  <meta name="viewport"',
                1,
            )
        return HTMLResponse(content=html)

    @app.get("/s/{token}", include_in_schema=False)
    def serve_shared_guest_page(token: str, request: Request):
        """Serve standalone no-login guest check-off page with privacy-masked OG tags."""
        html = (_frontend_dir / "shared.html").read_text(encoding="utf-8")
        base_url = str(request.base_url).rstrip("/")
        if request.headers.get("x-forwarded-proto") == "https" and base_url.startswith("http://"):
            base_url = "https://" + base_url[len("http://"):]
        html = html.replace("__OG_IMAGE_URL__", f"{base_url}/icons/icon-512.png")
        return HTMLResponse(
            content=html,
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate",
                "X-Robots-Tag": "noindex, nofollow, noarchive",
            },
        )

    @app.get("/{portal_slug}", include_in_schema=False)
    def serve_ops_console(
        portal_slug: str,
        user: User | None = Depends(get_optional_user),
    ):
        """Serve the private Operations & Telemetry Console ONLY at the secret slug AND only to Admin.
        All other paths (including /admin.html, /admin, wrong slugs, or non-admin requests) return 404."""
        _verify_portal_slug_and_admin(portal_slug, user)
        return FileResponse(
            _frontend_dir / "ops_console.html",
            media_type="text/html",
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, private",
                "Pragma": "no-cache",
                "X-Robots-Tag": "noindex, nofollow, noarchive",
            },
        )
