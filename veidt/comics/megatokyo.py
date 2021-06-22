import re

import dateparser.search

from veidt import scraper

FIRST_PAGE = "https://megatokyo.com/strip/1"
NAME = "Megatokyo"
AUTHOR = ["Fred Gallagher", "Rodney Caston"]
NO_HOTLINK = True  # hotlinking blocked via Apache


# This webcomic seems to do some real funky things with relative URLs
# which really seem like they *shouldn't* work, but apparently
# browsers handle it the way they expect. Anyway, Python doesn't, and
# I don't feel like doing a thorough investigation for now, so hence
# the following weird hacks messing with leading dots and slashes.
class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("li", {"class": "prev"}):
            return re.sub(r"^\./", "/", elt.find("a")["href"])

    def get_next_page_url(self):
        if elt := self.soup.find("li", {"class": "next"}):
            return re.sub(r"^\./", "/", elt.find("a")["href"])

    def get_iframe_url(self):
        if iframe := self.soup.find("iframe"):
            return iframe["src"]  # https://megatokyo.com/strip/1428

    def get_content_url(self):
        if not self.get_iframe_url():
            return "/" + self.soup.find("span", id="strip").find("img")["src"]

    def get_page_title(self):
        return self.soup.find("div", id="title").text

    def get_posted_date(self):
        # No publish date for the iframe comic, sigh.
        if not self.get_iframe_url():
            return dateparser.search.search_dates(
                self.soup.find("span", id="strip").find("img")["title"]
            )[-1][1]
