"""create initial tables

Revision ID: b0a1aef37012
Revises:
Create Date: 2021-06-19 23:12:50.303928

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "b0a1aef37012"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "comic",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("displayname", sa.Text, nullable=False),
        sa.Column("homepage_url", sa.Text),
        sa.Column("donations_url", sa.Text),
        sa.Column("last_scrape_ms", sa.BigInteger),
    )
    op.create_table(
        "page",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("index", sa.Integer, nullable=False),
        sa.Column("url", sa.Text),
        sa.Column("content_sha256", sa.String(64)),
        sa.Column("posted_ms", sa.BigInteger),
        sa.Column("scraped_ms", sa.BigInteger),
    )
    op.create_table(
        "user",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.Text, nullable=False),
        sa.Column("pw_bcrypt", sa.String(60), nullable=False),
        sa.Column("account_verified", sa.Boolean, nullable=False),
        sa.Column("sent_verification_email_ms", sa.BigInteger),
    )


def downgrade():
    op.drop_table("comic")
    op.drop_table("page")
    op.drop_table("user")
