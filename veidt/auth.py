import flask_login

from veidt import Session
from veidt.app import app
from veidt.models import User

login_manager = flask_login.LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

app.config["USE_SESSION_FOR_NEXT"] = True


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
