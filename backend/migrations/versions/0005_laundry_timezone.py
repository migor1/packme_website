"""Add expected_timezone IANA column to laundry_batches

Revision ID: 0005_laundry_timezone
Revises: 0004_laundry_batches
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0005_laundry_timezone"
down_revision = "0004_laundry_batches"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "laundry_batches",
        sa.Column("expected_timezone", sa.String(length=64), nullable=False, server_default=""),
    )


def downgrade() -> None:
    op.drop_column("laundry_batches", "expected_timezone")
