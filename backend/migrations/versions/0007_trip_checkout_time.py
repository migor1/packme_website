"""Add hotel wall-clock checkout_date, checkout_time, and checkout_alert_mins to trips

Revision ID: 0007_trip_checkout_time
Revises: 0006_trip_timezone
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0007_trip_checkout_time"
down_revision = "0006_trip_timezone"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("trips", sa.Column("checkout_date", sa.String(length=10), nullable=True))
    op.add_column("trips", sa.Column("checkout_time", sa.String(length=5), nullable=True))
    op.add_column(
        "trips",
        sa.Column("checkout_alert_mins", sa.Integer(), nullable=True, server_default="60"),
    )


def downgrade() -> None:
    op.drop_column("trips", "checkout_alert_mins")
    op.drop_column("trips", "checkout_time")
    op.drop_column("trips", "checkout_date")
