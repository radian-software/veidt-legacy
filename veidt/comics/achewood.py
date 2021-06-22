import logging
import re

import bs4
import dateparser
import requests

from veidt import scraper

FIRST_PAGE = "https://www.achewood.com/index.php?date=10012001"
NAME = "Achewood"
AUTHOR = "Chris Onstad"
DONATE = "https://achewoodgallery.wordpress.com/support-achewood/"

list_url = "https://www.achewood.com/list.php"


class ScrapedPage(scraper.ScrapedPage):
    def postfetch(self, shared=None):
        if shared is None:
            logging.info(f"Fetching index from {list_url}")
            resp = requests.get(list_url)
            resp.raise_for_status()
            soup = bs4.BeautifulSoup(resp.content, "lxml")
            links = [a for dl in soup.find_all("dl") for a in dl.find_all("a")]
            shared = {
                requests.compat.urljoin(list_url, a["href"]): a.text for a in links
            }
            # The "next" link takes me back to the homepage, instead
            # of the dated entry. So hardcode it.
            shared["https://www.achewood.com/index.php"] = links[-1].text
        self.titles = shared
        return shared

    def get_previous_page_url(self):
        if elt := self.soup.find("span", {"class": "left"}).find("a"):
            if not re.search(r"date=0+$", elt["href"]):
                return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("span", {"class": "right"}).find("a"):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", {"class": "comic"})["src"]

    def get_page_title(self):
        return self.titles[self.url]

    def get_posted_date(self):
        return dateparser.parse(self.soup.find("span", {"class": "date"}).text)
