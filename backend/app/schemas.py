from datetime import date, datetime
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field

ItemStatus = Literal["pending", "packed", "skipped"]
ItemCategory = Literal["clothing", "electronics", "toiletries", "flight"]
TripStatus = Literal["active", "archived"]
UserRole = Literal["admin", "user"]
LanguageCode = Literal["he", "ru", "en"]
ActivityId = Literal["general_vacation", "ski", "beach", "city_break", "business", "hiking"]
GenderId = Literal["any", "male", "female"]
AgeGroupId = Literal["adult", "young", "senior"]


# --- Auth & User Schemas ---

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=120)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=8, max_length=128)


class UserPreferencesUpdate(BaseModel):
    dark_mode: bool | None = None
    sound_enabled: bool | None = None
    current_view: Literal["categorized", "original"] | None = None
    language: LanguageCode | None = None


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


# --- Composable Pre-Defined Presets Schemas ---

class PresetComposeRequest(BaseModel):
    activity: ActivityId = "ski"
    gender: GenderId = "any"
    age_group: AgeGroupId = "adult"
    with_kids: bool = False
    include_core: bool | None = None
    lang: LanguageCode = "he"


class PresetPreviewItem(BaseModel):
    preset_key: str
    original_order: int | None = None
    category: str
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
    trip_start_date: date | None = None
    trip_end_date: date | None = None


class MasterListUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=500)


class MasterListSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    activity_tag: str
    profile_tags: dict
    item_count: int
    created_at: datetime
    updated_at: datetime


class MasterListDetailResponse(MasterListSummaryResponse):
    items: list[MasterListItemResponse]


class CreateTripFromMasterRequest(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    destination: str = Field(default="", max_length=160)
    start_date: date | None = None
    end_date: date | None = None


# --- Active Trip & Checklist Item Schemas ---

class ChecklistItemCreate(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    category: ItemCategory = "flight"
    note: str = Field(default="", max_length=500)
    sync_to_master: bool = False


class ChecklistItemUpdate(BaseModel):
    text: str | None = Field(default=None, min_length=1, max_length=300)
    category: ItemCategory | None = None
    status: ItemStatus | None = None
    note: str | None = Field(default=None, max_length=500)


class ChecklistItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trip_id: uuid.UUID
    original_order: int | None
    preset_key: str | None = None
    text: str
    category: str
    status: str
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
    start_date: date | None = None
    end_date: date | None = None
    seed_defaults: bool = True
    clone_from_trip_id: uuid.UUID | None = None
    source_master_list_id: uuid.UUID | None = None


class TripUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    destination: str | None = Field(default=None, max_length=160)
    start_date: date | None = None
    end_date: date | None = None
    status: TripStatus | None = None


class TripResetRequest(BaseModel):
    mode: Literal["full", "unpack_only", "check_all_active", "restore_defaults"]


class TripSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    source_master_list_id: uuid.UUID | None = None
    source_master_list_title: str | None = None
    title: str
    destination: str
    start_date: date | None
    end_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
    progress: TripProgressSummary


class TripDetailResponse(TripSummaryResponse):
    items: list[ChecklistItemResponse]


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
