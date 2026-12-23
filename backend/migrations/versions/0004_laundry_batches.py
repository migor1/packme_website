"""Add laundry_batches and laundry_batch_items tables for Hotel & External Laundry Return Verification

Revision ID: 0004_laundry_batches
Revises: 0003_item_errand_tag
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_laundry_batches"
down_revision = "0003_item_errand_tag"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "laundry_batches",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("trip_id", sa.Uuid(as_uuid=True), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("hotel_label", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("source_type", sa.String(length=20), nullable=False, server_default="hotel"),
        sa.Column("vendor_name", sa.String(length=160), nullable=False, server_default=""),
        sa.Column("ticket_number", sa.String(length=60), nullable=False, server_default=""),
        sa.Column("expected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expected_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("returned_count", sa.Integer(), nullable=True),
        sa.Column("payment_status", sa.String(length=24), nullable=False, server_default="pay_on_pickup"),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="out"),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_laundry_batches_trip_id", "laundry_batches", ["trip_id"])
    op.create_index("ix_laundry_batches_user_id", "laundry_batches", ["user_id"])

    op.create_table(
        "laundry_batch_items",
        sa.Column(
            "batch_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("laundry_batches.id", ondelete="CASCADE"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "item_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("checklist_items.id", ondelete="CASCADE"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("qty_sent", sa.Integer(), nullable=False, server_default="1"),
    )


def downgrade() -> None:
    op.drop_table("laundry_batch_items")
    op.drop_index("ix_laundry_batches_user_id", table_name="laundry_batches")
    op.drop_index("ix_laundry_batches_trip_id", table_name="laundry_batches")
    op.drop_table("laundry_batches")
