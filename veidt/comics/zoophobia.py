from veidt import scraper

FIRST_PAGE = "https://zoophobiawebcomic.tumblr.com/post/124031840759"
NAME = "Zoophobia"
AUTHOR = "Vivienne Medrano"
COMPLETED = True


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if elt := self.soup.find("a", {"class": "previous-button"}):
            return elt["href"]

    def get_next_page_url(self):
        if elt := self.soup.find("a", {"class": "next-button"}):
            if elt["href"] != "https://zoophobiawebcomic.tumblr.com/post/142080435124":
                return elt["href"]

    def get_content_url(self):
        return self.soup.find("figure", {"class": "photo-hires-item"}).find("img")[
            "src"
        ]
