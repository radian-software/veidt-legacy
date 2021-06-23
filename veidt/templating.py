import datetime

from veidt.app import app
from veidt.models import PageContentType


def abort(msg):
    raise Exception(msg)


def join_with_commas(items):
    assert items
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def ms_to_date(ms):
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%B %-d, %Y")


app.jinja_env.globals["abort"] = abort
app.jinja_env.globals["PageContentType"] = PageContentType
app.jinja_env.globals["join_with_commas"] = join_with_commas
app.jinja_env.globals["ms_to_date"] = ms_to_date
