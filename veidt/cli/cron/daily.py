import argparse

import requests

import veidt.update

parser = argparse.ArgumentParser()
args = parser.parse_args()

updater = veidt.update.Updater()
updater.update_all_comics()
