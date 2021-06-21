import re

import requests

from veidt import scraper

FIRST_PAGE = "https://www.giantitp.com/comics/oots0001.html"
NAME = "Order of the Stick"
AUTHOR = "Rich Burlew"
BUY = "https://www.giantitp.com/Shop.html"
NO_HOTLINK = True  # hotlinking blocked via Cloudflare


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        prev = self.soup.find("img", src=re.compile("Back")).find_parent("a")["href"]
        if requests.compat.urljoin(self.url, prev) != self.url:
            return prev

    def get_next_page_url(self):
        next = self.soup.find("img", src=re.compile("Next")).find_parent("a")["href"]
        if requests.compat.urljoin(self.url, next) != self.url:
            return next

    def get_content_url(self):
        return self.soup.find("img", src=re.compile("comics/oots"))["src"]

    def get_page_title(self):
        return (
            self.soup.find_all("img", src=re.compile("Back"))[-1]
            .find_parent("table")
            .find("b")
            .text
        )
