import flask_limiter
import flask_limiter.util

from veidt.app import app

limiter = flask_limiter.Limiter(app, key_func=flask_limiter.util.get_remote_address)
