import datetime
import os
import re
import traceback
from urllib.parse import urlparse
import uuid

import bcrypt
import email_validator
import flask
import flask_login
from pyhibp import pwnedpasswords as hibp
import sendgrid.helpers.mail as sendgrid_mail
import sentry_sdk
from zxcvbn import zxcvbn

from veidt import sendgrid_client, Session
from veidt.app import app
import veidt.auth
from veidt.auth import login_manager
from veidt.models import Comic, Page, PageContentType, User


@app.route("/")
def index():
    if flask_login.current_user.is_authenticated:
        return flask.render_template("index.djhtml")
    else:
        return flask.redirect("/comic")


@app.route("/signup")
def signup():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/")
    return flask.render_template("signup.djhtml", error=None, prefill_email="")


def signup_post_core():
    email = flask.request.form.get("email", "").strip()
    password = flask.request.form.get("password", "")
    password_confirm = flask.request.form.get("password-confirm", "")
    email = flask.request.form.get("email", "").strip()
    if not email:
        return "You need to provide an email address.", 400
    password = flask.request.form.get("password", "")
    if not password:
        return "You need to provide a password.", 400
    try:
        email = email_validator.validate_email(email.strip()).email
    except email_validator.EmailNotValidError:
        return f"'{email}' is not a valid email address.", 422
    if password != password_confirm:
        return "Your passwords do not match.", 422
    if times_used := hibp.is_password_breached(password):
        plural = "es" if times_used != 1 else ""
        return (
            f"Your password isn't strong enough. According to the HIBP database, it's been leaked in {times_used} known password breach{plural}.",
            422,
        )
    report = zxcvbn(password, user_inputs=re.findall(r"\w+", email) + ["veidt"])
    if report["score"] <= 2:
        error = "Your password isn't strong enough."
        if detail := (
            report["feedback"]["warning"]
            or (
                report["feedback"]["suggestions"]
                and report["feedback"]["suggestions"][0]
            )
        ):
            error += f" ({detail})"
        return error, 422
    pw_bcrypt = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    now_ms = int(datetime.datetime.now().timestamp() * 1000)
    with Session() as session:
        if session.query(User).filter_by(email=email).first():
            return f"An account is already registered with email {email}.", 409
        user = User(
            email=email,
            pw_bcrypt=pw_bcrypt,
            created_time_ms=now_ms,
            updated_time_ms=now_ms,
        )
        session.add(user)
        flask_login.login_user(veidt.auth.FlaskUser(user), remember=True)
        session.commit()
    token = str(uuid.uuid4()).replace("-", "")
    if os.environ.get("SENDGRID_ENABLED"):
        try:
            parsed = urlparse(flask.request.base_url)
            sendgrid_client.mail.send.post(
                request_body=sendgrid_mail.Mail(
                    sendgrid_mail.Email(
                        email=os.environ["SENDGRID_FROM_ADDRESS"], name="Veidt"
                    ),
                    sendgrid_mail.To(email),
                    "Please verify your email address for Veidt",
                    sendgrid_mail.Content(
                        "text/plain",
                        f"""\
Please click on the following link to verify your email address on Veidt, the free and open-source webcomic aggregator:
{parsed.scheme}://{parsed.netloc}/verify/{token}

If you didn't create an account on Veidt recently, you may ignore this email.""",
                    ),
                ).get()
            )
        except Exception as e:
            # Don't fail the request.
            traceback.print_exc()
            sentry_sdk.capture_exception(e)
        else:
            now_ms = int(datetime.datetime.now().timestamp() * 1000)
            with Session() as session:
                user.updated_time_ms = now_ms
                user.sent_verification_email_time_ms = now_ms
                user.verification_email_token = token
                session.commit()


@app.route("/signup", methods=["POST"])
def signup_post():
    if result := signup_post_core():
        error, status = result
        return (
            flask.render_template(
                "signup.djhtml",
                error=error,
                prefill_email=flask.request.form.get("email", ""),
            ),
            status,
        )
    else:
        redirect = flask.session.get("next", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/login")
def login():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/")
    return flask.render_template("login.djhtml", error=None)


def login_post_core():
    email = flask.request.form.get("email", "").strip()
    if not email:
        return "You need to provide an email address.", 400
    password = flask.request.form.get("password", "")
    if not password:
        return "You need to provide a password.", 401
    try:
        email = email_validator.validate_email(email.strip()).email
    except email_validator.EmailNotValidError:
        return f"'{email}' is not a valid email address.", 400
    with Session() as session:
        user = session.query(User).filter_by(email=email).first()
        if not user:
            return f"There is no user account for {email}.", 401
        if not bcrypt.checkpw(password.encode(), user.pw_bcrypt.encode()):
            return "Your password is incorrect.", 401
        flask_login.login_user(veidt.auth.FlaskUser(user), remember=True)


@app.route("/login", methods=["POST"])
def login_post():
    if result := login_post_core():
        error, status = result
        return flask.render_template("login.djhtml", error=error), status
    else:
        redirect = flask.session.get("next", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/logout", methods=["POST"])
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
