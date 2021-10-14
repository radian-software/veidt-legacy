import enum

import pypika

from veidt import db


class PageContentType:
    IMAGE = "IMAGE"
    IFRAME = "IFRAME"


# id :: int
# slug :: str
# name :: str
# authors :: list(str)
# donation_urls :: list(str)?
# purchase_urls :: list(str)?
# fetched :: bool
# completed :: bool
# created_time_ms :: int
# updated_time_ms :: int
# pages_updated_time_ms :: int?
Comic = pypika.Table("comic")


# id :: int
# comic_slug :: str
# page_num :: int
# page_url :: str
# content_url :: str
# content_type :: enum(PageContentType)
# posted_date_ms :: int?
# chapter_name :: str?
# chapter_num :: int?
# created_time_ms :: int
# updated_time_ms :: int
# tainted :: bool
# s3_path :: str?
# page_title :: str?
# alt_text :: str?
# commentary :: str?
# transcript :: str?
# linked_page :: str?
Page = pypika.Table("page")


# id :: int
# email :: str
# pw_bcrypt :: str
# created_time_ms :: int
# updated_time_ms :: int
# sent_verification_email_time_ms :: int?
# verification_email_token :: str?
# account_verified_time_ms :: int?
User = pypika.Table("user")
