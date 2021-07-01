from urllib.parse import quote_plus

import flask
import flask_login

from veidt import Session
from veidt.app import app
from veidt.models import User


def login_handler():
    return flask.redirect(
        "/login?returnto=" + quote_plus(flask.request.environ["REQUEST_URI"], safe="/?")
    )


login_manager = flask_login.LoginManager()
login_manager.init_app(app)
login_manager.unauthorized_handler(login_handler)


class FlaskUser(flask_login.UserMixin):
    def __init__(self, user):
        if isinstance(user, str):
            user = int(user)
        if isinstance(user, int):
            with Session() as session:
                user = session.query(User).filter_by(id=int(user)).first()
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
