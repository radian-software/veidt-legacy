import abc
import enum

import bs4
import requests


class Page(abc.ABC):
    def __init__(self, url, index):
        self.url = url
        self.index = index

    def fetch(self, shared=None):
        self.soup = bs4.BeautifulSoup(requests.get(self.url).content, "lxml")
        kwargs = {}
        if shared:
            kwargs["shared"] = shared
        self.postfetch(**kwargs)

    def postfetch(self, shared=None):
        pass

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
