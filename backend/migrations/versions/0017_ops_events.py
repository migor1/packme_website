"""Add lightweight privacy-safe ops_events table and analytics indexes.

Revision ID: 0017_ops_events
Revises: 0016_wardrobe_and_outfits
Create Date: 2026-12-30
"""
from alembic import op
import sqlalchemy as sa


revision = "0017_ops_events"
down_revision = "0016_wardrobe_and_outfits"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ops_events",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("event_name", sa.String(length=48), nullable=False),
        sa.Column("session_hash", sa.String(length=32), nullable=False, server_default=""),
        sa.Column("is_admin_or_test", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("props", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ops_events_name_created", "ops_events", ["event_name", "created_at"])
    op.create_index("ix_ops_events_created_at", "ops_events", ["created_at"])
    op.create_index("ix_trips_created_at", "trips", ["created_at"])
    op.create_index("ix_trip_share_links_created_at", "trip_share_links", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_trip_share_links_created_at", table_name="trip_share_links")
    op.drop_index("ix_trips_created_at", table_name="trips")
    op.drop_index("ix_ops_events_created_at", table_name="ops_events")
    op.drop_index("ix_ops_events_name_created", table_name="ops_events")
    op.drop_table("ops_events")
