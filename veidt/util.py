import datetime
import flask_login
import types

from pypika import PostgreSQLQuery as Query

import veidt.db as db
from veidt.models import User


def ms_to_date(ms):
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%B %-d, %Y")


def to_obj(fields, row):
    if row is None:
        return None
    return types.SimpleNamespace(**dict(zip(fields, row)))


def to_objs(fields, rows):
    return [to_obj(fields, row) for row in rows]


def get_user_by_id(user_id, extra_fields=[], txn=None):
    fields = list(set(extra_fields) | {"id", "email"})

    def doit(curs):
        curs.execute(
            str(Query.from_(User).select(*fields).where(User.id == user_id).limit(1))
        )
        return to_obj(fields, curs.fetchone())

    if txn:
        with txn.cursor() as curs:
            return doit(curs)
    else:
        with db.cursor() as curs:
            return doit(curs)


def get_current_user(*, extra_fields=[], txn=None):
    if not (user_id := flask_login.current_user.get_id()):
        return

    if not extra_fields:
        return flask_login.current_user.user

    return get_user_by_id(user_id, extra_fields=extra_fields, txn=txn)
