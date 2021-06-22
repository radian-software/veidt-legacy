import abc
import enum
import importlib
import pkgutil

import bs4
import requests

import veidt.comics


def get_all_comic_slugs():
    return [
        info.name.replace("_", "-")
        for info in pkgutil.walk_packages(veidt.comics.__path__)
    ]


class Scraper:
    def __init__(self, comic_slug):
        assert "_" not in comic_slug
        self.comic_slug = comic_slug
        mod_basename = comic_slug.replace("-", "_")
        module = importlib.import_module(f"veidt.comics.{mod_basename}")
        self.ScrapedPage = module.ScrapedPage
        self.first_page_url = module.FIRST_PAGE
        self.comic_name = module.NAME
        self.comic_authors = module.AUTHOR
        if isinstance(self.comic_authors, str):
            self.comic_authors = [self.comic_authors]
        self.donation_urls = getattr(module, "DONATE", [])
        if isinstance(self.donation_urls, str):
            self.donation_urls = [self.donation_urls]
        self.purchase_urls = getattr(module, "BUY", [])
        if isinstance(self.purchase_urls, str):
            self.purchase_urls = [self.purchase_urls]
        self.completed = getattr(module, "COMPLETED", False)
        self.avoid_hotlinking = getattr(module, "NO_HOTLINK", False)


class ScrapedPage(abc.ABC):
    def __init__(self, url, index):
        self.url = url
        self.index = index

    def fetch(self, shared=None):
        resp = requests.get(self.url)
        resp.raise_for_status()
        self.soup = bs4.BeautifulSoup(resp.content, "lxml")
        kwargs = {}
        if shared:
            kwargs["shared"] = shared
        return self.postfetch(**kwargs)

    def postfetch(self, shared=None):
        return shared

    @abc.abstractmethod
    def get_previous_page_url(self):
        """
        Get relative URL of previous page, or None if this is the
        first page. URL is expanded relative to current page URL.
        """
        pass

    @abc.abstractmethod
    def get_next_page_url(self):
        """
        Get relative URL of next page, or None if this is the most
        recent page. URL is expanded relative to current page URL.
        """
        pass

    @abc.abstractmethod
    def get_content_url(self):
        """
        Get link to full resolution image for page, or None if the
        page cannot be displayed as a simple image.
        """
        pass

    def get_iframe_url(self):
        """
        Get link to embed as iframe to display the page properly.
        """
        pass

    def get_page_title(self):
        """
        Get pretty name of page.
        """
        pass

    def get_alt_text(self):
        """
        Get image alt text, or None if there is none.
        """
        pass

    def get_commentary(self):
        """
        Get author's commentary for page, in HTML format, or None if
        there is none. Need not be sanitized.
        """
        pass

    def get_transcript(self):
        """
        Get text transcript for page.
        """
        pass

    def get_linked_page(self):
        """
        Get URL linked from the comic. This is where you end up if you
        click on the image on its original website, assuming that
        doesn't just take you to the next page.
        """
        pass

    def get_posted_date(self):
        """
        Get timestamp when page was posted, as datetime object, or
        None if unknown.
        """
        pass

    def get_chapter(self):
        """
        Return the name of the current chapter. There are a few
        allowable semantics for this function, depending on the
        available data.

        The simplest is to return the chapter name for every chapter.

        You can also return None for every page, if the webcomic
        doesn't have chapters.

        If the chapters are unnamed, you can return sequential
        integers starting from 1 to indicate the chapter of each page.

        In the case that you can only tell there's a new chapter when
        you reach its first page, you can return a chapter name for the first
        page of each chapter, and None for the rest.

        If you're in the above situation but the chapters are unnamed,
        you can return True for the first page of each chapter, and
        False for the rest.
        """
        pass
