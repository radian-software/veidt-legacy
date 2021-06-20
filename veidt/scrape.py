import abc

import bs4
import requests


class Page:
    def __init__(self, url, index):
        self.url = url
        self.index = index

    def fetch(self):
        self.soup = bs4.BeautifulSoup(requests.get(self.url).content, "lxml")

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
        Get link to URL to embed as iframe to display the page
        properly.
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
