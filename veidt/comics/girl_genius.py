import dateparser

from veidt import scraper

FIRST_PAGE = "https://www.girlgeniusonline.com/comic.php?date=20021104"
NAME = "Girl Genius"
AUTHOR = ["Phil Foglio", "Kaja Foglio"]
DONATE = "https://www.patreon.com/girlgenius"
BUY = "https://www.girlgeniusonline.com/shop.php/girlgenius.aspx"


# Skipping over a couple of nonstandard announcement pages that break
# the parser, hence the hardcoded replacements.
class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", id="topprev"):
            return (
                elt["href"]
                .replace("http://", "https://")
                .replace(
                    "20091027",
                    "20091026",
                )
                .replace(
                    "20150521",
                    "20150520",
                )
                .replace(
                    "20180107",
                    "20180105",
                )
            )

    def get_next_page_url(self):
        if elt := self.soup.find("a", id="topnext"):
            return (
                elt["href"]
                .replace("http://", "https://")
                .replace("20091027", "20091028")
                .replace("20150521", "20150522")
                .replace("20180107", "20180108")
            )

    def get_content_url(self):
        return self.soup.find("img", alt="Comic")["src"]

    def get_posted_date(self):
        return dateparser.parse(self.soup.find("div", id="datestring").text)

    def get_chapter(self):
        elt = self.soup.find("div", id="storylines").find("option", selected=True)
        while elt.text.startswith("---"):
            elt = elt.previous_sibling
        return elt.text
