import re

import dateparser.search
import requests

from veidt import scrape

FIRST_PAGE = "https://www.gunnerkrigg.com/?p=1"


class Page(scrape.Page):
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
            self.soup.find("div", {"class": "content"}).text
        )[0][1]
