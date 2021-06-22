# Some unused imports for convenience at the REPL.
import argparse
import code
import collections
import json
import re
import readline
import rlcompleter

import bs4
import dateparser
import dateparser.search
import requests

parser = argparse.ArgumentParser()
parser.add_argument("url")
args = parser.parse_args()

soup = bs4.BeautifulSoup(requests.get(args.url).content.decode(), "lxml")

self = collections.namedtuple("Self", ["soup"])(soup)

readline.parse_and_bind("tab: complete")
code.interact(local=globals())
