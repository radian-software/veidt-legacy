import dateparser.search

from veidt import scrape

FIRST_PAGE = "https://www.paranatural.net/comic/chapter-1"


class Page(scrape.Page):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", rel="prev"):
            return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("a", rel="next"):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", id="cc-comic")["src"]

    def get_alt_text(self):
        return self.soup.find("img", id="cc-comic")["title"]

    def get_commentary(self):
        return self.soup.find("div", {"class": "cc-newsbody"}).decode_contents()

    def get_posted_date(self):
        return dateparser.search.search_dates(
            self.soup.find("div", {"class": "cc-publishtime"}).text
        )[0][1]
