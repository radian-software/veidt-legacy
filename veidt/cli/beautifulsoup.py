import argparse
import code
import readline
import rlcompleter

import bs4
import requests

parser = argparse.ArgumentParser()
parser.add_argument("url")
args = parser.parse_args()

soup = bs4.BeautifulSoup(requests.get(args.url).content, "lxml")

readline.parse_and_bind("tab: complete")
code.interact(local=globals())
