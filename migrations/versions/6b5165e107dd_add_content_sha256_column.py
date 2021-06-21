"""add content_sha256 column

Revision ID: 6b5165e107dd
Revises: 0b3c8a13458a
Create Date: 2021-06-21 02:14:59.703558

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "6b5165e107dd"
down_revision = "0b3c8a13458a"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("page", sa.Column("content_sha256", sa.String(64)))


def downgrade():
    op.drop_column("page", "content_sha256")
