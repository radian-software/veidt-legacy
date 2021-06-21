import datetime
import os

import sqlalchemy as sa

from veidt.models import Comic, Page, PageContentType
from veidt.config import Session
import veidt.scraper


class Updater:
    def update_comic(self, comic_slug):
        scraper = veidt.scraper.Scraper(comic_slug)
        now_ms = int(datetime.datetime.now().timestamp() * 1000)
        with Session() as txn:
            comic = txn.query(Comic).filter_by(slug=comic_slug).first()
            if not comic:
                comic = Comic(
                    slug=comic_slug,
                    created_time_ms=now_ms,
                )
                txn.add(comic)
            comic.name = scraper.comic_name
            comic.authors = scraper.comic_authors
            comic.donation_urls = scraper.donation_urls
            comic.purchase_urls = scraper.purchase_urls
            comic.completed = scraper.completed
            comic.updated_time_ms = now_ms
        if scraper.completed:
            return
        with Session() as txn:
            if last_page := (
                txn.query(Page)
                .filter_by(comic_slug=comic_slug)
                .sort_by(Page.page_num.desc())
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
        shared = None
        while True:
            scraped_page = scraper.ScrapedPage(page_url, page_num)
            shared = scraped_page.fetch(shared=shared)
            now_ms = int(datetime.datetime.now().timestamp() * 1000)
            with Session() as txn:
                page = (
                    txn.query(Page)
                    .filter_by(comic_slug=comic_slug, page_index=page_num)
                    .first()
                )
                if not page:
                    page = Page(
                        comic_slug=comic_slug, page_num=page_num, created_time_ms=now_ms
                    )
                    txn.add(page)
                page.page_url = page_url
                if url := scraped_page.get_content_url():
                    page.content_url = url
                    page.content_type = PageContentType.IMAGE
                elif url := scraped_page.get_iframe_url():
                    page.content_url = url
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
                        chapter_num += 1
                page.chapter_name = chapter_name
                page.chapter_num = chapter_num
                page.updated_time_ms = now_ms
                if url := scraped_page.get_next_page_url():
                    page_url = url
                    page_num += 1
                else:
                    break

    def update_all_comics(self):
        for comic_slug in veidt.scraper.get_all_comic_slugs():
            self.update_comic(comic_slug)
