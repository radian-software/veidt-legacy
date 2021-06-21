from veidt import scraper

FIRST_PAGE = "https://www.comicextra.com/nimona/chapter-TPB/1"
NAME = "Nimona"
AUTHOR = "Noelle Stevenson"
BUY = "https://www.amazon.com/dp/B00N0W1XGU"
COMPLETED = True


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", {"class": "prev"}):
            return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("a", {"class": "next"}):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", id="main_img")["src"]
