import ast
import datetime
import re

import requests

from veidt import scrape

FIRST_PAGE = "https://avasdemon.com/pages.php#0001"


class Page(scrape.Page):
    def fetch(self):
        self.cur_page = int(re.search(r"[0-9]+", self.url).group(0))
        timestamp = int(datetime.datetime.now().timestamp())
        code = bytes.fromhex(
            re.search(
                r'ad_cql="([0-9a-f]+)"',
                requests.get(
                    f"https://avasdemon.com/js/comicQuickLinks.js"
                ).content.decode(),
            ).group(1)
        ).decode()
        self.last_page = int(re.search(r"lastComicPage=([0-9]+)", code).group(1))
        self.special_pages = ast.literal_eval(
            re.search(r"pages_special_pages=(\[[0-9, ]+\])", code).group(1)
        )
        self.chapter_pages = ast.literal_eval(
            re.search(r"pages_chapter_beginnings=(\[[0-9, ]+\])", code).group(1)
        )

    def get_previous_page_url(self):
        page = self.cur_page - 1
        if page < 1:
            return
        if page in self.special_pages:
            return f"https://avasdemon.com/{page}.html"
        else:
            return f"https://avasdemon.com/pages.php#{page}"

    def get_next_page_url(self):
        page = self.cur_page + 1
        if page > self.last_page:
            return
        if page in self.special_pages:
            return f"https://avasdemon.com/{page}.html"
        else:
            return f"https://avasdemon.com/pages.php#{page}"

    def get_content_url(self):
        if self.cur_page not in self.special_pages:
            return f"https://avasdemon.com/pages/{self.cur_page}.png"

    def get_iframe_url(self):
        if self.cur_page in self.special_pages:
            return self.url

    def get_chapter_title(self):
        if self.cur_page in self.chapter_pages:
            return True
