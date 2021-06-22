import dateparser

from veidt import scraper

FIRST_PAGE = "https://bobandgeorge.com/archives/000401c"
NAME = "Bob and George"
AUTHOR = "David Anez"
COMPLETED = True


class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        if img := self.soup.find("img", alt="Previous Comic"):
            return img.find_parent("a")["href"]

    def get_next_page_url(self):
        if img := self.soup.find("img", alt="Next Comic"):
            return img.find_parent("a")["href"]

    def get_content_url(self):
        if not self.get_iframe_url():
            return [img for img in self.soup.find_all("img") if "comics" in img["src"]][
                0
            ]["src"]

    def get_iframe_url(self):
        if iframe := self.soup.find("iframe"):
            return iframe["src"]
        if self.soup.find("video") or self.soup.find("embed"):
            return self.url

    def get_page_title(self):
        return (
            self.soup.find("table", {"class": "table-middle"})
            .find_all("tr")[-1]
            .find_all("td")[-1]
            .text
        )

    def get_commentary(self):
        return "".join(
            str(elt)
            for elt in self.soup.find("table", {"class": "table-bottom"})
            .find("td")
            .children
        ).strip()

    def get_posted_date(self):
        return dateparser.parse(
            self.soup.find("table", {"class": "table-middle"}).find("td").text
        )

    def get_chapter(self):
        return (
            self.soup.find("form", {"name": "Storylines"})
            .find("option", selected=True)
            .text.strip()
        )
