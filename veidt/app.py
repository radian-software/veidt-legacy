import os

import flask
import sqlalchemy as sa

from veidt import Session
from veidt.models import Comic, Page, PageContentType


def raise_helper(msg):
    raise Exception(msg)


app = flask.Flask(__name__, template_folder=os.path.abspath("templates"))


app.jinja_env.globals["raise"] = raise_helper
app.jinja_env.globals["PageContentType"] = PageContentType


@app.route("/comic")
def comics():
    with Session() as session:
        comics = session.query(Comic).order_by(Comic.name)
        return flask.render_template(
            "comics.djhtml",
            comics=[{"slug": comic.slug, "name": comic.name} for comic in comics],
        )


@app.route("/comic/<comic>")
def comic(comic):
    return flask.redirect(f"/comic/{comic}/1")


@app.route("/comic/<comic>/<page>")
def page(comic, page):
    try:
        page = int(page)
    except ValueError:
        return flask.abort(404)
    with Session() as session:
        page = (
            session.query(Page)
            .filter_by(
                comic_slug=comic,
                page_num=page,
            )
            .first()
        )
        if not page:
            return flask.abort(404)
        comic = session.query(Comic).filter_by(slug=comic).first()
        return flask.render_template(
            "page.djhtml",
            webpage_title=comic.name,
            content_type=page.content_type,
            content_url=page.content_url,
        )
