"""Record that an announcement was once pinned, even after it is recalled."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table(
        "announcements",
        table_args=(
            sa.CheckConstraint("is_top IN (0, 1)"),
            sa.CheckConstraint("was_top IN (0, 1)"),
            sa.CheckConstraint("already_read IN (0, 1)"),
        ),
    ) as batch_op:
        batch_op.add_column(
            sa.Column("was_top", sa.Integer(), server_default=sa.text("0"), nullable=False)
        )
    # Backfill rows whose last stored state was pinned (is_top = 1).
    # Announcements that were unpinned before recall prior to migration 0004
    # have no pin history in SQLite and cannot be retroactively marked
    # (see docs/adr/0001-announcement-was-top-sticky-flag.md).
    op.execute("UPDATE announcements SET was_top = 1 WHERE is_top = 1")


def downgrade() -> None:
    with op.batch_alter_table(
        "announcements",
        table_args=(
            sa.CheckConstraint("is_top IN (0, 1)"),
            sa.CheckConstraint("already_read IN (0, 1)"),
        ),
    ) as batch_op:
        batch_op.drop_column("was_top")
