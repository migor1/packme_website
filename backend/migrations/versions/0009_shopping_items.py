"""Add shopping_items table for dedicated To Buy errand workflow

Revision ID: 0009_shopping_items
Revises: 0008_trip_checkout_reminders
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0009_shopping_items"
down_revision = "0008_trip_checkout_reminders"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "shopping_items",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "trip_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("trips.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "trip_item_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("checklist_items.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False, server_default="flight"),
        sa.Column("store", sa.String(length=64), nullable=False, server_default="General"),
        sa.Column("buy_channel", sa.String(length=16), nullable=False, server_default="in_store"),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("est_price", sa.Float(), nullable=True),
        sa.Column("currency", sa.String(length=8), nullable=False, server_default="USD"),
        sa.Column("spec_note", sa.Text(), nullable=False, server_default=""),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="to_buy"),
        sa.Column("bought_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_shopping_items_trip_id", "shopping_items", ["trip_id"])
    op.create_index("ix_shopping_items_user_id", "shopping_items", ["user_id"])
    op.create_index("ix_shopping_items_trip_item_id", "shopping_items", ["trip_item_id"])
    op.create_index("ix_shopping_items_trip_status", "shopping_items", ["trip_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_shopping_items_trip_status", table_name="shopping_items")
    op.drop_index("ix_shopping_items_trip_item_id", table_name="shopping_items")
    op.drop_index("ix_shopping_items_user_id", table_name="shopping_items")
    op.drop_index("ix_shopping_items_trip_id", table_name="shopping_items")
    op.drop_table("shopping_items")
