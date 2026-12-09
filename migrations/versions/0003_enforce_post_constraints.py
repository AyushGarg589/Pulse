"""Enforce post content and status constraints.

Revision ID: 0003_enforce_post_constraints
Revises: 0002_add_post_views
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0003_enforce_post_constraints"
down_revision: Union[str, None] = "0002_add_post_views"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("posts") as batch_op:
        batch_op.alter_column(
            "content",
            existing_type=sa.Text(),
            nullable=False,
        )
        batch_op.create_check_constraint(
            "ck_posts_status",
            "status IN ('draft', 'published')",
        )


def downgrade() -> None:
    with op.batch_alter_table("posts") as batch_op:
        batch_op.drop_constraint("ck_posts_status", type_="check")
        batch_op.alter_column(
            "content",
            existing_type=sa.Text(),
            nullable=True,
        )
