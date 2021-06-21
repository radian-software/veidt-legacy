import base64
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


app = flask.Flask(__name__, template_folder=os.path.abspath("templates"))
app.secret_key = base64.b64decode(os.environ["FLASK_SECRET_KEY"])

if app.config["ENV"] != "development":
    flask_talisman.Talisman(app, content_security_policy=None)

login_manager = flask_login.LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

app.config["USE_SESSION_FOR_NEXT"] = True


app.jinja_env.globals["raise"] = raise_helper
app.jinja_env.globals["PageContentType"] = PageContentType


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


@app.route("/login")
def login():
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
            return flask.abort(400)
        return flask.redirect(redirect)


@app.route("/logout")
def logout():
    flask_login.logout_user()
    return flask.redirect("/")


@app.route("/comic")
@flask_login.login_required
def comics():
    with Session() as session:
        comics = session.query(Comic).order_by(Comic.name)
        return flask.render_template(
            "comics.djhtml",
            comics=[{"slug": comic.slug, "name": comic.name} for comic in comics],
        )


@app.route("/comic/<comic>")
@flask_login.login_required
def comic(comic):
    return flask.redirect(f"/comic/{comic}/1")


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
            webpage_title=comic.name,
            content_type=page.content_type,
            content_url=page.content_url,
        )
