"""add verification_email_token column

Revision ID: 1f8d89ce5265
Revises: f186f14187a5
Create Date: 2021-06-22 21:54:33.101257

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "1f8d89ce5265"
down_revision = "f186f14187a5"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("user", sa.Column("verification_email_token", sa.String(32)))


def downgrade():
    op.drop_column("user", "verification_email_token")
