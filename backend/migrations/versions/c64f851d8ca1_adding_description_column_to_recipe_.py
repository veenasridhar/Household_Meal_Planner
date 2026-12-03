"""adding description column to recipe ingredient table

Revision ID: c64f851d8ca1
Revises: af6b0e9fc486
Create Date: 2026-12-01 16:11:35.679088

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c64f851d8ca1'
down_revision: Union[str, Sequence[str], None] = 'af6b0e9fc486'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('recipeingredient',sa.Column('description',sa.Text))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('recipeingredient',sa.Column('description',sa.Text))
