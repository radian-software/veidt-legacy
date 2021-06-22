import argparse
import os

import requests

import veidt.update

parser = argparse.ArgumentParser()
args = parser.parse_args()

updater = veidt.update.Updater()
updater.update_all_comics()

requests.get(os.environ["DEAD_MANS_SNITCH_WEBHOOK"])
