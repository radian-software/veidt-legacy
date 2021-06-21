import argparse
import importlib
import requests

import veidt.scraper

parser = argparse.ArgumentParser()
parser.add_argument("comic")
parser.add_argument("url")
args = parser.parse_args()

ScrapedPage = veidt.scraper.Scraper(args.comic).ScrapedPage

page = ScrapedPage(args.url, "unknown")
page.fetch()

prev_url = page.get_previous_page_url()
next_url = page.get_next_page_url()
if posted_date := page.get_posted_date():
    posted_date = posted_date.strftime("%Y-%m-%d")

if url := page.get_content_url():
    content_url = requests.compat.urljoin(page.url, url)
else:
    content_url = "iframe " + requests.compat.urljoin(page.url, page.get_iframe_url())

print(f"URLs:")
print(f"- (previous) {prev_url and requests.compat.urljoin(page.url, prev_url)}")
print(f"- (current)  {page.url}")
print(f"- (next)     {next_url and requests.compat.urljoin(page.url, next_url)}")
print(f"- (content)  {content_url}")
print()
print(f"Alt text: {page.get_alt_text()}")
print(f"Commentary: {page.get_commentary()}")
print(f"Posted date: {posted_date}")
print(f"Chapter info: {page.get_chapter()}")
