from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.config import get_settings
from app.models import ChecklistItem, MasterList, MasterListItem, Trip, User
from app.presets import CLASSIC_43_ITEMS, CORE_BASE_ITEMS, compose_preset_items

# Private 43-item list seeded ONLY for the initial Admin owner's personal workspace.
PERSONAL_OWNER_43_ITEMS: list[dict] = [
    {
        "original_order": entry["original_order"],
        "preset_key": entry["preset_key"],
        "text": entry["text"]["he"],
        "category": entry["category"],
        "note": "",
    }
    for entry in CLASSIC_43_ITEMS
]


def seed_core_essentials_for_master_list(db: Session, master_list: MasterList) -> list[MasterListItem]:
    """Seed neutral Core Travel Essentials (for any user creating a new Master List)."""
    created: list[MasterListItem] = []
    for idx, entry in enumerate(CORE_BASE_ITEMS, start=1):
        item = MasterListItem(
            master_list_id=master_list.id,
            user_id=master_list.user_id,
            original_order=idx,
            preset_key=entry["preset_key"],
            text=entry["text"]["he"],
            category=entry["category"],
            note=entry["note"]["he"],
        )
        db.add(item)
        created.append(item)
    return created


def seed_default_items_for_master_list(db: Session, master_list: MasterList) -> list[MasterListItem]:
    return seed_core_essentials_for_master_list(db, master_list)


def seed_default_items_for_trip(db: Session, trip: Trip) -> list[ChecklistItem]:
    """Seed neutral Core Travel Essentials (used when a user creates a generic trip without a Master List)."""
    created: list[ChecklistItem] = []
    for idx, entry in enumerate(CORE_BASE_ITEMS, start=1):
        item = ChecklistItem(
            trip_id=trip.id,
            user_id=trip.user_id,
            original_order=idx,
            preset_key=entry["preset_key"],
            text=entry["text"]["he"],
            category=entry["category"],
            status="pending",
            note=entry["note"]["he"],
        )
        db.add(item)
        created.append(item)
    return created


def create_starter_workspace_for_user(
    db: Session, user: User, *, use_owner_personal_list: bool = False
) -> tuple[MasterList, Trip]:
    """Create a user's initial Personal Master List + linked starter Active Trip.

    - For the initial Admin owner (`use_owner_personal_list=True`), seeds their private 43-item list.
    - For all other users, seeds a clean, neutral All-Around Vacation starter list.
    """
    if use_owner_personal_list:
        master = MasterList(
            user_id=user.id,
            title="רשימת האריזה האישית שלי",
            description="רשימת המאסטר האישית שלך — ניתן לערוך ולהשתמש בה לכל טיול עתידי.",
            activity_tag="personal",
            profile_tags={"gender": "any", "age_group": "adult", "with_kids": False},
        )
        items_source = PERSONAL_OWNER_43_ITEMS
    else:
        master = MasterList(
            user_id=user.id,
            title="רשימת חופשה בסיסית",
            description="רשימת פתיחה כללית — ניתן לערוך או לשכפל תבניות נוספות מספריית התבניות.",
            activity_tag="general_vacation",
            profile_tags={"gender": "any", "age_group": "adult", "with_kids": False},
        )
        items_source = compose_preset_items(activity="general_vacation", lang="he")

    db.add(master)
    db.flush()

    for entry in items_source:
        db.add(
            MasterListItem(
                master_list_id=master.id,
                user_id=user.id,
                original_order=entry["original_order"],
                preset_key=entry["preset_key"],
                text=entry["text"],
                category=entry["category"],
                note=entry.get("note", ""),
            )
        )

    trip = Trip(
        user_id=user.id,
        source_master_list_id=master.id,
        title="החופשה הבאה שלי",
        destination="",
        status="active",
    )
    db.add(trip)
    db.flush()

    for entry in items_source:
        db.add(
            ChecklistItem(
                trip_id=trip.id,
                user_id=user.id,
                original_order=entry["original_order"],
                preset_key=entry["preset_key"],
                text=entry["text"],
                category=entry["category"],
                status="pending",
                note=entry.get("note", ""),
            )
        )

    return master, trip


def bootstrap_admin_user(db: Session) -> User | None:
    """Create initial Admin account with their private 43-item Master List & starter trip."""
    settings = get_settings()
    user_count = db.scalar(select(func.count()).select_from(User))
    if user_count and user_count > 0:
        return None

    admin = User(
        email=settings.admin_email.strip().lower(),
        password_hash=hash_password(settings.admin_password),
        display_name=settings.admin_display_name.strip() or "Admin",
        role="admin",
        is_active=True,
        preferences={
            "dark_mode": False,
            "sound_enabled": True,
            "current_view": "categorized",
            "language": "he",
        },
    )
    db.add(admin)
    db.flush()
    create_starter_workspace_for_user(db, admin, use_owner_personal_list=True)
    db.commit()
    db.refresh(admin)
    return admin
