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


STARTER_WORKSPACE_STRINGS: dict[str, dict[str, str]] = {
    "he": {
        "master_title": "רשימת חופשה בסיסית",
        "master_desc": "רשימת פתיחה כללית — ניתן לערוך או לשכפל תבניות נוספות מספריית התבניות.",
        "trip_title": "החופשה הבאה שלי",
    },
    "en": {
        "master_title": "All-Around Vacation Starter",
        "master_desc": "General starter packing list — customize freely or clone more templates anytime.",
        "trip_title": "My Next Vacation",
    },
    "ru": {
        "master_title": "Базовый список для отпуска",
        "master_desc": "Универсальный стартовый шаблон — редактируйте или клонируйте другие шаблоны.",
        "trip_title": "Мой следующий отпуск",
    },
    "fr": {
        "master_title": "Liste vacances polyvalente",
        "master_desc": "Modèle de départ équilibré — personnalisez-le ou clonez d’autres listes.",
        "trip_title": "Mes prochaines vacances",
    },
    "es": {
        "master_title": "Lista base de vacaciones",
        "master_desc": "Plantilla general de inicio — personalízala o clona más plantillas.",
        "trip_title": "Mis próximas vacaciones",
    },
}


def create_starter_workspace_for_user(
    db: Session,
    user: User,
    *,
    use_owner_personal_list: bool = False,
    lang: str = "he",
) -> tuple[MasterList, Trip]:
    """Create a user's initial Personal Master List + linked starter Active Trip.

    - For the initial Admin owner (`use_owner_personal_list=True`), seeds their private 43-item list.
    - For all other users, seeds a clean, neutral All-Around Vacation starter list in their chosen language.
    """
    safe_lang = lang if lang in STARTER_WORKSPACE_STRINGS else "he"
    pack = STARTER_WORKSPACE_STRINGS[safe_lang]

    if use_owner_personal_list:
        master = MasterList(
            user_id=user.id,
            title="רשימת האריזה האישית שלי",
            description="רשימת המאסטר האישית שלך — ניתן לערוך ולהשתמש בה לכל טיול עתידי.",
            activity_tag="personal",
            profile_tags={"gender": "any", "age_group": "adult", "with_kids": False},
        )
        items_source = PERSONAL_OWNER_43_ITEMS
        trip_title = "החופשה הבאה שלי"
    else:
        master = MasterList(
            user_id=user.id,
            title=pack["master_title"],
            description=pack["master_desc"],
            activity_tag="general_vacation",
            profile_tags={"gender": "any", "age_group": "adult", "with_kids": False},
        )
        items_source = compose_preset_items(activity="general_vacation", lang=safe_lang)
        trip_title = pack["trip_title"]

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
        title=trip_title,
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
    target_email = settings.admin_email.strip().lower()
    user_count = db.scalar(select(func.count()).select_from(User))
    if user_count and user_count > 0:
        # Seamless brand migration: upgrade legacy default admin emails -> admin@donepacking.app
        if target_email == "admin@donepacking.app":
            existing_target = db.scalar(select(User).where(User.email == target_email))
            if not existing_target:
                legacy_admin = db.scalar(
                    select(User).where(
                        User.email.in_(("admin@setandzip.dev", "admin@packme.dev")),
                        User.role == "admin",
                    )
                )
                if legacy_admin:
                    legacy_admin.email = target_email
                    db.commit()
                    db.refresh(legacy_admin)
                    return legacy_admin
        return None

    admin = User(
        email=target_email,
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
