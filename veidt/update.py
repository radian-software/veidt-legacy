import datetime
import hashlib
import io
import logging
import mimetypes
import os
import types

import boto3
import boto3.session
import magic
from pypika import Order, PostgreSQLQuery as Query
import requests

import veidt.db as db
from veidt.models import Comic, Page, PageContentType
import veidt.scraper
import veidt.util as util
from veidt.util import to_obj, to_objs


class Updater:
    def __init__(self):
        self.existing_s3_objects = None

    def _update_comic(self, comic_slug, txn):
        scraper = veidt.scraper.Scraper(comic_slug)
        now_ms = int(datetime.datetime.now().timestamp() * 1000)
        logging.info(f"Updating comic metadata for {comic_slug}")
        comic_fields = ["fetched"]
        txn.execute(
            str(
                Query.from_(Comic)
                .select(*comic_fields)
                .where(Comic.slug == comic_slug)
                .limit(1)
            )
        )
        if not (comic := to_obj(comic_fields, txn.fetchone())):
            comic = types.SimpleNamespace(
                slug=comic_slug,
                fetched=False,
                created_time_ms=now_ms,
            )
            create_new_comic = True
        else:
            create_new_comic = False
        comic.name = scraper.comic_name
        comic.authors = scraper.comic_authors
        comic.donation_urls = scraper.donation_urls
        comic.purchase_urls = scraper.purchase_urls
        comic.completed = scraper.completed
        comic.updated_time_ms = now_ms
        if create_new_comic:
            txn.execute(
                str(
                    Query.into(Comic)
                    .columns(*comic.__dict__)
                    .insert(list(comic.__dict__.values()))
                )
            )
        else:
            query = Query.update(Comic)
            for field, value in comic.__dict__.items():
                query = query.set(field, value)
            txn.execute(str(query.where(Comic.slug == comic_slug)))
        if comic.fetched and scraper.completed:
            logging.info(
                f"Not checking for updates on {comic_slug} as it is completed and fetched"
            )
            return
        logging.info(f"Checking for updates on {comic_slug}")
        page_fields = ["page_url", "page_num", "chapter_name", "chapter_num"]
        txn.execute(
            str(
                Query.from_(Page)
                .select(*page_fields)
                .where((Page.comic_slug == comic_slug) & (Page.tainted == False))
                .orderby(Page.page_num, order=Order.desc)
                .limit(1)
            )
        )
        if last_page := to_obj(page_fields, txn.fetchone()):
            page_url = last_page.page_url
            page_num = last_page.page_num
            chapter_name = last_page.chapter_name
            chapter_num = last_page.chapter_num
        else:
            page_url = scraper.first_page_url
            page_num = 1
            chapter_name = None
            chapter_num = None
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
                ext = mimetypes.guess_extension(magic.from_buffer(content, mime=True))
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
            txn.execute(
                str(
                    Query.from_(Page)
                    .select(Page.id)  # can't select zero columns in PyPika
                    .where(
                        (Page.comic_slug == comic_slug) & (Page.page_num == page_num)
                    )
                    .limit(1)
                )
            )
            has_existing_page = bool(txn.fetchone())
            page = types.SimpleNamespace(
                comic_slug=comic_slug,
                page_num=page_num,
                created_time_ms=now_ms,
            )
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
            with db.nested_txn(txn):
                if has_existing_page:
                    txn.execute(
                        str(
                            Query.from_(Page)
                            .delete()
                            .where(
                                (Page.comic_slug == comic_slug)
                                & (Page.page_num == page_num)
                            )
                        )
                    )
                txn.execute(
                    str(
                        Query.into(Page)
                        .columns(*page.__dict__)
                        .insert(list(page.__dict__.values()))
                    )
                )
            if url := scraped_page.get_next_page_url():
                page_url = requests.compat.urljoin(page_url, url)
                page_num += 1
            else:
                logging.info(f"Up to date on {comic_slug}")
                txn.execute(str(Query.from_(Page).delete().where(Page.tainted == True)))
                txn.execute(
                    str(
                        Query.update(Comic)
                        .set(Comic.fetched, True)
                        .where(Comic.slug == comic_slug)
                    )
                )
                break

    def update_comic(self, comic_slug):
        with db.txn(lock_key=f"update:{comic_slug}") as txn:
            try:
                self._update_comic(comic_slug, txn)
            finally:
                txn.connection.commit()

    def update_all_comics(self):
        for comic_slug in veidt.scraper.get_all_comic_slugs():
            self.update_comic(comic_slug)
