import base64
import datetime
import os

import bcrypt
import flask
import flask_login
import flask_talisman
import sqlalchemy as sa

from veidt import Session
from veidt.models import Comic, Page, PageContentType, User


def raise_helper(msg):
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


app = flask.Flask(__name__, template_folder=os.path.abspath("templates"))
app.secret_key = base64.b64decode(os.environ["FLASK_SECRET_KEY"])

if app.config["ENV"] != "development":
    flask_talisman.Talisman(app, content_security_policy=None)

login_manager = flask_login.LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

app.config["USE_SESSION_FOR_NEXT"] = True


app.jinja_env.globals["abort"] = raise_helper
app.jinja_env.globals["PageContentType"] = PageContentType
app.jinja_env.globals["join_with_commas"] = join_with_commas
app.jinja_env.globals["ms_to_date"] = ms_to_date


class FlaskUser(flask_login.UserMixin):
    def __init__(self, user):
        if isinstance(user, int):
            with Session() as session:
                user = session.query(User).filter_by(id=user).first()
                if not user:
                    raise ValueError("no such user")
        self.user = user

    def get_id(self):
        return self.user.id


@login_manager.user_loader
def load_user(user_id):
    try:
        return FlaskUser(user_id)
    except ValueError:
        return None


@app.route("/")
def index():
    return flask.redirect("/comic")


@app.route("/signup")
def signup():
    return flask.render_template("signup.djhtml")


@app.route("/login")
def login():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/")
    return flask.render_template("login.djhtml")


@app.route("/login", methods=["POST"])
def login_post():
    email = flask.request.form.get("email", "")
    password = flask.request.form.get("password", "")
    with Session() as session:
        user = session.query(User).filter_by(email=email).first()
        if not user:
            return flask.abort(401)
        if not bcrypt.checkpw(password.encode(), user.pw_bcrypt.encode()):
            return flask.abort(401)
        flask_login.login_user(FlaskUser(user), remember=True)
        redirect = flask.session.get("next", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/logout")
def logout():
    flask_login.logout_user()
    return flask.redirect("/")


@app.route("/comic")
def comics():
    with Session() as session:
        comics = session.query(Comic).order_by(Comic.name)
        return flask.render_template(
            "comics.djhtml",
            comics=comics,
        )


@app.route("/comic/<comic_slug>")
def comic(comic_slug):
    with Session() as session:
        comic = session.query(Comic).filter_by(slug=comic_slug).first()
        if not comic:
            flask.abort(404)
        first_page = (
            session.query(Page)
            .filter_by(comic_slug=comic_slug)
            .order_by(Page.page_num)
            .first()
        )
        last_page = (
            session.query(Page)
            .filter_by(comic_slug=comic_slug)
            .order_by(Page.page_num.desc())
            .first()
        )
        return flask.render_template(
            "comic.djhtml",
            comic=comic,
            first_page=first_page,
            last_page=last_page,
        )


@app.route("/comic/<comic>/<page>")
@flask_login.login_required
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
            comic=comic,
            page=page,
        )
