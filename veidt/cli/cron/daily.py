import argparse
import logging
import os

import requests

import veidt.update

parser = argparse.ArgumentParser()
args = parser.parse_args()

updater = veidt.update.Updater()
updater.update_all_comics()

webhook = os.environ["DEAD_MANS_SNITCH_WEBHOOK"]

logging.info(f"Reporting success to Dead Man's Snitch at {webhook}")
requests.get(webhook).raise_for_status()
