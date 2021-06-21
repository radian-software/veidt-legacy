"""create initial tables

Revision ID: b0a1aef37012
Revises:
Create Date: 2021-06-19 23:12:50.303928

"""
from alembic import op
import sqlalchemy as sa

import enum


# revision identifiers, used by Alembic.
revision = "b0a1aef37012"
down_revision = None
branch_labels = None
depends_on = None


class PageContentType(enum.Enum):
    IMAGE = 1
    IFRAME = 2


def upgrade():
    op.create_table(
        "comic",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("slug", sa.Text, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("authors", sa.ARRAY(sa.Text), nullable=False),
        sa.Column("donation_urls", sa.ARRAY(sa.Text)),
        sa.Column("purchase_urls", sa.ARRAY(sa.Text)),
        sa.Column("completed", sa.Boolean, nullable=False),
        sa.Column("fetched", sa.Boolean, nullable=False),
        sa.Column("created_time_ms", sa.BigInteger, nullable=False),
        sa.Column("updated_time_ms", sa.BigInteger, nullable=False),
        sa.Column("pages_updated_time_ms", sa.BigInteger),
    )
    op.create_table(
        "page",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("comic_slug", sa.Text, nullable=False),
        sa.Column("page_num", sa.Integer, nullable=False),
        sa.Column("page_url", sa.Text, nullable=False),
        sa.Column("content_url", sa.Text, nullable=False),
        sa.Column("content_type", sa.Enum(PageContentType), nullable=False),
        sa.Column("posted_date_ms", sa.BigInteger),
        sa.Column("chapter_name", sa.Text),
        sa.Column("chapter_num", sa.Integer),
        sa.Column("created_time_ms", sa.BigInteger, nullable=False),
        sa.Column("updated_time_ms", sa.BigInteger, nullable=False),
    )
    op.create_table(
        "user",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.Text, nullable=False),
        sa.Column("pw_bcrypt", sa.String(60), nullable=False),
        sa.Column("created_time_ms", sa.BigInteger, nullable=False),
        sa.Column("updated_time_ms", sa.BigInteger, nullable=False),
        sa.Column("sent_verification_email_time_ms", sa.BigInteger),
        sa.Column("account_verified_time_ms", sa.BigInteger),
    )


def downgrade():
    op.drop_table("user")
    op.drop_table("page")
    op.drop_table("comic")
    op.drop_type("pagecontenttype")
