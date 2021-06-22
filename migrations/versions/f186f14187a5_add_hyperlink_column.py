"""add hyperlink column

Revision ID: f186f14187a5
Revises: 83d6497dff90
Create Date: 2021-06-21 20:37:22.710869

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "f186f14187a5"
down_revision = "83d6497dff90"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("page", sa.Column("linked_page", sa.Text))


def downgrade():
    op.drop_column("page", "linked_page")
