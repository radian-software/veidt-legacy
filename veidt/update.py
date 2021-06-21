import datetime
import logging
import os

import requests
import sqlalchemy as sa

from veidt import Session
from veidt.models import Comic, Page, PageContentType
import veidt.scraper


class Updater:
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
                shared = scraped_page.fetch(shared=shared)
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
