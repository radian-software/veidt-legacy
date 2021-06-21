"""allow tainting pages

Revision ID: fa0930f9ad9a
Revises: b0a1aef37012
Create Date: 2021-06-20 23:26:40.530848

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "fa0930f9ad9a"
down_revision = "b0a1aef37012"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("page", sa.Column("tainted", sa.Boolean))
    op.execute("UPDATE page SET tainted = false")
    op.alter_column("page", "tainted", nullable=False)


def downgrade():
    op.drop_column("page", "tainted")
