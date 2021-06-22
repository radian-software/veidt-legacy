import re

import bs4
import dateparser.search
import requests

from veidt import scraper

FIRST_PAGE = "https://www.paranatural.net/comic/chapter-1"
NAME = "Paranatural"
AUTHOR = "Zack Morrison"
DONATE = "https://www.patreon.com/paranatural"


class ScrapedPage(scraper.ScrapedPage):
    def postfetch(self, shared=None):
        if not shared:
            resp = requests.get("https://www.paranatural.net/comic/archive")
            resp.raise_for_status()
            shared = {
                div.find("a")["href"]: re.sub(
                    r"Ch\. ?[0-9]+ - ", "", div.find("a").text
                )
                for div in bs4.BeautifulSoup(
                    resp.content,
                    "lxml",
                ).find_all("div", {"class": "cc-storyline-header"})
            }
        self.chapters = shared
        return shared

    def get_previous_page_url(self):
        if elt := self.soup.find("a", rel="prev"):
            return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("a", rel="next"):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", id="cc-comic")["src"]

    def get_alt_text(self):
        return self.soup.find("img", id="cc-comic")["title"]

    def get_commentary(self):
        return self.soup.find("div", {"class": "cc-newsbody"}).decode_contents()

    def get_posted_date(self):
        return dateparser.search.search_dates(
            self.soup.find("div", {"class": "cc-publishtime"}).text
        )[0][1]

    def get_chapter(self):
        return self.chapters.get(self.url)
