import contextlib
import datetime
import os
import re
import traceback

import bcrypt
import email_validator
import flask
import flask_login
from pyhibp import pwnedpasswords as hibp
import sentry_sdk
from zxcvbn import zxcvbn

from veidt import Session
from veidt.app import app
import veidt.auth
from veidt.auth import login_manager
from veidt.models import Comic, Page, PageContentType, User
from veidt.rate_limit import limiter
from veidt.verify_email import send_verification_email


@app.route("/")
def index():
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        return flask.render_template("index.djhtml", user=user)


@app.route("/about")
def about():
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        return flask.render_template("about.djhtml", user=user)


@app.route("/signup")
def signup():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/")
    return flask.render_template(
        "signup.djhtml", error=None, prefill_email="", user=None
    )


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
        try:
            send_verification_email(session, user)
        except Exception as e:
            traceback.print_exc()
            sentry_sdk.capture_exception(e)


@app.route("/signup", methods=["POST"])
@limiter.limit("5/day", deduct_when=lambda resp: resp.status_code == 200)
def signup_post():
    if result := signup_post_core():
        error, status = result
        return (
            flask.render_template(
                "signup.djhtml",
                error=error,
                prefill_email=flask.request.form.get("email", ""),
                user=None,
            ),
            status,
        )
    else:
        redirect = flask.session.get("next", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/verify/<token>")
@flask_login.login_required
def verify(token):
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        already_verified = user.account_verified_time_ms
        if token != user.verification_email_token:
            return flask.render_template(
                "verify.djhtml",
                status="invalid",
                already_verified=already_verified,
                email=user.email,
            )
        now_ms = int(datetime.datetime.now().timestamp() * 1000)
        if now_ms - user.sent_verification_email_time_ms > 7 * 24 * 3600 * 1000:
            return flask.render_template(
                "verify.djhtml",
                status="expired",
                already_verified=already_verified,
                email=user.email,
            )
        user.account_verified_time_ms = user.sent_verification_email_time_ms
        return flask.render_template(
            "verify.djhtml",
            status="verified",
            already_verified=already_verified,
            email=user.email,
        )


@app.route("/login")
def login():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/")
    return flask.render_template(
        "login.djhtml",
        error=None,
        returnto=flask.request.args.get("returnto", ""),
        user=None,
    )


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
@limiter.limit("10/minute", deduct_when=lambda resp: resp.status_code != 200)
def login_post():
    if result := login_post_core():
        error, status = result
        return flask.render_template("login.djhtml", error=error, user=None), status
    else:
        redirect = flask.request.form.get("returnto", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/logout", methods=["POST"])
def logout():
    flask_login.logout_user()
    return flask.redirect("/")


@app.route("/settings")
@flask_login.login_required
def settings():
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        return flask.render_template(
            "settings.djhtml",
            user=user,
        )


@app.route("/settings/verify-email", methods=["POST"])
@limiter.limit("5/hour", key_func=lambda: flask_login.current_user.get_id())
@flask_login.login_required
def verify_email():
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        send_verification_email(session, user)
        return flask.render_template("verification-email-sent.djhtml", user=user)


@app.route("/comics")
def comics():
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        comics = session.query(Comic).order_by(Comic.name)
        return flask.render_template(
            "comics.djhtml",
            comics=comics,
            user=user,
        )


@app.route("/<comic_slug>")
def comic(comic_slug):
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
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
            user=user,
        )


@app.route("/<comic>/<page>")
def page(comic, page):
    try:
        page = int(page)
    except ValueError:
        return flask.abort(404)
    with Session() as session:
        user = (
            session.query(User).filter_by(id=flask_login.current_user.get_id()).first()
        )
        if not user:
            # User account might have been deleted. Prompt to log in
            # again.
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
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
            user=user,
        )
