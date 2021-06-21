import dateparser

from veidt import scraper

FIRST_PAGE = "http://dcisgoingtohell.com/introducing/"
NAME = "Darwin Carmichael is Going to Hell"
AUTHOR = ["Sophie Goldstein", "Jenn Jordan"]
BUY = [
    "https://gumroad.com/l/dcigth",
    "https://dcisgoingtohell.bigcartel.com/product/darwin-carmichael-is-going-to-hell-the-book",
]
COMPLETED = True
NO_HOTLINK = True  # it's HTTP only


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", {"class": "navi-prev"}):
            return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("a", {"class": "navi-next"}):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("div", id="comic-1").find("img")["src"]

    def get_alt_text(self):
        return self.soup.find("div", id="comic-1").find("img")["title"]

    def get_posted_date(self):
        return dateparser.parse(self.soup.find("span", {"class": "post-date"}).text)
