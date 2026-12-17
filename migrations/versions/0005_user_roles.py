"""Add role-based account authorization.

Revision ID: 0005_user_roles
Revises: 0004_workout_plan_items
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0005_user_roles"
down_revision: Union[str, Sequence[str], None] = "0004_workout_plan_items"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch:
        batch.add_column(
            sa.Column(
                "role",
                sa.String(length=20),
                nullable=False,
                server_default="user",
            )
        )
        batch.create_index("ix_users_role", ["role"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("users") as batch:
        batch.drop_index("ix_users_role")
        batch.drop_column("role")
