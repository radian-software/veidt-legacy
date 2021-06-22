"""add missing page columns

Revision ID: 39824980f0a6
Revises: 6b5165e107dd
Create Date: 2021-06-21 20:04:09.902485

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "39824980f0a6"
down_revision = "6b5165e107dd"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("page", sa.Column("page_title", sa.Text))
    op.add_column("page", sa.Column("alt_text", sa.Text))
    op.add_column("page", sa.Column("commentary", sa.Text))
    op.add_column("page", sa.Column("transcript", sa.Text))


def downgrade():
    op.drop_column("page_title")
    op.drop_column("alt_text")
    op.drop_column("commentary")
    op.drop_column("transcript")
