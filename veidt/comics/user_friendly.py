import dateparser.search
import requests

from veidt import scraper

FIRST_PAGE = "http://ars.userfriendly.org/cartoons/?id=19971117"
NAME = "User Friendly"
AUTHOR = "J. D. Frazer"
BUY = "http://www.userfriendly.org/books/"
NO_HOTLINK = True  # it's HTTP only


skipped_cartoons = {
    "http://ars.userfriendly.org/cartoons/?id=20110501": (
        None,
        "http://ars.userfriendly.org/cartoons/?id=20110503",
    ),
    "http://ars.userfriendly.org/cartoons/?id=20110502": (
        "http://ars.userfriendly.org/cartoons/?id=20110430",
        None,
    ),
    "http://ars.userfriendly.org/cartoons/?id=20110512": (
        "http://ars.userfriendly.org/cartoons/?id=20110511",
        "http://ars.userfriendly.org/cartoons/?id=20110513",
    ),
    "http://ars.userfriendly.org/cartoons/?id=20120401": (
        "http://ars.userfriendly.org/cartoons/?id=20120331",
        "http://ars.userfriendly.org/cartoons/?id=20120402",
    ),
    "http://ars.userfriendly.org/cartoons/?id=20121001": (
        "http://ars.userfriendly.org/cartoons/?id=20120930",
        "http://ars.userfriendly.org/cartoons/?id=20121002",
    ),
    "http://ars.userfriendly.org/cartoons/?id=20121101": (
        "http://ars.userfriendly.org/cartoons/?id=20121031",
        "http://ars.userfriendly.org/cartoons/?id=20121102",
    ),
}


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elts := [
            elt for elt in self.soup.find_all("area") if "Previous" in elt["alt"]
        ]:
            url = requests.compat.urljoin(self.url, elts[0]["href"])
            if alts := skipped_cartoons.get(url):
                return alts[0]
            return url

    def get_next_page_url(self):
        if elts := [elt for elt in self.soup.find_all("area") if "Next" in elt["alt"]]:
            url = requests.compat.urljoin(self.url, elts[0]["href"])
            if alts := skipped_cartoons.get(url):
                return alts[1]
            return url

    def get_content_url(self):
        return [img for img in self.soup.find_all("img") if "cartoons" in img["src"]][
            0
        ][
            "src"
        ].strip()  # http://ars.userfriendly.org/cartoons/?id=20111201

    def get_posted_date(self):
        return dateparser.search.search_dates(
            [elt for elt in self.soup.find_all("b") if "Cartoon for" in elt.text][
                0
            ].text
        )[0][1]
