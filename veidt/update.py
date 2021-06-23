import datetime
import hashlib
import io
import logging
import mimetypes
import os

import boto3
import boto3.session
import magic
import requests
import sqlalchemy as sa

from veidt import Session
from veidt.models import Comic, Page, PageContentType
import veidt.scraper


class Updater:
    def __init__(self):
        self.existing_s3_objects = None

    def update_comic(self, comic_slug):
        with Session() as session:
            scraper = veidt.scraper.Scraper(comic_slug)
            now_ms = int(datetime.datetime.now().timestamp() * 1000)
            logging.info(f"Updating comic metadata for {comic_slug}")
            comic = session.query(Comic).filter_by(slug=comic_slug).first()
            if not comic:
                comic = Comic(
                    slug=comic_slug,
                    fetched=False,
                    created_time_ms=now_ms,
                )
                session.add(comic)
            comic.name = scraper.comic_name
            comic.authors = scraper.comic_authors
            comic.donation_urls = scraper.donation_urls
            comic.purchase_urls = scraper.purchase_urls
            comic.completed = scraper.completed
            comic.updated_time_ms = now_ms
            session.commit()
            if comic.fetched and scraper.completed:
                logging.info(
                    f"Not checking for updates on {comic_slug} as it is completed and fetched"
                )
                return
            logging.info(f"Checking for updates on {comic_slug}")
            if last_page := (
                session.query(Page)
                .filter_by(comic_slug=comic_slug, tainted=False)
                .order_by(Page.page_num.desc())
                .first()
            ):
                page_url = last_page.page_url
                page_num = last_page.page_num
                chapter_name = last_page.chapter_name
                chapter_num = last_page.chapter_num
            else:
                page_url = scraper.first_page_url
                page_num = 1
                chapter_name = None
                chapter_num = None
            session.commit()
            shared = None
            while True:
                scraped_page = scraper.ScrapedPage(page_url, page_num)
                logging.info(f"Scraping page {comic_slug}:{page_num} from {page_url}")
                kwargs = {}
                if shared:
                    kwargs["shared"] = shared
                shared = scraped_page.fetch(**kwargs)
                if scraper.avoid_hotlinking and (url := scraped_page.get_content_url()):
                    url = requests.compat.urljoin(page_url, url)
                    logging.info(f"Downloading content from {url}")
                    resp = requests.get(url)
                    resp.raise_for_status()
                    content = resp.content
                    sha256 = hashlib.sha256(content).hexdigest()
                    ext = mimetypes.guess_extension(
                        magic.from_buffer(content, mime=True)
                    )
                    assert ext
                    s3_bucket = os.environ["S3_BUCKET"]
                    s3_path = f"objects/{sha256}{ext}"
                    if self.existing_s3_objects is None:
                        logging.info(
                            f"Listing objects already uploaded to s3://{s3_bucket}/objects/"
                        )
                        self.existing_s3_objects = set(
                            obj.key
                            for obj in boto3.resource("s3")
                            .Bucket(s3_bucket)
                            .objects.filter(Prefix="objects/")
                        )
                    if s3_path in self.existing_s3_objects:
                        logging.info(
                            f"Skipping content upload to s3://{s3_bucket}/{s3_path} as it already exists"
                        )
                    else:
                        logging.info(f"Uploading content to s3://{s3_bucket}/{s3_path}")
                        boto3.client("s3").upload_fileobj(
                            io.BytesIO(content),
                            s3_bucket,
                            s3_path,
                        )
                        self.existing_s3_objects.add(s3_path)
                now_ms = int(datetime.datetime.now().timestamp() * 1000)
                page = (
                    session.query(Page)
                    .filter_by(comic_slug=comic_slug, page_num=page_num)
                    .first()
                )
                if not page or page.tainted:
                    if page and page.tainted:
                        session.delete(page)
                    page = Page(
                        comic_slug=comic_slug,
                        page_num=page_num,
                        created_time_ms=now_ms,
                    )
                    session.add(page)
                page.page_url = page_url
                if url := scraped_page.get_content_url():
                    if scraper.avoid_hotlinking:
                        region = boto3.session.Session().region_name
                        page.content_url = (
                            f"https://{s3_bucket}.s3.{region}.amazonaws.com/{s3_path}"
                        )
                        page.s3_path = s3_path
                    else:
                        page.content_url = requests.compat.urljoin(page_url, url)
                    page.content_type = PageContentType.IMAGE
                elif url := scraped_page.get_iframe_url():
                    page.content_url = requests.compat.urljoin(page_url, url)
                    page.content_type = PageContentType.IFRAME
                else:
                    raise ValueError(
                        "one of get_content_url or get_iframe_url must be implemented"
                    )
                if date := scraped_page.get_posted_date():
                    page.posted_date_ms = int(date.timestamp() * 1000)
                else:
                    page.posted_date_ms = None
                if chapter := scraped_page.get_chapter():
                    if chapter != chapter_name:
                        chapter_name = chapter if isinstance(chapter, str) else None
                        if not chapter_num:
                            chapter_num = 0
                        chapter_num += 1
                page.chapter_name = chapter_name
                page.chapter_num = chapter_num
                page.updated_time_ms = now_ms
                page.page_title = scraped_page.get_page_title()
                page.alt_text = (
                    scraped_page.get_alt_text()
                    if page.content_type == PageContentType.IMAGE
                    else None
                )
                page.commentary = scraped_page.get_commentary()
                page.transcript = scraped_page.get_transcript()
                page.linked_page = scraped_page.get_linked_page()
                page.tainted = False
                if url := scraped_page.get_next_page_url():
                    page_url = requests.compat.urljoin(page_url, url)
                    page_num += 1
                else:
                    logging.info(f"Up to date on {comic_slug}")
                    session.query(Page).filter_by(tainted=True).delete()
                    comic.fetched = True
                    session.commit()
                    break
                session.commit()

    def update_all_comics(self):
        for comic_slug in veidt.scraper.get_all_comic_slugs():
            self.update_comic(comic_slug)
