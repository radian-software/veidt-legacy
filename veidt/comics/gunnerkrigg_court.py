import re

import dateparser.search
import requests

from veidt import scraper

FIRST_PAGE = "https://www.gunnerkrigg.com/?p=1"
NAME = "Gunnerkrigg Court"
AUTHOR = "Tom Siddell"
DONATE = "https://www.patreon.com/gunnerkrigg"
BUY = "https://www.simonandschuster.com/series/Gunnerkrigg-Court"


class ScrapedPage(scraper.ScrapedPage):
    def postfetch(self):
        self.cur_page = int(re.search(r"[0-9]+", self.url).group(0))

    def get_previous_page_url(self):
        return (
            self.soup.find("img", src=re.compile("prev")).find_parent("a").get("href")
        )

    def get_next_page_url(self):
        return (
            self.soup.find("img", src=re.compile("next")).find_parent("a").get("href")
        )

    def get_content_url(self):
        return self.soup.find("img", {"class": "comic_image"})["src"]

    def get_commentary(self):
        return "".join(
            str(t) for t in self.soup.find("div", {"class": "content"}).find_all("p")
        )

    def get_posted_date(self):
        return dateparser.search.search_dates(
            "".join(
                child
                for child in self.soup.find("div", {"class": "content"}).children
                if isinstance(child, str)
            )
        )[0][1]

    def get_chapter(self):
        return re.sub(
            r"Chapter [0-9]+: ",
            "",
            max(
                (
                    opt
                    for opt in self.soup.find("select").find_all("option")
                    if 97 >= int(opt["value"])
                ),
                key=lambda opt: opt["value"],
            ).text,
        )
