import re

import bs4
import requests

from veidt import scraper

FIRST_PAGE = "https://xkcd.com/1/"
NAME = "xkcd"
AUTHOR = "Randall Munroe"


class ScrapedPage(scraper.ScrapedPage):
    def fetch(self):
        # need to explicitly specify utf-8 for https://xkcd.com/1538/
        resp = requests.get(self.url)
        resp.raise_for_status()
        self.soup = bs4.BeautifulSoup(resp.content.decode(), "lxml")

    def get_previous_page_url(self):
        url = self.soup.find("a", rel="prev")["href"]
        if url != "#":
            return url

    def get_next_page_url(self):
        url = self.soup.find("a", rel="next")["href"]
        if url != "#":
            return url

    def get_content_url(self):
        if not self.get_iframe_url():
            return self.soup.find("div", id="comic").find("img")["src"]

    def get_iframe_url(self):
        div = self.soup.find("div", id="comic")
        if len([c for c in div.children if not isinstance(c, str)]) > 1:
            return self.url  # e.g. https://xkcd.com/1110/
        if iframe := div.find("iframe"):
            return iframe["src"]  # e.g. https://xkcd.com/1416/
        if not div.find("img"):
            return self.url  # e.g. https://xkcd.com/1663/

    def get_page_title(self):
        return self.soup.find("div", id="ctitle").text

    def get_alt_text(self):
        return self.soup.find("div", id="comic").find("img")["title"]

    def get_transcript(self):
        return self.soup.find("div", id="transcript").text

    def get_linked_page(self):
        div = self.soup.find("div", id="comic")
        if len([c for c in div.children if not isinstance(c, str)]) == 1:
            if a := div.find("a"):
                return a["href"]
