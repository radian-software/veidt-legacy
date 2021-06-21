import argparse
import logging

import veidt.update

parser = argparse.ArgumentParser()
parser.add_argument("comic")
args = parser.parse_args()

updater = veidt.update.Updater()
updater.update_comic(args.comic)
