"""remove deprecated content_sha256 column

Revision ID: 3273bce371c5
Revises: 1f8d89ce5265
Create Date: 2021-10-14 10:42:06.543372

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "3273bce371c5"
down_revision = "1f8d89ce5265"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column("page", "content_sha256")


def downgrade():
    op.add_column("page", sa.Column("content_sha256", sa.String(64)))
