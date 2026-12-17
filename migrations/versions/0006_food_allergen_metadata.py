"""Add complete allergen metadata for catalog-based meal suggestions.

Revision ID: 0006_food_allergen_metadata
Revises: 0005_user_roles
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0006_food_allergen_metadata"
down_revision: Union[str, Sequence[str], None] = "0005_user_roles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("foods") as batch:
        batch.add_column(
            sa.Column("contains_eggs", sa.Boolean(), server_default=sa.false(), nullable=False)
        )
        batch.add_column(
            sa.Column("contains_soy", sa.Boolean(), server_default=sa.false(), nullable=False)
        )
        batch.add_column(
            sa.Column("contains_shellfish", sa.Boolean(), server_default=sa.false(), nullable=False)
        )
        batch.add_column(
            sa.Column("contains_fish", sa.Boolean(), server_default=sa.false(), nullable=False)
        )
        batch.add_column(
            sa.Column(
                "allergen_data_complete",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            )
        )


def downgrade() -> None:
    with op.batch_alter_table("foods") as batch:
        batch.drop_column("allergen_data_complete")
        batch.drop_column("contains_fish")
        batch.drop_column("contains_shellfish")
        batch.drop_column("contains_soy")
        batch.drop_column("contains_eggs")
