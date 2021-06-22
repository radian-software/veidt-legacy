import ast
import datetime
import re

import requests

from veidt import scraper

FIRST_PAGE = "https://avasdemon.com/pages.php#0001"
NAME = "Ava's Demon"
AUTHOR = "Michelle Fus"
DONATE = "https://www.avasdemon.com/donate.html"
NO_HOTLINK = True  # hotlinking blocked via Cloudflare


class ScrapedPage(scraper.ScrapedPage):
    def fetch(self, shared=None):
        self.cur_page = int(re.search(r"[0-9]+", self.url).group(0))
        if not shared:
            timestamp = int(datetime.datetime.now().timestamp())
            resp = requests.get(f"https://avasdemon.com/js/comicQuickLinks.js")
            resp.raise_for_status()
            code = bytes.fromhex(
                re.search(
                    r'ad_cql="([0-9a-f]+)"',
                    resp.content.decode(),
                ).group(1)
            ).decode()
            shared = {
                "last_page": int(re.search(r"lastComicPage=([0-9]+)", code).group(1)),
                "special_pages": ast.literal_eval(
                    re.search(r"pages_special_pages=(\[[0-9, ]+\])", code).group(1)
                ),
                "chapter_pages": ast.literal_eval(
                    re.search(r"pages_chapter_beginnings=(\[[0-9, ]+\])", code).group(1)
                ),
            }
        self.last_page = shared["last_page"]
        self.special_pages = shared["special_pages"]
        self.chapter_pages = shared["chapter_pages"]
        return shared

    def get_previous_page_url(self):
        page = self.cur_page - 1
        if page < 1:
            return
        if page in self.special_pages:
            return f"https://avasdemon.com/{page:04}.html"
        else:
            return f"https://avasdemon.com/pages.php#{page:04}"

    def get_next_page_url(self):
        page = self.cur_page + 1
        if page > self.last_page:
            return
        if page in self.special_pages:
            return f"https://avasdemon.com/{page:04}.html"
        else:
            return f"https://avasdemon.com/pages.php#{page:04}"

    def get_content_url(self):
        if self.cur_page not in self.special_pages:
            return f"https://avasdemon.com/pages/{self.cur_page:04}.png"

    def get_iframe_url(self):
        if self.cur_page in self.special_pages:
            return self.url

    def get_chapter(self):
        return self.cur_page in self.chapter_pages or None
