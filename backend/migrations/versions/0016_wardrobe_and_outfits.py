"""Add private wardrobe_items, trip_outfits, trip_outfit_items, and checklist_items.wardrobe_item_id

Revision ID: 0016_wardrobe_and_outfits
Revises: 0015_token_ver_events
Create Date: 2026-12-30
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0016_wardrobe_and_outfits"
down_revision = "0015_token_ver_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")

    op.create_table(
        "wardrobe_items",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False, server_default="top"),
        sa.Column("tags", json_type, nullable=False, server_default="[]"),
        sa.Column("traveler", sa.String(length=60), nullable=True),
        sa.Column("image_key", sa.String(length=320), nullable=True),
        sa.Column("thumb_key", sa.String(length=320), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_wardrobe_items_user_id", "wardrobe_items", ["user_id"])
    op.create_index("ix_wardrobe_items_user_category", "wardrobe_items", ["user_id", "category"])
    op.create_index("ix_wardrobe_items_user_last_used", "wardrobe_items", ["user_id", "last_used_at"])

    op.create_table(
        "trip_outfits",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("trip_id", sa.Uuid(as_uuid=True), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("day_index", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("occasion", sa.String(length=80), nullable=False, server_default="Morning"),
        sa.Column("traveler", sa.String(length=60), nullable=True),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_trip_outfits_trip_id", "trip_outfits", ["trip_id"])
    op.create_index("ix_trip_outfits_user_id", "trip_outfits", ["user_id"])
    op.create_index("ix_trip_outfits_trip_day", "trip_outfits", ["trip_id", "day_index", "sort_order"])

    op.create_table(
        "trip_outfit_items",
        sa.Column("outfit_id", sa.Uuid(as_uuid=True), sa.ForeignKey("trip_outfits.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("wardrobe_item_id", sa.Uuid(as_uuid=True), sa.ForeignKey("wardrobe_items.id", ondelete="CASCADE"), primary_key=True),
    )

    op.add_column(
        "checklist_items",
        sa.Column("wardrobe_item_id", sa.Uuid(as_uuid=True), nullable=True),
    )
    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        op.create_foreign_key(
            "fk_checklist_items_wardrobe_item_id",
            "checklist_items",
            "wardrobe_items",
            ["wardrobe_item_id"],
            ["id"],
            ondelete="SET NULL",
        )
    op.create_index("ix_checklist_items_wardrobe_item_id", "checklist_items", ["wardrobe_item_id"])
    op.create_index(
        "ix_unique_trip_wardrobe_item",
        "checklist_items",
        ["trip_id", "wardrobe_item_id"],
        unique=True,
        sqlite_where=sa.text("wardrobe_item_id IS NOT NULL"),
        postgresql_where=sa.text("wardrobe_item_id IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("ix_unique_trip_wardrobe_item", table_name="checklist_items")
    op.drop_index("ix_checklist_items_wardrobe_item_id", table_name="checklist_items")
    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        op.drop_constraint("fk_checklist_items_wardrobe_item_id", "checklist_items", type_="foreignkey")
    op.drop_column("checklist_items", "wardrobe_item_id")
    op.drop_table("trip_outfit_items")
    op.drop_table("trip_outfits")
    op.drop_table("wardrobe_items")
