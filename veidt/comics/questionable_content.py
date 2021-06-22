import logging
import re

import bs4
import requests

from veidt import scraper

FIRST_PAGE = "https://questionablecontent.net/view.php?comic=1"
NAME = "Questionable Content"
AUTHOR = "Jeph Jacques"
DONATE = "https://www.patreon.com/jephjacques"
BUY = "https://topatoco.com/collections/jeph-jacques/books"

list_url = "https://questionablecontent.net/archive.php"


class ScrapedPage(scraper.ScrapedPage):
    def postfetch(self, shared=None):
        if shared is None:
            logging.info(f"Fetching index from {list_url}")
            resp = requests.get(list_url)
            resp.raise_for_status()
            soup = bs4.BeautifulSoup(resp.content, "lxml")
            shared = {
                requests.compat.urljoin(list_url, a["href"]): re.sub(
                    r"Comic [0-9]+: ", "", a.text
                )
                for a in [elt for elt in soup.find_all("b") if "Archives" in elt.text][
                    0
                ].parent.find_all("a")
            }
            # These are missing from the index page for some reason???
            shared[
                "https://questionablecontent.net/view.php?comic=570"
            ] = "She Missed It All"
            shared[
                "https://questionablecontent.net/view.php?comic=870"
            ] = "Semi-Nakers!"
        self.titles = shared
        return shared

    def get_previous_page_url(self):
        elt = [
            elt
            for elt in self.soup.find("ul", id="comicnav").find_all("a")
            if "Previous" in elt.text
        ][0]
        if elt["href"] != "#":
            return elt["href"]

    def get_next_page_url(self):
        elt = [
            elt
            for elt in self.soup.find("ul", id="comicnav").find_all("a")
            if "Next" in elt.text
        ][0]
        if elt["href"] != "#":
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", id="strip")["src"]

    def get_page_title(self):
        return self.titles[self.url]
