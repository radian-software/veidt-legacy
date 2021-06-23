import datetime


def ms_to_date(ms):
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%B %-d, %Y")
