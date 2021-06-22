import json
import re

import dateparser

from veidt import scraper

FIRST_PAGE = "https://www.smbc-comics.com/comic/2002-09-05"
NAME = "SMBC"
AUTHOR = "Zach Weinersmith"
DONATE = "https://www.patreon.com/ZachWeinersmith"


class ScrapedPage(scraper.ScrapedPage):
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

    def get_posted_date(self):
        # Deleting \r\n is necessary for
        # https://www.smbc-comics.com/comic/2008-09-04 for some
        # reason. And five years later, \t appears in
        # https://www.smbc-comics.com/comic/2013-04-24. I have no
        # explanation.
        return dateparser.parse(
            json.loads(
                re.sub(
                    r"[\r\n\t]",
                    "",
                    self.soup.find("script", type="application/ld+json").string,
                )
            )["datePublished"]
        )
