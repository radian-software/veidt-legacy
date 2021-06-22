"""store S3 extension in database

Revision ID: 83d6497dff90
Revises: 39824980f0a6
Create Date: 2021-06-21 20:14:08.066516

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "83d6497dff90"
down_revision = "39824980f0a6"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("page", sa.Column("s3_path", sa.Text))


def downgrade():
    op.drop_column("page", "s3_path")
