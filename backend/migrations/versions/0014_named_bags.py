"""Add optional named bags (trips.bags) and per-item bag_id

Revision ID: 0014_named_bags
Revises: 0013_trip_share_links
Create Date: 2026-12-28
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0014_named_bags"
down_revision = "0013_trip_share_links"
branch_labels = None
depends_on = None


def upgrade() -> None:
    json_type = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")
    op.add_column(
        "trips",
        sa.Column("bags", json_type, nullable=False, server_default=sa.text("'[]'")),
    )
    op.add_column(
        "checklist_items",
        sa.Column("bag_id", sa.String(length=40), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("checklist_items", "bag_id")
    op.drop_column("trips", "bags")
