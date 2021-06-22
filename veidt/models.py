import enum

import sqlalchemy as sa
from sqlalchemy import orm


Base = orm.registry().generate_base()


class PageContentType(enum.Enum):
    IMAGE = 1
    IFRAME = 2


class SubscriptionPlan(enum.Enum):
    MONTHLY_STANDARD = 1


class Comic(Base):

    __tablename__ = "comic"

    id = sa.Column(sa.Integer, primary_key=True)
    slug = sa.Column(sa.Text, nullable=False)
    name = sa.Column(sa.Text, nullable=False)
    authors = sa.Column(sa.ARRAY(sa.Text), nullable=False)
    donation_urls = sa.Column(sa.ARRAY(sa.Text))
    purchase_urls = sa.Column(sa.ARRAY(sa.Text))
    fetched = sa.Column(sa.Boolean, nullable=False)
    completed = sa.Column(sa.Boolean, nullable=False)
    created_time_ms = sa.Column(sa.BigInteger, nullable=False)
    updated_time_ms = sa.Column(sa.BigInteger, nullable=False)
    pages_updated_time_ms = sa.Column(sa.BigInteger)


class Page(Base):

    __tablename__ = "page"

    id = sa.Column(sa.Integer, primary_key=True)
    comic_slug = sa.Column(sa.Text, nullable=False)
    page_num = sa.Column(sa.Integer, nullable=False)
    page_url = sa.Column(sa.Text, nullable=False)
    content_url = sa.Column(sa.Text, nullable=False)
    content_type = sa.Column(sa.Enum(PageContentType), nullable=False)
    posted_date_ms = sa.Column(sa.BigInteger)
    chapter_name = sa.Column(sa.Text)
    chapter_num = sa.Column(sa.Integer)
    created_time_ms = sa.Column(sa.BigInteger, nullable=False)
    updated_time_ms = sa.Column(sa.BigInteger, nullable=False)
    tainted = sa.Column(sa.Boolean, nullable=False)
    content_sha256 = sa.Column(sa.String(64))  # DEPRECATED
    s3_path = sa.Column(sa.Text)
    page_title = sa.Column(sa.Text)
    alt_text = sa.Column(sa.Text)
    commentary = sa.Column(sa.Text)
    transcript = sa.Column(sa.Text)
    linked_page = sa.Column(sa.Text)


class User(Base):

    __tablename__ = "user"

    id = sa.Column(sa.Integer, primary_key=True)
    email = sa.Column(sa.Text, nullable=False)
    pw_bcrypt = sa.Column(sa.String(60), nullable=False)
    created_time_ms = sa.Column(sa.BigInteger, nullable=False)
    updated_time_ms = sa.Column(sa.BigInteger, nullable=False)
    sent_verification_email_time_ms = sa.Column(sa.BigInteger)
    account_verified_time_ms = sa.Column(sa.BigInteger)
    # subscription_expires_time_ms = sa.Column(sa.BigInteger)


class Payment(Base):

    __tablename__ = "payment"

    id = sa.Column(sa.Integer, primary_key=True)
    charged_ms = sa.Column(sa.BigInteger, nullable=False)
