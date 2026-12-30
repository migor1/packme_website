from datetime import date, datetime
from typing import Annotated, Literal
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

ItemStatus = Literal["pending", "packed", "skipped"]
ItemCategory = Annotated[str, Field(min_length=1, max_length=32, pattern=r"^[a-z0-9_-]+$")]
BagType = Literal["carry_on", "checked", "car", "stroller_gear", "morning_of"]
ErrandTag = Literal["to_buy", "laundry"]
LaundrySourceType = Literal["hotel", "external"]
LaundryPaymentStatus = Literal["paid", "room_folio", "pay_on_pickup"]
LaundryBatchStatus = Literal["out", "returned", "verified_packed", "archived"]
TripStatus = Literal["active", "archived"]
UserRole = Literal["admin", "user"]
LanguageCode = Literal["he", "ru", "en", "fr", "es"]
ActivityId = Literal[
    "general_vacation",
    "ski",
    "beach",
    "city_break",
    "business",
    "hiking",
    "road_trip",
    "camping",
    "winter_city",
    "cruise",
    "sports_gym",
    "baby_toddler",
    "pool_day",
    "beach_day",
    "picnic_bbq",
    "sleepover",
    "summer_camp",
    "er_gobag",
    "pet_travel",
]
GenderId = Literal["any", "male", "female"]
AgeGroupId = Literal["adult", "young", "senior"]


# --- Auth & User Schemas ---

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)
    remember_me: bool = True


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=120)
    lang: LanguageCode = "he"
    dark_mode: bool = False


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=8, max_length=128)


class DeleteAccountRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=256)


class TravelerProfile(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    color: str = Field(default="#2F5D46", max_length=24)


class BagProfile(BaseModel):
    id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(min_length=1, max_length=60)
    type: BagType = "checked"


class CustomCategoryDef(BaseModel):
    id: str = Field(min_length=1, max_length=32, pattern=r"^[a-z0-9_-]+$")
    name: str = Field(min_length=1, max_length=60)
    icon: str = Field(default="fa-tag", max_length=40)


class UserPreferencesUpdate(BaseModel):
    dark_mode: bool | None = None
    sound_enabled: bool | None = None
    current_view: Literal["categorized", "original", "person", "bag"] | None = None
    language: LanguageCode | None = None
    clock_format: Literal["auto", "24h", "12h"] | None = None
    default_currency: Literal["auto", "USD", "ILS", "EUR", "GBP"] | None = None
    family_members: list[TravelerProfile] | None = None
    custom_categories: list[CustomCategoryDef] | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    display_name: str
    role: UserRole
    is_active: bool
    preferences: dict
    created_at: datetime
    last_login_at: datetime | None = None


class AdminCreateUserRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=120)
    role: UserRole = "user"


class AdminUpdateUserRequest(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    role: UserRole | None = None
    is_active: bool | None = None
    new_password: str | None = Field(default=None, min_length=8, max_length=128)


class AuthStatusResponse(BaseModel):
    authenticated: bool
    allow_public_signup: bool
    user: UserResponse | None = None
    admin_portal_path: str | None = None
    intro_video_url: str | None = None
    intro_video_poster_url: str | None = None


# --- Composable Pre-Defined Presets Schemas ---

class PresetComposeRequest(BaseModel):
    activity: ActivityId = "ski"
    gender: GenderId = "any"
    age_group: AgeGroupId = "adult"
    with_kids: bool = False
    include_core: bool | None = None
    lang: LanguageCode = "he"
    excluded_keys: list[str] = Field(default_factory=list)


class PresetPreviewItem(BaseModel):
    preset_key: str
    original_order: int | None = None
    category: str
    layer: str = "core"
    text: str
    note: str = ""


class PresetPreviewResponse(BaseModel):
    activity: str
    profile_tags: dict
    total_items: int
    items: list[PresetPreviewItem]


# --- Personal Master Lists (Reusable Templates) Schemas ---

class MasterListItemCreate(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    category: ItemCategory = "flight"
    note: str = Field(default="", max_length=500)


class MasterListItemUpdate(BaseModel):
    text: str | None = Field(default=None, min_length=1, max_length=300)
    category: ItemCategory | None = None
    note: str | None = Field(default=None, max_length=500)


class MasterListItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    master_list_id: uuid.UUID
    original_order: int | None
    preset_key: str | None = None
    text: str
    category: str
    note: str
    updated_at: datetime


class MasterListCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=500)
    activity_tag: str = Field(default="custom", max_length=40)
    seed_defaults: bool = False


class MasterListFromPresetsRequest(PresetComposeRequest):
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=500)
    also_start_trip: bool = False
    trip_title: str | None = Field(default=None, max_length=160)
    trip_destination: str = Field(default="", max_length=160)
    trip_timezone: str = Field(default="", max_length=64)
    trip_start_date: date | None = None
    trip_end_date: date | None = None


class MasterListReorderRequest(BaseModel):
    item_ids: list[uuid.UUID] = Field(min_length=1)


class MasterListUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=500)
    next_time_note: str | None = Field(default=None, max_length=1500)


class MasterListSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    activity_tag: str
    profile_tags: dict
    next_time_note: str = ""
    item_count: int
    created_at: datetime
    updated_at: datetime


class MasterListDetailResponse(MasterListSummaryResponse):
    items: list[MasterListItemResponse]


class CreateTripFromMasterRequest(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    destination: str = Field(default="", max_length=160)
    timezone: str = Field(default="", max_length=64)
    start_date: date | None = None
    end_date: date | None = None


# --- Active Trip & Checklist Item Schemas ---

class ChecklistItemCreate(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    category: ItemCategory = "flight"
    preset_key: str | None = Field(default=None, max_length=80)
    note: str = Field(default="", max_length=500)
    errand_tag: ErrandTag | None = None
    is_return_only: bool = False
    traveler: str | None = Field(default=None, max_length=60)
    qty_required: int = Field(default=1, ge=1, le=99)
    qty_packed: int = Field(default=0, ge=0, le=99)
    bag_type: BagType | None = None
    bag_id: str | None = Field(default=None, max_length=40)
    is_essential: bool = False
    sync_to_master: bool = False


class ChecklistItemBulkCreate(BaseModel):
    items: list[ChecklistItemCreate] = Field(min_length=1, max_length=100)


class BulkQtyScaleEntry(BaseModel):
    item_id: uuid.UUID
    qty_required: int = Field(ge=1, le=99)


class TripScaleQuantitiesRequest(BaseModel):
    items: list[BulkQtyScaleEntry] = Field(min_length=1, max_length=200)


class ChecklistItemUpdate(BaseModel):
    text: str | None = Field(default=None, min_length=1, max_length=300)
    category: ItemCategory | None = None
    status: ItemStatus | None = None
    errand_tag: ErrandTag | None = None
    is_return_only: bool | None = None
    traveler: str | None = Field(default=None, max_length=60)
    qty_required: int | None = Field(default=None, ge=1, le=99)
    qty_packed: int | None = Field(default=None, ge=0, le=99)
    bag_type: BagType | None = None
    bag_id: str | None = Field(default=None, max_length=40)
    is_essential: bool | None = None
    note: str | None = Field(default=None, max_length=500)


class ChecklistItemOutfitRef(BaseModel):
    outfit_id: uuid.UUID
    day_index: int
    occasion: str


class ChecklistItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trip_id: uuid.UUID
    original_order: int | None
    preset_key: str | None = None
    wardrobe_item_id: uuid.UUID | None = None
    wardrobe_thumb_url: str | None = None
    wardrobe_image_url: str | None = None
    outfit_refs: list[ChecklistItemOutfitRef] = Field(default_factory=list)
    text: str
    category: str
    status: str
    errand_tag: str | None = None
    is_return_only: bool = False
    traveler: str | None = None
    qty_required: int = 1
    qty_packed: int = 0
    bag_type: str | None = None
    bag_id: str | None = None
    is_essential: bool = False
    note: str
    updated_at: datetime


class TripProgressSummary(BaseModel):
    total: int
    packed: int
    pending: int
    skipped: int
    active_required: int
    readiness_percent: int


class TripCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    destination: str = Field(default="", max_length=160)
    timezone: str = Field(default="", max_length=64)
    start_date: date | None = None
    end_date: date | None = None
    travelers: list[TravelerProfile] | None = None
    seed_defaults: bool = True
    clone_from_trip_id: uuid.UUID | None = None
    source_master_list_id: uuid.UUID | None = None


class TripUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    destination: str | None = Field(default=None, max_length=160)
    timezone: str | None = Field(default=None, max_length=64)
    checkout_date: str | None = Field(default=None, max_length=10)
    checkout_time: str | None = Field(default=None, max_length=5)
    checkout_alert_mins: int | None = Field(default=None, ge=0, le=1440)
    checkout_remind_60m: bool | None = None
    checkout_remind_15m: bool | None = None
    start_date: date | None = None
    end_date: date | None = None
    travelers: list[TravelerProfile] | None = None
    bags: list[BagProfile] | None = None
    next_time_note: str | None = Field(default=None, max_length=1500)
    sync_next_time_to_master: bool = False
    status: TripStatus | None = None


class TripResetRequest(BaseModel):
    mode: Literal["full", "unpack_only", "check_all_active", "restore_defaults", "remove_skipped"]


class TripSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    source_master_list_id: uuid.UUID | None = None
    source_master_list_title: str | None = None
    source_master_next_time_note: str | None = None
    title: str
    destination: str
    timezone: str = ""
    checkout_date: str | None = None
    checkout_time: str | None = None
    checkout_alert_mins: int | None = 60
    checkout_remind_60m: bool = True
    checkout_remind_15m: bool = True
    start_date: date | None
    end_date: date | None
    travelers: list[dict] = Field(default_factory=list)
    bags: list[dict] = Field(default_factory=list)
    next_time_note: str = ""
    status: str
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
    progress: TripProgressSummary


class LaundryBatchItemInput(BaseModel):
    item_id: uuid.UUID
    qty_sent: int = Field(default=1, ge=1, le=99)


class LaundryBatchItemResponse(BaseModel):
    item_id: uuid.UUID
    item_text: str
    preset_key: str | None = None
    qty_sent: int


class LaundryBatchCreate(BaseModel):
    hotel_label: str = Field(default="", max_length=120)
    source_type: LaundrySourceType = "hotel"
    vendor_name: str = Field(default="", max_length=160)
    ticket_number: str = Field(default="", max_length=60)
    expected_at: datetime | None = None
    expected_timezone: str = Field(default="", max_length=64)
    expected_count: int = Field(default=1, ge=1, le=200)
    payment_status: LaundryPaymentStatus = "pay_on_pickup"
    notes: str = Field(default="", max_length=500)
    linked_items: list[LaundryBatchItemInput] = Field(default_factory=list)


class LaundryBatchUpdate(BaseModel):
    hotel_label: str | None = Field(default=None, max_length=120)
    source_type: LaundrySourceType | None = None
    vendor_name: str | None = Field(default=None, max_length=160)
    ticket_number: str | None = Field(default=None, max_length=60)
    expected_at: datetime | None = None
    expected_timezone: str | None = Field(default=None, max_length=64)
    expected_count: int | None = Field(default=None, ge=1, le=200)
    returned_count: int | None = Field(default=None, ge=0, le=200)
    payment_status: LaundryPaymentStatus | None = None
    status: LaundryBatchStatus | None = None
    notes: str | None = Field(default=None, max_length=500)


class LaundryBatchResponse(BaseModel):
    id: uuid.UUID
    trip_id: uuid.UUID
    hotel_label: str
    source_type: str
    vendor_name: str
    ticket_number: str
    expected_at: datetime | None = None
    expected_timezone: str = ""
    expected_count: int
    returned_count: int | None = None
    is_short_count: bool = False
    payment_status: str
    status: str
    notes: str
    created_at: datetime
    updated_at: datetime
    linked_items: list[LaundryBatchItemResponse] = Field(default_factory=list)


class LaundryNextHotelResponse(BaseModel):
    archived_count: int
    carried_over_count: int
    batches: list[LaundryBatchResponse]


ShoppingBuyChannel = Literal["in_store", "online"]
ShoppingStatus = Literal["to_buy", "bought"]


class ShoppingItemCreate(BaseModel):
    trip_item_id: uuid.UUID | None = None
    title: str | None = Field(default=None, max_length=300)
    category: ItemCategory | None = None
    store: str | None = Field(default=None, max_length=64)
    buy_channel: ShoppingBuyChannel = "in_store"
    quantity: int = Field(default=1, ge=1, le=999)
    est_price: float | None = Field(default=None, ge=0, le=1000000)
    currency: str = Field(default="USD", max_length=8)
    spec_note: str = Field(default="", max_length=500)


class ShoppingItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    category: ItemCategory | None = None
    store: str | None = Field(default=None, min_length=1, max_length=64)
    buy_channel: ShoppingBuyChannel | None = None
    quantity: int | None = Field(default=None, ge=1, le=999)
    est_price: float | None = Field(default=None, ge=0, le=1000000)
    currency: str | None = Field(default=None, max_length=8)
    spec_note: str | None = Field(default=None, max_length=500)
    status: ShoppingStatus | None = None


class ShoppingItemResponse(BaseModel):
    id: uuid.UUID
    trip_id: uuid.UUID
    trip_item_id: uuid.UUID | None = None
    trip_item_status: str | None = None
    trip_item_original_order: int | None = None
    trip_item_preset_key: str | None = None
    title: str
    category: str
    store: str
    buy_channel: str
    quantity: int
    est_price: float | None = None
    currency: str
    spec_note: str
    status: str
    bought_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class ShoppingPackInTripRequest(BaseModel):
    add_to_trip: bool = False


class ShoppingPackAllBoughtResponse(BaseModel):
    packed_count: int
    trip: "TripDetailResponse"


class TripDetailResponse(TripSummaryResponse):
    items: list[ChecklistItemResponse]
    laundry_batches: list[LaundryBatchResponse] = Field(default_factory=list)
    shopping_items: list[ShoppingItemResponse] = Field(default_factory=list)


# --- Stats & Behavioral Pruning Analytics Schemas ---

class SkippedItemStat(BaseModel):
    text: str
    category: str
    skip_count: int


class PruningSuggestion(BaseModel):
    text: str
    category: str
    skip_count: int
    master_list_id: uuid.UUID | None = None
    master_list_title: str | None = None


class PruneFromMasterRequest(BaseModel):
    master_list_id: uuid.UUID
    item_text: str = Field(min_length=1, max_length=300)


class CategoryStat(BaseModel):
    category: str
    total: int
    packed: int
    skipped: int
    pending: int
    readiness_percent: int


class UserStatsResponse(BaseModel):
    total_trips: int
    total_master_lists: int
    active_trips: int
    archived_trips: int
    completed_trips: int
    average_readiness_percent: int
    total_items_packed: int
    total_items_skipped: int
    total_items_pending: int
    total_packing_actions: int
    top_skipped_items: list[SkippedItemStat]
    pruning_suggestions: list[PruningSuggestion]
    category_breakdown: list[CategoryStat]


# --- Private Owner Operations & Site-Wide Telemetry Schemas ---

class DailyActivityPoint(BaseModel):
    day: str  # YYYY-MM-DD
    actions: int


class ActivityTagStat(BaseModel):
    tag: str
    count: int


class UserUsageRow(BaseModel):
    id: uuid.UUID
    email: EmailStr
    display_name: str
    role: UserRole
    is_active: bool
    language: str
    dark_mode: bool
    master_lists_count: int
    trips_count: int
    items_count: int
    packing_actions_count: int
    created_at: datetime
    last_login_at: datetime | None = None


class SiteTelemetryResponse(BaseModel):
    app_env: str
    total_users: int
    enabled_users: int
    disabled_users: int
    active_users_24h: int
    active_users_7d: int
    active_users_30d: int
    total_master_lists: int
    total_trips: int
    active_trips: int
    archived_trips: int
    completed_trips: int
    total_checklist_items: int
    packed_items: int
    pending_items: int
    skipped_items: int
    total_packing_actions: int
    packing_actions_24h: int
    packing_actions_7d: int
    language_breakdown: dict[str, int]
    dark_mode_users: int
    template_popularity: list[ActivityTagStat]
    daily_activity_14d: list[DailyActivityPoint]
    users: list[UserUsageRow]


# --- Private Feedback & Admin Ops Feedback Inbox Schemas ---

FeedbackType = Literal["rating", "suggestion", "bug"]
FeedbackVisibility = Literal["private", "public_approved"]
FeedbackStatus = Literal["new", "reviewed", "planned", "done", "archived"]


class FeedbackCreate(BaseModel):
    type: FeedbackType = "rating"
    rating: int | None = Field(default=None, ge=1, le=5)
    message: str = Field(default="", max_length=2000)
    page_context: str = Field(default="", max_length=64)
    meta_json: dict = Field(default_factory=dict)
    allow_public: bool = False

    @model_validator(mode="after")
    def validate_feedback_content(self) -> "FeedbackCreate":
        msg = (self.message or "").strip()
        if self.type in ("suggestion", "bug") and not msg:
            raise ValueError("Message is required for suggestions and bug reports.")
        if self.type == "rating" and self.rating is None and not msg:
            raise ValueError("Please select a star rating or write a short message.")
        return self


class FeedbackMineResponse(BaseModel):
    id: uuid.UUID
    type: str
    rating: int | None = None
    message: str
    status: str
    allow_public: bool
    created_at: datetime


class OpsFeedbackItem(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID | None = None
    user_display_name: str
    user_email: str
    type: str
    rating: int | None = None
    message: str
    page_context: str
    meta_json: dict = Field(default_factory=dict)
    allow_public: bool
    visibility: str
    status: str
    admin_note: str
    created_at: datetime
    updated_at: datetime


class OpsFeedbackStats(BaseModel):
    total: int
    avg_rating: float | None = None
    rating_count: int
    recent_7d_avg_rating: float | None = None
    new_count: int
    new_bugs: int
    new_suggestions: int
    suggestions_count: int
    planned_count: int
    reviewed_count: int
    bugs_count: int
    opt_in_count: int
    approved_public_count: int
    pending_public_count: int


class OpsFeedbackListResponse(BaseModel):
    stats: OpsFeedbackStats
    items: list[OpsFeedbackItem]


class OpsFeedbackUpdate(BaseModel):
    status: FeedbackStatus | None = None
    visibility: FeedbackVisibility | None = None
    admin_note: str | None = Field(default=None, max_length=2000)


# --- No-Login Scoped Guest Share Links ---

ShareScopeType = Literal["checklist", "tobuy"]


class TripShareLinkCreate(BaseModel):
    scope_type: ShareScopeType = "checklist"
    traveler_filter: str | None = Field(default=None, max_length=60)
    store_filter: str | None = Field(default=None, max_length=80)
    bag_filter: BagType | None = None
    essential_only: bool = False
    label: str = Field(default="", max_length=160)
    lang: LanguageCode = "en"
    allow_edit: bool = True
    expires_in_days: int = Field(default=14, ge=1, le=90)


class TripShareLinkResponse(BaseModel):
    id: uuid.UUID
    token: str
    url_path: str
    scope_type: str
    traveler_filter: str | None = None
    store_filter: str | None = None
    bag_filter: str | None = None
    essential_only: bool = False
    label: str
    lang: str
    allow_edit: bool
    expires_at: datetime
    created_at: datetime
    last_accessed_at: datetime | None = None


class SharedTripPayloadResponse(BaseModel):
    trip_title: str
    destination: str
    start_date: date | None = None
    scope_type: str
    label: str
    lang: str
    allow_edit: bool
    expires_at: datetime
    travelers: list[dict] = Field(default_factory=list)
    bags: list[dict] = Field(default_factory=list)
    custom_categories: list[dict] = Field(default_factory=list)
    items: list[ChecklistItemResponse] = Field(default_factory=list)
    shopping_items: list[ShoppingItemResponse] = Field(default_factory=list)
    preset_translations: dict = Field(default_factory=dict)


class SharedItemPatchRequest(BaseModel):
    # Checklist fields
    status: Literal["pending", "packed", "skipped", "to_buy", "bought"] | None = None
    qty_packed: int | None = Field(default=None, ge=0, le=99)
    qty_required: int | None = Field(default=None, ge=1, le=99)
    note: str | None = Field(default=None, max_length=500)
    # To Buy fields
    quantity: int | None = Field(default=None, ge=1, le=99)
    spec_note: str | None = Field(default=None, max_length=500)


# --- Private Visual Wardrobe & Day-by-Day Outfit Planner Schemas ---

WardrobeCategory = Literal["top", "bottom", "dress", "shoes", "outerwear", "swimwear", "accessory"]


class WardrobeUploadUrlRequest(BaseModel):
    content_type: Literal["image/webp", "image/jpeg"] = "image/webp"
    main_size: int | None = Field(default=None, ge=1, le=563200)
    thumb_size: int | None = Field(default=None, ge=1, le=163840)


class WardrobeUploadUrlResponse(BaseModel):
    item_id: uuid.UUID
    image_key: str
    thumb_key: str
    image_upload_url: str
    thumb_upload_url: str
    content_type: str
    expires_in: int


class WardrobeItemCreate(BaseModel):
    id: uuid.UUID | None = None
    name: str = Field(min_length=1, max_length=200)
    category: WardrobeCategory = "top"
    tags: list[str] = Field(default_factory=list, max_length=12)
    traveler: str | None = Field(default=None, max_length=60)
    image_key: str | None = Field(default=None, max_length=320)
    thumb_key: str | None = Field(default=None, max_length=320)


class WardrobeItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    category: WardrobeCategory | None = None
    tags: list[str] | None = Field(default=None, max_length=12)
    traveler: str | None = Field(default=None, max_length=60)
    image_key: str | None = Field(default=None, max_length=320)
    thumb_key: str | None = Field(default=None, max_length=320)


class WardrobeItemResponse(BaseModel):
    id: uuid.UUID
    name: str
    category: str
    tags: list[str] = Field(default_factory=list)
    traveler: str | None = None
    image_url: str | None = None
    thumb_url: str | None = None
    outfit_count: int = 0
    created_at: datetime
    last_used_at: datetime | None = None


class WardrobeListResponse(BaseModel):
    items: list[WardrobeItemResponse]
    total_count: int
    max_items: int
    storage_backend: str


class WardrobeBulkDeleteRequest(BaseModel):
    ids: list[uuid.UUID] = Field(min_length=1, max_length=120)


class WardrobePackToTripRequest(BaseModel):
    wardrobe_item_ids: list[uuid.UUID] = Field(min_length=1, max_length=50)
    traveler: str | None = Field(default=None, max_length=60)


class TripOutfitCreate(BaseModel):
    day_index: int = Field(default=1, ge=1, le=60)
    occasion: str = Field(default="Morning", min_length=1, max_length=80)
    traveler: str | None = Field(default=None, max_length=60)
    notes: str = Field(default="", max_length=500)
    sort_order: int = Field(default=0, ge=0, le=500)
    wardrobe_item_ids: list[uuid.UUID] = Field(default_factory=list, max_length=30)


class TripOutfitUpdate(BaseModel):
    day_index: int | None = Field(default=None, ge=1, le=60)
    occasion: str | None = Field(default=None, min_length=1, max_length=80)
    traveler: str | None = Field(default=None, max_length=60)
    notes: str | None = Field(default=None, max_length=500)
    sort_order: int | None = Field(default=None, ge=0, le=500)


class TripOutfitItemsAssignRequest(BaseModel):
    wardrobe_item_ids: list[uuid.UUID] = Field(min_length=1, max_length=30)


class TripOutfitResponse(BaseModel):
    id: uuid.UUID
    trip_id: uuid.UUID
    day_index: int
    occasion: str
    traveler: str | None = None
    notes: str = ""
    sort_order: int = 0
    items: list[WardrobeItemResponse] = Field(default_factory=list)
    created_at: datetime


class TripOutfitRemoveItemResult(BaseModel):
    outfit: TripOutfitResponse
    remaining_outfit_uses: int
    checklist_item_id: uuid.UUID | None = None
    checklist_item_status: str | None = None
    auto_removed_from_packing: bool = False
