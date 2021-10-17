import datetime
from urllib.parse import quote_plus

import flask
import jinja2

from veidt.app import app
from veidt.models import PageContentType
from veidt.util import ms_to_date


def abort(msg):
    raise Exception(msg)


def join_with_commas(items):
    assert items
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def cur_path():
    return quote_plus(flask.request.environ["RAW_URI"], safe="/?")


def queryencode(path):
    return quote_plus(path, safe="/?")


app.jinja_env.globals["abort"] = abort
app.jinja_env.globals["PageContentType"] = PageContentType
app.jinja_env.globals["join_with_commas"] = join_with_commas
app.jinja_env.globals["ms_to_date"] = ms_to_date
app.jinja_env.globals["cur_path"] = cur_path
app.jinja_env.globals["queryencode"] = queryencode

app.jinja_env.undefined = jinja2.StrictUndefined
