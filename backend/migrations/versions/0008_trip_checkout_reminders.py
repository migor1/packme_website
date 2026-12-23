"""Add independent checkout_remind_60m and checkout_remind_15m booleans to trips

Revision ID: 0008_trip_checkout_reminders
Revises: 0007_trip_checkout_time
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0008_trip_checkout_reminders"
down_revision = "0007_trip_checkout_time"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "trips",
        sa.Column("checkout_remind_60m", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.add_column(
        "trips",
        sa.Column("checkout_remind_15m", sa.Boolean(), nullable=False, server_default=sa.true()),
    )


def downgrade() -> None:
    op.drop_column("trips", "checkout_remind_15m")
    op.drop_column("trips", "checkout_remind_60m")
