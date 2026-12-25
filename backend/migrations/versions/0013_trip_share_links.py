"""Add trip_share_links table for scoped no-login guest check-off links

Revision ID: 0013_trip_share_links
Revises: 0012_family_packing_fields
Create Date: 2026-12-25
"""

from alembic import op
import sqlalchemy as sa

revision = "0013_trip_share_links"
down_revision = "0012_family_packing_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trip_share_links",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("token", sa.String(length=64), nullable=False),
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
        sa.Column("scope_type", sa.String(length=16), nullable=False, server_default="checklist"),
        sa.Column("traveler_filter", sa.String(length=60), nullable=True),
        sa.Column("store_filter", sa.String(length=80), nullable=True),
        sa.Column("bag_filter", sa.String(length=24), nullable=True),
        sa.Column("essential_only", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("label", sa.String(length=160), nullable=False, server_default=""),
        sa.Column("lang", sa.String(length=8), nullable=False, server_default="en"),
        sa.Column("allow_edit", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("is_revoked", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_accessed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_trip_share_links_token", "trip_share_links", ["token"], unique=True)
    op.create_index("ix_trip_share_links_trip_id", "trip_share_links", ["trip_id"])
    op.create_index("ix_trip_share_links_user_id", "trip_share_links", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_trip_share_links_user_id", table_name="trip_share_links")
    op.drop_index("ix_trip_share_links_trip_id", table_name="trip_share_links")
    op.drop_index("ix_trip_share_links_token", table_name="trip_share_links")
    op.drop_table("trip_share_links")
