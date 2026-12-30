from datetime import date, datetime, timezone
import uuid

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    Uuid,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


JSONType = JSON().with_variant(JSONB, "postgresql")


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="user")  # 'admin' | 'user'
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    token_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    preferences: Mapped[dict] = mapped_column(JSONType, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    master_lists: Mapped[list["MasterList"]] = relationship(
        "MasterList", back_populates="user", cascade="all, delete-orphan"
    )
    trips: Mapped[list["Trip"]] = relationship("Trip", back_populates="user", cascade="all, delete-orphan")
    wardrobe_items: Mapped[list["WardrobeItem"]] = relationship(
        "WardrobeItem", back_populates="user", cascade="all, delete-orphan"
    )


class MasterList(Base):
    """Reusable personal master template (forked from pre-defined presets or custom-built)."""

    __tablename__ = "master_lists"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    activity_tag: Mapped[str] = mapped_column(String(40), nullable=False, default="custom")
    profile_tags: Mapped[dict] = mapped_column(JSONType, nullable=False, default=dict)
    next_time_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship("User", back_populates="master_lists")
    items: Mapped[list["MasterListItem"]] = relationship(
        "MasterListItem",
        back_populates="master_list",
        cascade="all, delete-orphan",
        order_by="MasterListItem.original_order.asc().nullslast(), MasterListItem.created_at.asc()",
    )


class MasterListItem(Base):
    __tablename__ = "master_list_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    master_list_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("master_lists.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    preset_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    text: Mapped[str] = mapped_column(String(300), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, default="flight")
    note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    master_list: Mapped["MasterList"] = relationship("MasterList", back_populates="items")


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_master_list_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("master_lists.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    destination: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    checkout_date: Mapped[str | None] = mapped_column(String(10), nullable=True)  # 'YYYY-MM-DD' hotel wall-clock
    checkout_time: Mapped[str | None] = mapped_column(String(5), nullable=True)   # 'HH:MM' 24h hotel wall-clock
    checkout_alert_mins: Mapped[int | None] = mapped_column(Integer, nullable=True, default=60)
    checkout_remind_60m: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    checkout_remind_15m: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    travelers: Mapped[list] = mapped_column(JSONType, nullable=False, default=list)
    bags: Mapped[list] = mapped_column(JSONType, nullable=False, default=list)  # optional named bags [{id,name,type}]
    next_time_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")  # 'active' | 'archived'
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="trips")
    source_master_list: Mapped["MasterList | None"] = relationship("MasterList")
    items: Mapped[list["ChecklistItem"]] = relationship(
        "ChecklistItem",
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="ChecklistItem.original_order.asc().nullslast(), ChecklistItem.created_at.asc()",
    )
    laundry_batches: Mapped[list["LaundryBatch"]] = relationship(
        "LaundryBatch",
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="LaundryBatch.created_at.desc()",
    )
    shopping_items: Mapped[list["ShoppingItem"]] = relationship(
        "ShoppingItem",
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="ShoppingItem.created_at.asc()",
    )
    outfits: Mapped[list["TripOutfit"]] = relationship(
        "TripOutfit",
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="TripOutfit.day_index.asc(), TripOutfit.sort_order.asc(), TripOutfit.created_at.asc()",
    )


class ChecklistItem(Base):
    __tablename__ = "checklist_items"
    __table_args__ = (
        Index("ix_checklist_items_trip_status", "trip_id", "status"),
        Index("ix_checklist_items_user_category", "user_id", "category"),
        Index(
            "ix_unique_trip_wardrobe_item",
            "trip_id",
            "wardrobe_item_id",
            unique=True,
            sqlite_where=text("wardrobe_item_id IS NOT NULL"),
            postgresql_where=text("wardrobe_item_id IS NOT NULL"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trip_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    wardrobe_item_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("wardrobe_items.id", ondelete="SET NULL"), nullable=True, index=True
    )
    original_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    preset_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    text: Mapped[str] = mapped_column(String(300), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, default="flight")
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")  # 'pending' | 'packed' | 'skipped'
    errand_tag: Mapped[str | None] = mapped_column(String(20), nullable=True, default=None)  # None | 'to_buy' | 'laundry'
    is_return_only: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # True for '+ Bought on trip' (Checkout Sweep only)
    traveler: Mapped[str | None] = mapped_column(String(60), nullable=True, default=None)
    qty_required: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    qty_packed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    bag_type: Mapped[str | None] = mapped_column(String(24), nullable=True, default=None)  # 'carry_on' | 'checked' | 'car' | 'stroller_gear' | 'morning_of'
    bag_id: Mapped[str | None] = mapped_column(String(40), nullable=True, default=None)  # optional named trip bag
    is_essential: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="items")
    wardrobe_item: Mapped["WardrobeItem | None"] = relationship("WardrobeItem")


class WardrobeItem(Base):
    """User's private reusable visual wardrobe garment (compressed WebP stored privately)."""

    __tablename__ = "wardrobe_items"
    __table_args__ = (
        Index("ix_wardrobe_items_user_category", "user_id", "category"),
        Index("ix_wardrobe_items_user_last_used", "user_id", "last_used_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, default="top")  # top|bottom|dress|shoes|outerwear|swimwear|accessory
    tags: Mapped[list] = mapped_column(JSONType, nullable=False, default=list)
    traveler: Mapped[str | None] = mapped_column(String(60), nullable=True, default=None)
    image_key: Mapped[str | None] = mapped_column(String(320), nullable=True, default=None)
    thumb_key: Mapped[str | None] = mapped_column(String(320), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    user: Mapped["User"] = relationship("User", back_populates="wardrobe_items")


class TripOutfit(Base):
    """Day + Occasion outfit slot inside a specific trip (e.g. Day 1 · Dinner)."""

    __tablename__ = "trip_outfits"
    __table_args__ = (
        Index("ix_trip_outfits_trip_day", "trip_id", "day_index", "sort_order"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trip_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    day_index: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    occasion: Mapped[str] = mapped_column(String(80), nullable=False, default="Morning")
    traveler: Mapped[str | None] = mapped_column(String(60), nullable=True, default=None)
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="outfits")
    items: Mapped[list["TripOutfitItem"]] = relationship(
        "TripOutfitItem",
        back_populates="outfit",
        cascade="all, delete-orphan",
    )


class TripOutfitItem(Base):
    """Many-to-many link between a TripOutfit slot and reusable WardrobeItem garments."""

    __tablename__ = "trip_outfit_items"

    outfit_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trip_outfits.id", ondelete="CASCADE"), primary_key=True
    )
    wardrobe_item_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("wardrobe_items.id", ondelete="CASCADE"), primary_key=True
    )

    outfit: Mapped["TripOutfit"] = relationship("TripOutfit", back_populates="items")
    wardrobe_item: Mapped["WardrobeItem"] = relationship("WardrobeItem")


class PackingEvent(Base):
    __tablename__ = "packing_events"
    __table_args__ = (
        Index("ix_packing_events_user_created", "user_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trip_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trips.id", ondelete="SET NULL"), nullable=True, index=True
    )
    item_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    item_text: Mapped[str] = mapped_column(String(300), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    from_status: Mapped[str] = mapped_column(String(16), nullable=False)
    to_status: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)


class LaundryBatch(Base):
    """Hotel or external laundry drop-off batch for return verification during Checkout Sweep."""

    __tablename__ = "laundry_batches"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trip_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    hotel_label: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    source_type: Mapped[str] = mapped_column(String(20), nullable=False, default="hotel")  # 'hotel' | 'external'
    vendor_name: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    ticket_number: Mapped[str] = mapped_column(String(60), nullable=False, default="")
    expected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expected_timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    expected_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    returned_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    payment_status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="pay_on_pickup"
    )  # 'paid' | 'room_folio' | 'pay_on_pickup'
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="out"
    )  # 'out' | 'returned' | 'verified_packed' | 'archived'
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="laundry_batches")
    linked_items: Mapped[list["LaundryBatchItem"]] = relationship(
        "LaundryBatchItem",
        back_populates="batch",
        cascade="all, delete-orphan",
    )


class LaundryBatchItem(Base):
    """Links specific trip checklist items to an active laundry drop-off batch."""

    __tablename__ = "laundry_batch_items"

    batch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("laundry_batches.id", ondelete="CASCADE"), primary_key=True
    )
    item_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("checklist_items.id", ondelete="CASCADE"), primary_key=True
    )
    qty_sent: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    batch: Mapped["LaundryBatch"] = relationship("LaundryBatch", back_populates="linked_items")
    item: Mapped["ChecklistItem"] = relationship("ChecklistItem")


class ShoppingItem(Base):
    """Orthogonal pre-trip shopping errand (linked to a ChecklistItem or standalone purchase)."""

    __tablename__ = "shopping_items"
    __table_args__ = (
        Index("ix_shopping_items_trip_status", "trip_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trip_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trip_item_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("checklist_items.id", ondelete="CASCADE"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, default="flight")
    store: Mapped[str] = mapped_column(String(64), nullable=False, default="General")
    buy_channel: Mapped[str] = mapped_column(String(16), nullable=False, default="in_store")  # 'in_store' | 'online'
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    est_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD")
    spec_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="to_buy")  # 'to_buy' | 'bought'
    bought_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    trip: Mapped["Trip"] = relationship("Trip", back_populates="shopping_items")
    trip_item: Mapped["ChecklistItem | None"] = relationship("ChecklistItem")


class Feedback(Base):
    """Private user feedback, bug reports, suggestions, and opt-in ratings."""

    __tablename__ = "feedback"
    __table_args__ = (
        Index("ix_feedback_status", "status"),
        Index("ix_feedback_created_at", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    type: Mapped[str] = mapped_column(String(20), nullable=False, default="rating")  # 'rating' | 'suggestion' | 'bug'
    rating: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 1..5
    message: Mapped[str] = mapped_column(Text, nullable=False, default="")
    page_context: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    meta_json: Mapped[dict] = mapped_column(JSONType, nullable=False, default=dict)
    allow_public: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    visibility: Mapped[str] = mapped_column(String(24), nullable=False, default="private")  # 'private' | 'public_approved'
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="new")  # 'new' | 'reviewed' | 'planned' | 'done' | 'archived'
    admin_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user: Mapped["User | None"] = relationship("User")


class TripShareLink(Base):
    """Scoped, expiring no-login check-off link for family members (e.g. Dad's bag or Pharmacy run)."""

    __tablename__ = "trip_share_links"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    token: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    trip_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scope_type: Mapped[str] = mapped_column(String(16), nullable=False, default="checklist")  # 'checklist' | 'tobuy'
    traveler_filter: Mapped[str | None] = mapped_column(String(60), nullable=True)
    store_filter: Mapped[str | None] = mapped_column(String(80), nullable=True)
    bag_filter: Mapped[str | None] = mapped_column(String(24), nullable=True)
    essential_only: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    label: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    lang: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    allow_edit: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    last_accessed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    trip: Mapped["Trip"] = relationship("Trip")
    user: Mapped["User"] = relationship("User")


class OpsEvent(Base):
    """Lightweight privacy-safe product telemetry event (anonymous session hash, zero PII)."""

    __tablename__ = "ops_events"
    __table_args__ = (
        Index("ix_ops_events_name_created", "event_name", "created_at"),
        Index("ix_ops_events_created_at", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_name: Mapped[str] = mapped_column(String(48), nullable=False)
    session_hash: Mapped[str] = mapped_column(String(32), nullable=False, default="")
    is_admin_or_test: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    props: Mapped[dict] = mapped_column(JSONType, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
