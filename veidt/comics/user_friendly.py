import dateparser.search

from veidt import scraper

FIRST_PAGE = "http://ars.userfriendly.org/cartoons/?id=19971117"
NAME = "User Friendly"
AUTHOR = "J. D. Frazer"
BUY = "http://www.userfriendly.org/books/"
NO_HOTLINK = True  # it's HTTP only


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elts := [
            elt for elt in self.soup.find_all("area") if "Previous" in elt["alt"]
        ]:
            return elts[0]["href"]

    def get_next_page_url(self):
        if elts := [elt for elt in self.soup.find_all("area") if "Next" in elt["alt"]]:
            return elts[0]["href"]

    def get_content_url(self):
        return [img for img in self.soup.find_all("img") if "cartoons" in img["src"]][
            0
        ]["src"]

    def get_posted_date(self):
        return dateparser.search.search_dates(
            [elt for elt in self.soup.find_all("b") if "Cartoon for" in elt.text][
                0
            ].text
        )[0][1]
