import re

import dateparser

from veidt import scraper

FIRST_PAGE = "https://www.achewood.com/index.php?date=10012001"
NAME = "Achewood"
AUTHOR = "Chris Onstad"
DONATE = "https://achewoodgallery.wordpress.com/support-achewood/"


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("span", {"class": "left"}).find("a"):
            if not re.search(r"date=0+$", elt["href"]):
                return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("span", {"class": "right"}).find("a"):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", {"class": "comic"})["src"]

    def get_posted_date(self):
        return dateparser.parse(self.soup.find("span", {"class": "date"}).text)
