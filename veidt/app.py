import base64
import os

import flask
import flask_talisman


app = flask.Flask(__name__, template_folder=os.path.abspath("templates"))
app.secret_key = base64.b64decode(os.environ["FLASK_SECRET_KEY"])

if app.config["ENV"] != "development":
    flask_talisman.Talisman(app, content_security_policy=None)


import veidt.auth
import veidt.rate_limit
import veidt.routes
import veidt.templating
