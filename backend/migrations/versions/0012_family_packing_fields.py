"""Add family packing fields (travelers, qty_required, qty_packed, bag_type, is_essential, next_time_note)

Revision ID: 0012_family_packing_fields
Revises: 0011_return_only_items
Create Date: 2026-12-25
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0012_family_packing_fields"
down_revision = "0011_return_only_items"
branch_labels = None
depends_on = None


def upgrade() -> None:
    json_type = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")

    # Trip: family travelers roster + post-trip "Next time..." note
    op.add_column(
        "trips",
        sa.Column("travelers", json_type, nullable=False, server_default=sa.text("'[]'")),
    )
    op.add_column(
        "trips",
        sa.Column("next_time_note", sa.Text(), nullable=False, server_default=""),
    )

    # MasterList: reusable "Next time..." household memory note
    op.add_column(
        "master_lists",
        sa.Column("next_time_note", sa.Text(), nullable=False, server_default=""),
    )

    # ChecklistItem: per-person traveler tag, smart quantities + partial packing, bag/timing tag, essentials flag
    op.add_column(
        "checklist_items",
        sa.Column("traveler", sa.String(length=60), nullable=True),
    )
    op.add_column(
        "checklist_items",
        sa.Column("qty_required", sa.Integer(), nullable=False, server_default="1"),
    )
    op.add_column(
        "checklist_items",
        sa.Column("qty_packed", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "checklist_items",
        sa.Column("bag_type", sa.String(length=24), nullable=True),
    )
    op.add_column(
        "checklist_items",
        sa.Column("is_essential", sa.Boolean(), nullable=False, server_default=sa.false()),
    )

    # Backfill qty_packed = 1 for already-packed rows so counts stay consistent
    op.execute("UPDATE checklist_items SET qty_packed = qty_required WHERE status = 'packed'")


def downgrade() -> None:
    op.drop_column("checklist_items", "is_essential")
    op.drop_column("checklist_items", "bag_type")
    op.drop_column("checklist_items", "qty_packed")
    op.drop_column("checklist_items", "qty_required")
    op.drop_column("checklist_items", "traveler")
    op.drop_column("master_lists", "next_time_note")
    op.drop_column("trips", "next_time_note")
    op.drop_column("trips", "travelers")
