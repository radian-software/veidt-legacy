import dateparser

from veidt import scraper

FIRST_PAGE = "https://www.girlgeniusonline.com/comic.php?date=20021104"
NAME = "Girl Genius"
AUTHOR = ["Phil Foglio", "Kaja Foglio"]
DONATE = "https://www.patreon.com/girlgenius"
BUY = "https://www.girlgeniusonline.com/shop.php/girlgenius.aspx"


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", id="topprev"):
            return elt["href"].replace("http://", "https://")

    def get_next_page_url(self):
        if elt := self.soup.find("a", id="topnext"):
            return elt["href"].replace("http://", "https://")

    def get_content_url(self):
        return self.soup.find("img", alt="Comic")["src"]

    def get_posted_date(self):
        return dateparser.parse(self.soup.find("div", id="datestring").text)

    def get_chapter(self):
        elt = self.soup.find("div", id="storylines").find("option", selected=True)
        while elt.text.startswith("---"):
            elt = elt.previous_sibling
        return elt.text
