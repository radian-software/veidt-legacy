import enum

from veidt.app import db


class PageContentType(enum.Enum):
    IMAGE = 1
    IFRAME = 2


class Comic(db.Model):

    __tablename__ = "comic"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.Text, nullable=False)
    name = db.Column(db.Text, nullable=False)
    authors = db.Column(db.ARRAY(db.Text), nullable=False)
    donation_urls = db.Column(db.ARRAY(db.Text))
    purchase_urls = db.Column(db.ARRAY(db.Text))
    fetched = db.Column(db.Boolean, nullable=False)
    completed = db.Column(db.Boolean, nullable=False)
    created_time_ms = db.Column(db.BigInteger, nullable=False)
    updated_time_ms = db.Column(db.BigInteger, nullable=False)
    pages_updated_time_ms = db.Column(db.BigInteger)


class Page(db.Model):

    __tablename__ = "page"

    id = db.Column(db.Integer, primary_key=True)
    comic_slug = db.Column(db.Text, nullable=False)
    page_num = db.Column(db.Integer, nullable=False)
    page_url = db.Column(db.Text, nullable=False)
    content_url = db.Column(db.Text, nullable=False)
    content_type = db.Column(db.Enum(PageContentType), nullable=False)
    posted_date_ms = db.Column(db.BigInteger)
    chapter_name = db.Column(db.Text)
    chapter_num = db.Column(db.Integer)
    created_time_ms = db.Column(db.BigInteger, nullable=False)
    updated_time_ms = db.Column(db.BigInteger, nullable=False)
    tainted = db.Column(db.Boolean, nullable=False)
    content_sha256 = db.Column(db.String(64))  # DEPRECATED
    s3_path = db.Column(db.Text)
    page_title = db.Column(db.Text)
    alt_text = db.Column(db.Text)
    commentary = db.Column(db.Text)
    transcript = db.Column(db.Text)
    linked_page = db.Column(db.Text)


class User(db.Model):

    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.Text, nullable=False)
    pw_bcrypt = db.Column(db.String(60), nullable=False)
    created_time_ms = db.Column(db.BigInteger, nullable=False)
    updated_time_ms = db.Column(db.BigInteger, nullable=False)
    sent_verification_email_time_ms = db.Column(db.BigInteger)
    verification_email_token = db.Column(db.String(32))
    account_verified_time_ms = db.Column(db.BigInteger)
