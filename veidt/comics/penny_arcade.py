import re

import dateparser

from veidt import scraper

FIRST_PAGE = "https://www.penny-arcade.com/comic/1998/11/18"
NAME = "Penny Arcade"
AUTHOR = ["Mike Krahulik", "Jerry Holkins"]
DONATE = "https://www.patreon.com/ClubPA"
BUY = "https://store.penny-arcade.com/collections/books"


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        elt = self.soup.find("a", {"class": "btnPrev"})
        if elt["href"] != "#":
            return elt["href"]

    def get_next_page_url(self):
        elt = self.soup.find("a", {"class": "btnNext"})
        if elt["href"] != "#":
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("div", id="comicFrame").find("img")["src"]

    def get_page_title(self):
        return self.soup.find("div", {"class": "comicTag"}).text

    def get_posted_date(self):
        return dateparser.parse(
            re.search(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", self.url).group(0)
        )
