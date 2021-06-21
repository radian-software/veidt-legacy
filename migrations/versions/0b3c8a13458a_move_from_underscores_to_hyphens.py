"""move from underscores to hyphens

Revision ID: 0b3c8a13458a
Revises: fa0930f9ad9a
Create Date: 2021-06-21 00:01:58.087717

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0b3c8a13458a"
down_revision = "fa0930f9ad9a"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("UPDATE comic SET slug = replace(slug, '_', '-')")
    op.execute("UPDATE page SET comic_slug = replace(comic_slug, '_', '-')")


def downgrade():
    op.execute("UPDATE comic SET slug = replace(slug, '-', '_')")
    op.execute("UPDATE page SET comic_slug = replace(comic_slug, '-', '_')")
