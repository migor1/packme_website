"""Private Visual Wardrobe (My Closet) & Day-by-Day Outfit Planner API routes.

Enforces:
- Strict user ownership on every garment, photo, and outfit
- Per-user item cap (default 120) and strict WebP/JPEG size + magic-byte checks
- Single source of truth deduplication: 1 physical WardrobeItem = at most 1 ChecklistItem row per trip
- Clean cascade/SET NULL deletion + immediate object storage purge
"""

from datetime import timedelta
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, selectinload

from app.auth import get_current_user
from app.config import get_settings
from app.database import get_db
from app.models import ChecklistItem, Trip, TripOutfit, TripOutfitItem, User, WardrobeItem, utcnow
from app.ops_routes import is_admin_or_test_user, record_ops_event
from app.schemas import (
    TripOutfitCreate,
    TripOutfitItemsAssignRequest,
    TripOutfitRemoveItemResult,
    TripOutfitResponse,
    TripOutfitUpdate,
    WardrobeBulkDeleteRequest,
    WardrobeItemCreate,
    WardrobeItemResponse,
    WardrobeItemUpdate,
    WardrobeListResponse,
    WardrobePackToTripRequest,
    WardrobeUploadUrlRequest,
    WardrobeUploadUrlResponse,
)
from app.storage import (
    ALLOWED_IMAGE_CONTENT_TYPES,
    is_valid_image_bytes,
    validate_user_key_prefix,
    wardrobe_storage,
)

router = APIRouter(tags=["wardrobe-outfits"])


def _clean_tags(tags: list[str] | None) -> list[str]:
    if not tags:
        return []
    seen = set()
    cleaned = []
    for raw in tags:
        t = str(raw or "").strip().lower()[:32]
        if t and t not in seen:
            seen.add(t)
            cleaned.append(t)
        if len(cleaned) >= 12:
            break
    return cleaned


def serialize_wardrobe_item(wi: WardrobeItem, outfit_count: int = 0) -> WardrobeItemResponse:
    return WardrobeItemResponse(
        id=wi.id,
        name=wi.name,
        category=wi.category,
        tags=list(wi.tags or []),
        traveler=wi.traveler,
        image_url=wardrobe_storage.get_read_url(wi.id, wi.image_key, "full"),
        thumb_url=wardrobe_storage.get_read_url(wi.id, wi.thumb_key or wi.image_key, "thumb"),
        outfit_count=outfit_count,
        created_at=wi.created_at,
        last_used_at=wi.last_used_at,
    )


def serialize_trip_outfit(outfit: TripOutfit) -> TripOutfitResponse:
    garments = [
        serialize_wardrobe_item(link.wardrobe_item)
        for link in (outfit.items or [])
        if link.wardrobe_item is not None
    ]
    return TripOutfitResponse(
        id=outfit.id,
        trip_id=outfit.trip_id,
        day_index=outfit.day_index,
        occasion=outfit.occasion,
        traveler=outfit.traveler,
        notes=outfit.notes or "",
        sort_order=outfit.sort_order or 0,
        items=garments,
        created_at=outfit.created_at,
    )


def _ensure_wardrobe_item_in_trip_checklist(
    db: Session,
    trip: Trip,
    user: User,
    wi: WardrobeItem,
    traveler_hint: str | None = None,
) -> ChecklistItem:
    """Idempotent deduplicated sync: 1 physical garment = at most 1 row in checklist_items per trip."""
    existing = db.scalar(
        select(ChecklistItem).where(
            ChecklistItem.trip_id == trip.id,
            ChecklistItem.wardrobe_item_id == wi.id,
        )
    )
    now = utcnow()
    wi.last_used_at = now
    if existing is not None:
        # If previously marked skipped, restore to pending now that the user explicitly picked it for an outfit
        if existing.status == "skipped":
            existing.status = "pending"
        return existing

    max_order = (
        db.scalar(select(func.max(ChecklistItem.original_order)).where(ChecklistItem.trip_id == trip.id))
        or 0
    )
    resolved_traveler = (wi.traveler or traveler_hint or "").strip() or None
    item = ChecklistItem(
        trip_id=trip.id,
        user_id=user.id,
        wardrobe_item_id=wi.id,
        original_order=int(max_order) + 1,
        text=wi.name,
        category="clothing",
        status="pending",
        traveler=resolved_traveler,
        qty_required=1,
        qty_packed=0,
        note="",
    )
    db.add(item)
    db.flush()
    return item


def _load_owned_outfit_or_404(db: Session, outfit_id: uuid.UUID, user: User) -> TripOutfit:
    outfit = db.scalar(
        select(TripOutfit)
        .options(selectinload(TripOutfit.items).selectinload(TripOutfitItem.wardrobe_item))
        .where(TripOutfit.id == outfit_id, TripOutfit.user_id == user.id)
    )
    if not outfit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outfit not found")
    return outfit


def _load_owned_trip_basic_or_404(db: Session, trip_id: uuid.UUID, user: User) -> Trip:
    trip = db.scalar(select(Trip).where(Trip.id == trip_id, Trip.user_id == user.id))
    if not trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return trip


# ==============================================================================
# Presigned Direct Upload & Private Authenticated Media Serving
# ==============================================================================

@router.post("/api/wardrobe/upload-url", response_model=WardrobeUploadUrlResponse)
def create_wardrobe_upload_url(
    payload: WardrobeUploadUrlRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    current_count = db.scalar(select(func.count()).select_from(WardrobeItem).where(WardrobeItem.user_id == user.id)) or 0
    if current_count >= settings.wardrobe_max_items_per_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Closet limit reached ({settings.wardrobe_max_items_per_user} items). Delete unused items to add more.",
        )
    if payload.content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported image format")

    item_id = uuid.uuid4()
    info = wardrobe_storage.create_presigned_upload_urls(
        user_id=user.id,
        item_id=item_id,
        content_type=payload.content_type,
        main_size=payload.main_size,
        thumb_size=payload.thumb_size,
    )
    return WardrobeUploadUrlResponse(**info)


@router.put("/api/wardrobe/local-upload")
async def upload_local_wardrobe_blob(
    request: Request,
    token: str = Query(..., min_length=10),
    user: User = Depends(get_current_user),
):
    """Localhost/dev counterpart to S3/R2 presigned PUT URL (same client flow)."""
    claims = wardrobe_storage.verify_local_upload_token(token)
    if not claims or claims.get("sub") != str(user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid or expired upload token")

    key = str(claims.get("key") or "")
    expected_ct = str(claims.get("ct") or "image/webp")
    max_bytes = int(claims.get("max") or 563200)
    if not validate_user_key_prefix(user.id, key):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid object key")

    body = await request.body()
    if not body or len(body) > max_bytes:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Compressed image exceeds size limit")
    if not is_valid_image_bytes(body, expected_ct):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image file content")

    wardrobe_storage.save_local_object(key, body)
    return {"ok": True, "key": key, "bytes": len(body)}


@router.get("/api/wardrobe/media/{item_id}/{variant}")
def get_local_wardrobe_media(
    item_id: uuid.UUID,
    variant: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Strictly owner-authenticated private media endpoint (used in local storage mode)."""
    if variant not in ("thumb", "full"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    wi = db.scalar(select(WardrobeItem).where(WardrobeItem.id == item_id, WardrobeItem.user_id == user.id))
    if not wi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    key = wi.thumb_key if (variant == "thumb" and wi.thumb_key) else wi.image_key
    result = wardrobe_storage.read_local_object(key)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")
    data, content_type = result
    return Response(
        content=data,
        media_type=content_type,
        headers={
            "Cache-Control": "private, max-age=3600",
            "X-Content-Type-Options": "nosniff",
        },
    )


# ==============================================================================
# Layer 1 — Private Reusable Wardrobe (My Closet) CRUD & Bulk Cleanup
# ==============================================================================

@router.get("/api/wardrobe/items", response_model=WardrobeListResponse)
def list_wardrobe_items(
    category: str | None = Query(default=None),
    tag: str | None = Query(default=None),
    q: str | None = Query(default=None),
    unused_months: int | None = Query(default=None, ge=1, le=36),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    all_items = db.scalars(
        select(WardrobeItem)
        .where(WardrobeItem.user_id == user.id)
        .order_by(WardrobeItem.last_used_at.desc().nullslast(), WardrobeItem.created_at.desc())
    ).all()
    total_count = len(all_items)

    filtered = all_items
    if category and category != "all":
        filtered = [w for w in filtered if w.category == category]
    if tag and tag.strip():
        t_low = tag.strip().lower()
        filtered = [w for w in filtered if t_low in [str(x).lower() for x in (w.tags or [])]]
    if q and q.strip():
        needle = q.strip().lower()
        filtered = [
            w for w in filtered
            if needle in w.name.lower()
            or any(needle in str(x).lower() for x in (w.tags or []))
            or (w.traveler and needle in w.traveler.lower())
        ]
    if unused_months is not None:
        cutoff = utcnow() - timedelta(days=unused_months * 30)
        def _is_stale(w: WardrobeItem) -> bool:
            ref = w.last_used_at or w.created_at
            if ref is None:
                return True
            if ref.tzinfo is None:
                ref = ref.replace(tzinfo=cutoff.tzinfo)
            return ref < cutoff
        filtered = [w for w in filtered if _is_stale(w)]

    counts_rows = db.execute(
        select(TripOutfitItem.wardrobe_item_id, func.count(TripOutfitItem.outfit_id))
        .join(TripOutfit, TripOutfitItem.outfit_id == TripOutfit.id)
        .where(TripOutfit.user_id == user.id)
        .group_by(TripOutfitItem.wardrobe_item_id)
    ).all()
    outfit_counts = {row[0]: int(row[1]) for row in counts_rows}

    return WardrobeListResponse(
        items=[serialize_wardrobe_item(w, outfit_counts.get(w.id, 0)) for w in filtered],
        total_count=total_count,
        max_items=settings.wardrobe_max_items_per_user,
        storage_backend=wardrobe_storage.backend,
    )


@router.post("/api/wardrobe/items", response_model=WardrobeItemResponse, status_code=status.HTTP_201_CREATED)
def create_wardrobe_item(
    payload: WardrobeItemCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    current_count = db.scalar(select(func.count()).select_from(WardrobeItem).where(WardrobeItem.user_id == user.id)) or 0
    if current_count >= settings.wardrobe_max_items_per_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Closet limit reached ({settings.wardrobe_max_items_per_user} items).",
        )
    if not validate_user_key_prefix(user.id, payload.image_key) or not validate_user_key_prefix(user.id, payload.thumb_key):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid image key scope")

    wi = WardrobeItem(
        id=payload.id or uuid.uuid4(),
        user_id=user.id,
        name=payload.name.strip(),
        category=payload.category,
        tags=_clean_tags(payload.tags),
        traveler=(payload.traveler or "").strip() or None,
        image_key=(payload.image_key or "").strip() or None,
        thumb_key=(payload.thumb_key or "").strip() or None,
    )
    db.add(wi)
    db.commit()
    db.refresh(wi)
    return serialize_wardrobe_item(wi)


@router.patch("/api/wardrobe/items/{item_id}", response_model=WardrobeItemResponse)
def update_wardrobe_item(
    item_id: uuid.UUID,
    payload: WardrobeItemUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wi = db.scalar(select(WardrobeItem).where(WardrobeItem.id == item_id, WardrobeItem.user_id == user.id))
    if not wi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wardrobe item not found")

    old_keys_to_purge: list[str | None] = []
    if payload.name is not None:
        wi.name = payload.name.strip()
    if payload.category is not None:
        wi.category = payload.category
    if payload.tags is not None:
        wi.tags = _clean_tags(payload.tags)
    if "traveler" in payload.model_fields_set:
        wi.traveler = (payload.traveler or "").strip() or None
        # Keep active trip checklist rows in sync with the garment's updated owner
        active_trip_ids = select(Trip.id).where(Trip.user_id == user.id, Trip.status == "active")
        db.execute(
            update(ChecklistItem)
            .where(
                ChecklistItem.user_id == user.id,
                ChecklistItem.wardrobe_item_id == wi.id,
                ChecklistItem.trip_id.in_(active_trip_ids),
            )
            .values(traveler=wi.traveler)
        )
    if payload.image_key is not None:
        if not validate_user_key_prefix(user.id, payload.image_key):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid image key scope")
        if wi.image_key and wi.image_key != payload.image_key:
            old_keys_to_purge.append(wi.image_key)
        wi.image_key = payload.image_key.strip() or None
    if payload.thumb_key is not None:
        if not validate_user_key_prefix(user.id, payload.thumb_key):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid thumb key scope")
        if wi.thumb_key and wi.thumb_key != payload.thumb_key:
            old_keys_to_purge.append(wi.thumb_key)
        wi.thumb_key = payload.thumb_key.strip() or None

    db.commit()
    db.refresh(wi)
    if old_keys_to_purge:
        wardrobe_storage.delete_keys(old_keys_to_purge)
    return serialize_wardrobe_item(wi)


@router.delete("/api/wardrobe/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_wardrobe_item(
    item_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wi = db.scalar(select(WardrobeItem).where(WardrobeItem.id == item_id, WardrobeItem.user_id == user.id))
    if not wi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wardrobe item not found")

    keys = [wi.image_key, wi.thumb_key]
    # Explicit SQLite parity alongside PostgreSQL ON DELETE SET NULL / CASCADE
    db.execute(
        update(ChecklistItem)
        .where(ChecklistItem.wardrobe_item_id == wi.id, ChecklistItem.user_id == user.id)
        .values(wardrobe_item_id=None)
    )
    db.execute(delete(TripOutfitItem).where(TripOutfitItem.wardrobe_item_id == wi.id))
    record_ops_event(
        db,
        "wardrobe_item_deleted",
        session_seed=str(user.id),
        is_admin_or_test=is_admin_or_test_user(user),
        props={"count": 1, "category": wi.category},
    )
    db.delete(wi)
    db.commit()
    wardrobe_storage.delete_keys(keys)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/api/wardrobe/items/bulk-delete")
def bulk_delete_wardrobe_items(
    payload: WardrobeBulkDeleteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items_to_del = db.scalars(
        select(WardrobeItem).where(WardrobeItem.user_id == user.id, WardrobeItem.id.in_(payload.ids))
    ).all()
    if not items_to_del:
        return {"deleted": 0}

    ids = [w.id for w in items_to_del]
    keys: list[str | None] = []
    for w in items_to_del:
        keys.append(w.image_key)
        keys.append(w.thumb_key)

    db.execute(
        update(ChecklistItem)
        .where(ChecklistItem.wardrobe_item_id.in_(ids), ChecklistItem.user_id == user.id)
        .values(wardrobe_item_id=None)
    )
    db.execute(delete(TripOutfitItem).where(TripOutfitItem.wardrobe_item_id.in_(ids)))
    record_ops_event(
        db,
        "wardrobe_item_deleted",
        session_seed=str(user.id),
        is_admin_or_test=is_admin_or_test_user(user),
        props={"count": len(ids)},
    )
    db.execute(delete(WardrobeItem).where(WardrobeItem.id.in_(ids), WardrobeItem.user_id == user.id))
    db.commit()
    wardrobe_storage.delete_keys(keys)
    return {"deleted": len(ids)}


@router.post("/api/trips/{trip_id}/pack-from-wardrobe")
def pack_wardrobe_items_into_trip(
    trip_id: uuid.UUID,
    payload: WardrobePackToTripRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Sprint 1 direct pick: add selected Closet items directly into a trip's packing list (deduplicated)."""
    trip = _load_owned_trip_basic_or_404(db, trip_id, user)
    garments = db.scalars(
        select(WardrobeItem).where(WardrobeItem.user_id == user.id, WardrobeItem.id.in_(payload.wardrobe_item_ids))
    ).all()
    added_or_existing = []
    for wi in garments:
        ci = _ensure_wardrobe_item_in_trip_checklist(db, trip, user, wi, payload.traveler)
        added_or_existing.append(str(ci.id))
    db.commit()
    return {"ok": True, "synced_count": len(added_or_existing)}


# ==============================================================================
# Layer 2 & 3 — Trip Outfit Planner + Auto-Synced Deduplicated Packing List
# ==============================================================================

@router.get("/api/trips/{trip_id}/outfits", response_model=list[TripOutfitResponse])
def list_trip_outfits(
    trip_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _load_owned_trip_basic_or_404(db, trip_id, user)
    outfits = db.scalars(
        select(TripOutfit)
        .options(selectinload(TripOutfit.items).selectinload(TripOutfitItem.wardrobe_item))
        .where(TripOutfit.trip_id == trip_id, TripOutfit.user_id == user.id)
        .order_by(TripOutfit.day_index.asc(), TripOutfit.sort_order.asc(), TripOutfit.created_at.asc())
    ).all()
    return [serialize_trip_outfit(o) for o in outfits]


@router.post("/api/trips/{trip_id}/outfits", response_model=TripOutfitResponse, status_code=status.HTTP_201_CREATED)
def create_trip_outfit(
    trip_id: uuid.UUID,
    payload: TripOutfitCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = _load_owned_trip_basic_or_404(db, trip_id, user)
    outfit = TripOutfit(
        trip_id=trip.id,
        user_id=user.id,
        day_index=payload.day_index,
        occasion=payload.occasion.strip(),
        traveler=(payload.traveler or "").strip() or None,
        notes=(payload.notes or "").strip(),
        sort_order=payload.sort_order,
    )
    db.add(outfit)
    db.flush()

    if payload.wardrobe_item_ids:
        garments = db.scalars(
            select(WardrobeItem).where(WardrobeItem.user_id == user.id, WardrobeItem.id.in_(payload.wardrobe_item_ids))
        ).all()
        for wi in garments:
            db.add(TripOutfitItem(outfit_id=outfit.id, wardrobe_item_id=wi.id))
            _ensure_wardrobe_item_in_trip_checklist(db, trip, user, wi, outfit.traveler)

    db.commit()
    return serialize_trip_outfit(_load_owned_outfit_or_404(db, outfit.id, user))


@router.patch("/api/outfits/{outfit_id}", response_model=TripOutfitResponse)
def update_trip_outfit(
    outfit_id: uuid.UUID,
    payload: TripOutfitUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    outfit = _load_owned_outfit_or_404(db, outfit_id, user)
    if payload.day_index is not None:
        outfit.day_index = payload.day_index
    if payload.occasion is not None:
        outfit.occasion = payload.occasion.strip()
    if payload.traveler is not None:
        outfit.traveler = payload.traveler.strip() or None
    if payload.notes is not None:
        outfit.notes = payload.notes.strip()
    if payload.sort_order is not None:
        outfit.sort_order = payload.sort_order
    db.commit()
    return serialize_trip_outfit(_load_owned_outfit_or_404(db, outfit.id, user))


@router.delete("/api/outfits/{outfit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip_outfit(
    outfit_id: uuid.UUID,
    prune_unused: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    outfit = _load_owned_outfit_or_404(db, outfit_id, user)
    trip_id = outfit.trip_id
    affected_wi_ids = [link.wardrobe_item_id for link in (outfit.items or [])]

    db.execute(delete(TripOutfitItem).where(TripOutfitItem.outfit_id == outfit.id))
    db.delete(outfit)
    db.flush()

    if prune_unused and affected_wi_ids:
        still_used = set(
            db.scalars(
                select(TripOutfitItem.wardrobe_item_id)
                .join(TripOutfit, TripOutfit.id == TripOutfitItem.outfit_id)
                .where(
                    TripOutfit.trip_id == trip_id,
                    TripOutfitItem.wardrobe_item_id.in_(affected_wi_ids),
                )
            ).all()
        )
        orphans = [wid for wid in affected_wi_ids if wid not in still_used]
        if orphans:
            db.execute(
                delete(ChecklistItem).where(
                    ChecklistItem.trip_id == trip_id,
                    ChecklistItem.wardrobe_item_id.in_(orphans),
                    ChecklistItem.status == "pending",
                )
            )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/api/outfits/{outfit_id}/items", response_model=TripOutfitResponse)
def assign_items_to_outfit(
    outfit_id: uuid.UUID,
    payload: TripOutfitItemsAssignRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    outfit = _load_owned_outfit_or_404(db, outfit_id, user)
    trip = _load_owned_trip_basic_or_404(db, outfit.trip_id, user)
    existing_ids = {link.wardrobe_item_id for link in (outfit.items or [])}

    garments = db.scalars(
        select(WardrobeItem).where(WardrobeItem.user_id == user.id, WardrobeItem.id.in_(payload.wardrobe_item_ids))
    ).all()
    for wi in garments:
        if wi.id not in existing_ids:
            db.add(TripOutfitItem(outfit_id=outfit.id, wardrobe_item_id=wi.id))
            existing_ids.add(wi.id)
        _ensure_wardrobe_item_in_trip_checklist(db, trip, user, wi, outfit.traveler)

    db.commit()
    return serialize_trip_outfit(_load_owned_outfit_or_404(db, outfit.id, user))


@router.delete("/api/outfits/{outfit_id}/items/{wardrobe_item_id}", response_model=TripOutfitRemoveItemResult)
def remove_item_from_outfit(
    outfit_id: uuid.UUID,
    wardrobe_item_id: uuid.UUID,
    remove_from_packing: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    outfit = _load_owned_outfit_or_404(db, outfit_id, user)
    trip_id = outfit.trip_id

    db.execute(
        delete(TripOutfitItem).where(
            TripOutfitItem.outfit_id == outfit.id,
            TripOutfitItem.wardrobe_item_id == wardrobe_item_id,
        )
    )
    db.flush()

    remaining_uses = (
        db.scalar(
            select(func.count())
            .select_from(TripOutfitItem)
            .join(TripOutfit, TripOutfit.id == TripOutfitItem.outfit_id)
            .where(
                TripOutfit.trip_id == trip_id,
                TripOutfitItem.wardrobe_item_id == wardrobe_item_id,
            )
        )
        or 0
    )

    ci = db.scalar(
        select(ChecklistItem).where(
            ChecklistItem.trip_id == trip_id,
            ChecklistItem.wardrobe_item_id == wardrobe_item_id,
        )
    )
    auto_removed = False
    ci_id = ci.id if ci else None
    ci_status = ci.status if ci else None

    if remaining_uses == 0 and ci is not None and remove_from_packing:
        db.delete(ci)
        auto_removed = True
        ci_id = None
        ci_status = None

    db.commit()
    updated_outfit = serialize_trip_outfit(_load_owned_outfit_or_404(db, outfit.id, user))
    return TripOutfitRemoveItemResult(
        outfit=updated_outfit,
        remaining_outfit_uses=int(remaining_uses),
        checklist_item_id=ci_id,
        checklist_item_status=ci_status,
        auto_removed_from_packing=auto_removed,
    )
