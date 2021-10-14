from urllib.parse import quote_plus

import flask
import flask_login

from veidt.app import app, cache
from veidt.models import User
import veidt.util as util


def login_handler():
    return flask.redirect(
        "/login?returnto=" + quote_plus(flask.request.environ["RAW_URI"], safe="/?")
    )


login_manager = flask_login.LoginManager()
login_manager.init_app(app)
login_manager.unauthorized_handler(login_handler)


class FlaskUser(flask_login.UserMixin):
    def __init__(self, user):
        if isinstance(user, str):
            user = int(user)
        if isinstance(user, int):
            if not (user := util.get_user_by_id(user)):
                raise ValueError("no such user")
        self.user = user

    def get_id(self):
        return self.user.id


@login_manager.user_loader
def load_user(user_id):
    cache_key = f"users_by_id:{user_id}"
    if user := cache.get(cache_key):
        return user
    try:
        cache.set(cache_key, user := FlaskUser(user_id), timeout=86400)
        return user
    except ValueError:
        return None
