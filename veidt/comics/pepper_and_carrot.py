import re

import bs4
import dateparser
import requests

from veidt import scraper

FIRST_PAGE = (
    "https://www.peppercarrot.com/en/article234/potion-of-flight&hd=1#veidt-panel-1"
)
NAME = "Pepper and Carrot"
AUTHOR = "David Revoy"
DONATE = "https://www.peppercarrot.com/en/static12/donate"
BUY = "https://www.davidrevoy.com/static9/shop"


class ScrapedPage(scraper.ScrapedPage):
    def fetch(self, shared=None):
        match = re.fullmatch("(https://[^#]+)#veidt-panel-([0-9]+)", self.url)
        assert match, self.url
        self.url_base = match.group(1)
        self.panel_num = int(match.group(2))
        if shared is None or shared["url_base"] != self.url_base:
            shared = {
                "url_base": self.url_base,
                "soup": bs4.BeautifulSoup(
                    requests.get(self.url).content.decode(), "lxml"
                ),
            }
        self.soup = shared["soup"]
        return shared

    def get_previous_page_url(self):
        if self.panel_num > 1:
            return f"{self.url_base}#veidt-panel-{self.panel_num - 1}"
        if prev_buttons := [
            elt
            for elt in self.soup.find_all("a", {"class": "readernavbutton"})
            if "prev" in elt.text
        ]:
            prev_url = prev_buttons[0]["href"]
            prev_soup = bs4.BeautifulSoup(requests.get(prev_url).content.decode())
            num_panels = len(prev_soup.find_all("div", {"class": "panel"}))
            return f"{prev_url}&hd=1#veidt-panel-{num_panels}"

    def get_next_page_url(self):
        num_panels = len(self.soup.find_all("div", {"class": "panel"}))
        if self.panel_num < num_panels:
            return f"{self.url_base}#veidt-panel-{self.panel_num + 1}"
        if next_buttons := [
            elt
            for elt in self.soup.find_all("a", {"class": "readernavbutton"})
            if "next" in elt.text
        ]:
            next_url = next_buttons[0]["href"]
            if next_url != "#":
                return f"{next_url}&hd=1#veidt-panel-1"

    def get_content_url(self):
        return self.soup.find_all("div", {"class": "panel"})[self.panel_num - 1].find(
            "img"
        )["src"]

    def get_posted_date(self):
        return dateparser.parse(self.soup.find("time").text.strip())

    def get_chapter(self):
        return re.sub(
            r"Episode [0-9]+: ",
            "",
            self.soup.find("img", {"class": "comicpage"})["alt"],
        )
