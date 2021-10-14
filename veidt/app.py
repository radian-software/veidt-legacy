import base64
import os
from urllib.parse import urlparse, urlunparse

import flask
import flask_talisman

from veidt import db

app = flask.Flask(__name__, template_folder=os.path.abspath("templates"))
app.secret_key = base64.b64decode(os.environ["FLASK_SECRET_KEY"])

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

if app.config["ENV"] != "development":
    flask_talisman.Talisman(app, content_security_policy=None)

if canonical_domain := os.environ.get("CANONICAL_DOMAIN"):
    alt_domains = set()
    for alt_domain in os.environ.get("ALT_DOMAINS", "").split(","):
        if alt_domain:
            alt_domains.add(alt_domain)

    @app.before_request
    def redirect_alt_domains():
        parsed = urlparse(flask.request.url)
        if parsed.netloc in alt_domains:
            return flask.redirect(
                urlunparse(parsed._replace(netloc=canonical_domain)), 301
            )


import veidt.auth
import veidt.rate_limit
import veidt.routes
import veidt.templating
