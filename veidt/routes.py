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
from pypika import Order, PostgreSQLQuery as Query
import sentry_sdk
from zxcvbn import zxcvbn

from veidt.app import app
import veidt.auth
from veidt.auth import login_manager
import veidt.db as db
from veidt.models import Comic, Page, PageContentType, User
from veidt.rate_limit import limiter
from veidt.util import get_current_user, to_obj, to_objs
from veidt.verify_email import send_verification_email


@app.route("/")
def index():
    user = get_current_user()
    return flask.render_template("index.djhtml", user=user)


@app.route("/about")
def about():
    user = get_current_user()
    return flask.render_template("about.djhtml", user=user)


@app.route("/signup")
def signup():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/")
    return flask.render_template(
        "signup.djhtml",
        error=None,
        prefill_email="",
        user=None,
        returnto=flask.request.args.get("returnto"),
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
    if len(email) > 256:
        return "Your email address cannot be more than 256 characters.", 422
    if len(password) > 72:  # maximum for bcrypt
        return "Your password cannot be more than 72 characters.", 422
    if password != password_confirm:
        return "Your passwords do not match.", 422
    if times_used := hibp.is_password_breached(password):
        plural = "s" if times_used != 1 else ""
        return (
            f"Your password isn't strong enough. According to the HIBP database, it's been leaked publicly {times_used} time{plural} in known password breaches.",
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
    with db.txn() as txn:
        txn.execute(str(Query.from_(User).where(User.email == email).limit(1)))
        if txn.fetchone():
            return f"An account is already registered with email {email}.", 409
        txn.execute(
            str(
                Query.into(User)
                .columns("email", "pw_bcrypt", "created_time_ms", "updated_time_ms")
                .insert(email, pw_bcrypt, now_ms, now_ms)
                .returning(User.id)
            )
        )
        (user_id,) = txn.fetchone()
        flask_login.login_user(veidt.auth.FlaskUser(user_id), remember=True)
    try:
        send_verification_email()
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
                returnto=flask.request.args.get("returnto"),
            ),
            status,
        )
    else:
        redirect = flask.request.args.get("returnto", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/verify/<token>")
@flask_login.login_required
def verify(token):
    with db.txn() as txn:
        if not (
            user := get_current_user(
                extra_fields=[
                    "sent_verification_email_time_ms",
                    "account_verified_time_ms",
                    "verification_email_token",
                ],
                txn=txn,
            )
        ):
            flask_login.logout_user()
            return flask.redirect(flask.request.url)
        already_verified = bool(user.account_verified_time_ms)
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
        txn.execute(
            str(
                Query.update(User)
                .set(
                    User.account_verified_time_ms, user.sent_verification_email_time_ms
                )
                .where(User.id == user.id)
            )
        )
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
        returnto=flask.request.args.get("returnto"),
        user=None,
    )


FAKE_PW_BCRYPT = b"$2b$12$ZBdbZpNdC5vFhZ5AX76ohOPjesxuBMm29XZeHqWw4mv64SH2ZRv.G"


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
    with db.cursor() as curs:
        fields = ["id", "email", "pw_bcrypt"]
        curs.execute(
            str(Query.from_(User).select(*fields).where(User.email == email).limit(1))
        )
        # Even if the email is invalid, test against a fake password.
        # We don't let the user know whether it is the email or the
        # password that is invalid, and performing the same checks in
        # both cases prevents timing attacks.
        if user := to_obj(fields, curs.fetchone()):
            pw_bcrypt = user.pw_bcrypt.encode()
        else:
            pw_bcrypt = FAKE_PW_BCRYPT
    password_valid = bcrypt.checkpw(password.encode(), pw_bcrypt)
    if not (user and password_valid):
        return "Your email address or password is incorrect.", 401
    flask_login.login_user(veidt.auth.FlaskUser(user), remember=True)


@app.route("/login", methods=["POST"])
@limiter.limit("10/minute", deduct_when=lambda resp: resp.status_code != 200)
def login_post():
    if result := login_post_core():
        error, status = result
        return (
            flask.render_template(
                "login.djhtml",
                error=error,
                user=None,
                returnto=flask.request.args.get("returnto"),
            ),
            status,
        )
    else:
        redirect = flask.request.args.get("returnto", "/")
        if not redirect.startswith("/"):
            redirect = "/"
        return flask.redirect(redirect)


@app.route("/logout", methods=["POST"])
def logout():
    flask_login.logout_user()
    redirect = flask.request.args.get("returnto", "/")
    if not redirect.startswith("/"):
        redirect = "/"
    return flask.redirect(redirect)


@app.route("/settings")
@flask_login.login_required
def settings():
    if not (user := get_current_user(extra_fields=["account_verified_time_ms"])):
        flask_login.logout_user()
        return flask.redirect(flask.request.url)
    return flask.render_template(
        "settings.djhtml",
        user=user,
        email=user.email,
        email_verified=bool(user.account_verified_time_ms),
    )


@app.route("/settings/verify-email", methods=["POST"])
@limiter.limit("5/hour", key_func=lambda: flask_login.current_user.get_id())
@flask_login.login_required
def verify_email():
    if not (user := get_current_user()):
        flask_login.logout_user()
        return flask.redirect(flask.request.url)
    send_verification_email()
    return flask.render_template("verification-email-sent.djhtml", user=user)


@app.route("/comics")
def comics():
    user = get_current_user()
    with db.cursor() as curs:
        fields = ["slug", "name"]
        curs.execute(str(Query.from_(Comic).select(*fields).orderby(Comic.name)))
        comics = to_objs(fields, curs.fetchall())
        return flask.render_template(
            "comics.djhtml",
            comics=comics,
            user=user,
        )


@app.route("/<comic_slug>")
def comic(comic_slug):
    user = get_current_user()
    with db.cursor() as curs:
        comic_fields = [
            "slug",
            "name",
            "authors",
            "donation_urls",
            "purchase_urls",
            "completed",
        ]
        curs.execute(
            str(
                Query.from_(Comic)
                .select(*comic_fields)
                .where(Comic.slug == comic_slug)
                .limit(1)
            )
        )
        comic = to_obj(comic_fields, curs.fetchone())
        page_fields = [
            "page_num",
            "page_url",
            "posted_date_ms",
        ]
        curs.execute(
            str(
                Query.from_(Page)
                .select(*page_fields)
                .where(Page.comic_slug == comic_slug)
                .orderby(Page.page_num)
                .limit(1)
            )
        )
        first_page = to_obj(page_fields, curs.fetchone())
        curs.execute(
            str(
                Query.from_(Page)
                .select(*page_fields)
                .where(Page.comic_slug == comic_slug)
                .orderby(Page.page_num, order=Order.desc)
                .limit(1)
            )
        )
        last_page = to_obj(page_fields, curs.fetchone())
        if not (comic and first_page and last_page):
            flask.abort(404)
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
    user = get_current_user()
    with db.cursor() as curs:
        page_fields = ["page_num", "content_url", "content_type", "page_title"]
        curs.execute(
            str(
                Query.from_(Page)
                .select(*page_fields)
                .where((Page.comic_slug == comic) & (Page.page_num == page))
                .limit(1)
            )
        )
        page = to_obj(page_fields, curs.fetchone())
        comic_fields = ["name"]
        curs.execute(
            str(
                Query.from_(Comic)
                .select(*comic_fields)
                .where((Comic.slug == comic))
                .limit(1)
            )
        )
        comic = to_obj(comic_fields, curs.fetchone())
        if not (page and comic):
            return flask.abort(404)
        return flask.render_template(
            "page.djhtml",
            comic=comic,
            page=page,
            user=user,
        )
