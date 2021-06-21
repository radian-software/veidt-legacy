from veidt import interface

FIRST_PAGE = "https://www.comicextra.com/nimona/chapter-TPB/1"


class Page(interface.Page):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", {"class": "prev"}):
            return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("a", {"class": "next"}):
            return elt["href"]

    def get_content_url(self):
        return self.soup.find("img", id="main_img")["src"]
